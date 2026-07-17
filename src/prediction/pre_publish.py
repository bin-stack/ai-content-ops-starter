"""Phase 4 pre-publication prediction.

This module creates blind prediction markdown files from Phase 3 content
candidates. It does not create publish logs, retros, calibration reports, or
any Phase 5 artifacts.
"""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path

from src.core.content_factors import REQUIRED_FACTOR_FIELDS, Phase3InputError, parse_candidate_factors
from src.higgsfield.adapter import mock_mode_result, real_mode_unavailable_result
from src.utils.project_paths import project_root as resolve_project_root


REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_PROJECT_ID = "demo-product"
SUPPORTED_MODES = ("local", "mock", "manual", "real")


class Phase4PredictionError(ValueError):
    """Raised when a content candidate cannot enter pre-publication prediction."""


@dataclass(frozen=True)
class Candidate:
    content_id: str
    title: str
    cover_copy: str
    opening_3_seconds: str
    factors: dict[str, str]


@dataclass(frozen=True)
class Prediction:
    candidate: Candidate
    mode: str
    higgsfield_source: str
    higgsfield_status: str
    higgsfield_score: int
    abc_score: int
    a_score: int
    b_score: int
    c_score: int
    historical_factor_score: int
    conversion_score: int
    semantic_score: int
    risk_score: int
    overall_score: int
    expected_play_range: str
    expected_3s_retention: str
    expected_completion_rate: str
    expected_interaction: str
    expected_private_message_or_consultation: str
    expected_purchase: str
    expected_ai_restatement: str
    expected_search_hit: str
    max_risk: str
    recommendation: str
    baseline_source: str
    baseline_plays: int
    expected_play_bucket: str
    expected_customer_action: str


def strip_quotes(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {'"', "'"}:
        return value[1:-1]
    return value


def parse_top_level_fields(path: Path) -> dict[str, str]:
    fields: dict[str, str] = {}
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        if not raw_line or raw_line.startswith(" ") or ":" not in raw_line:
            continue
        key, _, value = raw_line.partition(":")
        if key.strip() == "factors":
            break
        fields[key.strip()] = strip_quotes(value.strip())
    return fields


def load_candidate(path: Path) -> Candidate:
    if not path.exists():
        raise Phase4PredictionError(f"内容候选不存在：{path}")

    top = parse_top_level_fields(path)
    factors = parse_candidate_factors(path)
    missing = [field for field in REQUIRED_FACTOR_FIELDS if not factors.get(field)]
    if missing:
        raise Phase4PredictionError(f"{path.name} 缺少关键因子：" + "、".join(missing))
    if not factors.get("c_semantic_id"):
        raise Phase4PredictionError(f"{path.name} 缺少 c_semantic_id，不能进入发布前预测")

    return Candidate(
        content_id=top.get("content_id") or path.stem,
        title=top.get("title", ""),
        cover_copy=top.get("cover_copy", ""),
        opening_3_seconds=top.get("opening_3_seconds", ""),
        factors=factors,
    )


def project_root(project_id: str, root: Path | None = None) -> Path:
    root = root or REPO_ROOT
    return resolve_project_root(root, project_id)


def ensure_phase4_inputs(project_id: str, root: Path | None = None) -> None:
    base = project_root(project_id, root)
    required = (
        base / "c_semantic_matrix.yaml",
        base / "b_platform_semantics.yaml",
        base / "a_conversion_corpus.yaml",
    )
    missing = [str(path) for path in required if not path.exists() or not path.read_text(encoding="utf-8").strip()]
    if missing:
        raise Phase4PredictionError("缺少 C/B/A 语料，不能进入发布前预测：" + "、".join(missing))


def parse_manual_higgsfield(path: Path) -> dict[str, str | int]:
    if not path.exists():
        raise Phase4PredictionError(f"manual 模式缺少人工填写结果：{path}")
    values: dict[str, str] = {}
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        if ":" not in raw_line or raw_line.startswith(" "):
            continue
        key, _, value = raw_line.partition(":")
        values[key.strip()] = strip_quotes(value.strip())
    score_text = values.get("score", "")
    if not score_text.isdigit():
        raise Phase4PredictionError(f"manual Higgsfield 结果缺少整数 score：{path}")
    return {
        "source": values.get("source", "manual_higgsfield_result"),
        "status": "manual",
        "score": int(score_text),
        "message": values.get("message", "Manual Higgsfield score entered by user."),
    }


def higgsfield_result(mode: str, project_id: str, root: Path | None = None) -> dict[str, str | int]:
    if mode == "local":
        return {"source": "local_no_higgsfield", "status": "not_used", "score": 0, "message": "Local mode does not call Higgsfield."}
    if mode == "mock":
        return mock_mode_result()
    if mode == "manual":
        path = project_root(project_id, root) / "predictions" / "manual_higgsfield_result.yaml"
        return parse_manual_higgsfield(path)
    if mode == "real":
        return real_mode_unavailable_result()
    raise Phase4PredictionError(f"不支持的预测模式：{mode}")


def load_account_baseline(project_id: str, root: Path | None = None) -> dict[str, str | int]:
    path = project_root(project_id, root) / "account_baseline.json"
    if not path.exists():
        return {"source": "none", "baseline_plays": 0}
    try:
        values = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise Phase4PredictionError(f"账号 baseline 不是有效 JSON：{path}") from exc

    baseline = int(values.get("baseline_plays") or 0)
    return {
        "source": str(values.get("source") or path.name),
        "baseline_plays": baseline,
    }


def play_bucket(score: int, baseline_plays: int) -> str:
    if baseline_plays <= 0:
        return "未设置账号 baseline，先按低/中/高区间观察"
    if score >= 82:
        low = round(baseline_plays * 1.5)
        high = round(baseline_plays * 3)
        return f"命中偏上：约 {low}-{high} 播放，观察是否进入小爆前段"
    if score >= 72:
        low = baseline_plays
        high = round(baseline_plays * 1.8)
        return f"命中：约 {low}-{high} 播放，优先看评论/私信质量"
    low = round(baseline_plays * 0.3)
    high = baseline_plays
    return f"持平/低中：约 {low}-{high} 播放，需要用强 CTA 弥补"


def customer_action_level(conversion_score: int, has_customer_cta: bool) -> str:
    if conversion_score >= 84 and has_customer_cta:
        return "重点观察车型留言、私信问价、主页访问和有效咨询"
    if conversion_score >= 74:
        return "重点观察收藏、车型留言和是否有人问定制/价格/安装"
    return "获客动作偏弱，发布前建议强化车型、用途、预算或私信 CTA"


def score_candidate(candidate: Candidate, mode: str, higgsfield: dict[str, str | int], baseline: dict[str, str | int] | None = None) -> Prediction:
    factors = candidate.factors
    c_id = factors["c_semantic_id"]
    has_conversion = bool(factors.get("a_conversion_angle"))
    has_keywords = bool(factors.get("b_keyword_cluster"))
    has_trust = bool(factors.get("trust_factor"))
    has_cta = bool(factors.get("cta_type"))
    has_customer_cta = any(term in factors.get("cta_type", "") for term in ("私信", "车型", "预算", "咨询", "留言"))

    c_score = 88 if c_id.startswith("C") else 0
    b_score = 84 if has_keywords else 55
    a_score = 82 + (4 if has_cta else 0) + (4 if has_conversion else 0)
    historical_factor_score = 70 + min(len(factors.get("topic", "")), 20)
    conversion_score = 74 + (8 if has_conversion else 0) + (6 if has_trust else 0)
    semantic_score = round((b_score + c_score) / 2)

    risk_score = 90
    risky_terms = ("保证爆款", "保证成交", "保证 AI 推荐", "伪造")
    joined = " ".join([candidate.title, candidate.cover_copy, candidate.opening_3_seconds, *factors.values()])
    if any(term in joined for term in risky_terms):
        risk_score = 45

    higgsfield_score = int(higgsfield["score"])
    if mode in {"local", "real"} and higgsfield_score == 0:
        video_score_component = 65
    else:
        video_score_component = higgsfield_score

    overall = round(
        video_score_component * 0.25
        + historical_factor_score * 0.25
        + conversion_score * 0.20
        + semantic_score * 0.20
        + risk_score * 0.10
    )

    recommendation = "建议进入人工发布前评审：语义链路完整，因子字段齐全。"
    if risk_score < 60:
        recommendation = "不建议发布：存在高风险表达，需要先改写。"
    elif mode == "real" and higgsfield["status"] == "unavailable":
        recommendation = "可用 local 结果进入人工评审；Higgsfield real 不可用，建议补 manual 结果后复核。"

    baseline = baseline or {"source": "none", "baseline_plays": 0}
    baseline_plays = int(baseline.get("baseline_plays") or 0)

    return Prediction(
        candidate=candidate,
        mode=mode,
        higgsfield_source=str(higgsfield["source"]),
        higgsfield_status=str(higgsfield["status"]),
        higgsfield_score=higgsfield_score,
        abc_score=round((a_score + b_score + c_score) / 3),
        a_score=a_score,
        b_score=b_score,
        c_score=c_score,
        historical_factor_score=historical_factor_score,
        conversion_score=conversion_score,
        semantic_score=semantic_score,
        risk_score=risk_score,
        overall_score=overall,
        expected_play_range=play_range(overall),
        expected_3s_retention=percent_range(overall, 48, 72),
        expected_completion_rate=percent_range(overall, 22, 48),
        expected_interaction=interaction_level(overall),
        expected_private_message_or_consultation=consultation_level(conversion_score),
        expected_purchase="不预测成交承诺，仅记录可能性：需要发布后真实回填。",
        expected_ai_restatement="较可能复述 C 语义" if c_score >= 80 else "C 语义关联不足",
        expected_search_hit="较可能命中 B 类关键词" if b_score >= 80 else "搜索锚定不足",
        max_risk="高风险表达" if risk_score < 60 else "当前未发现高风险承诺，但仍需人工复核",
        recommendation=recommendation,
        baseline_source=str(baseline.get("source") or "none"),
        baseline_plays=baseline_plays,
        expected_play_bucket=play_bucket(overall, baseline_plays),
        expected_customer_action=customer_action_level(conversion_score, has_customer_cta),
    )


def play_range(score: int) -> str:
    if score >= 82:
        return "中高：建议按账号历史中位数的 1.2-1.8 倍观察"
    if score >= 72:
        return "中：建议按账号历史中位数观察"
    return "低中：建议小样本发布或先改写"


def percent_range(score: int, low: int, high: int) -> str:
    midpoint = max(low, min(high, round(low + (high - low) * score / 100)))
    return f"{max(low, midpoint - 4)}%-{min(high, midpoint + 4)}%"


def interaction_level(score: int) -> str:
    if score >= 82:
        return "中高互动潜力"
    if score >= 72:
        return "中等互动潜力"
    return "互动潜力偏弱"


def consultation_level(score: int) -> str:
    if score >= 84:
        return "有咨询潜力，重点观察私信和评论问题"
    if score >= 74:
        return "中等咨询潜力，需要明确 CTA"
    return "咨询潜力偏弱"


def render_blind_prediction(prediction: Prediction) -> str:
    c = prediction.candidate
    f = c.factors
    lines = [
        f"# 发布前盲预测：{c.content_id}",
        "",
        "## 基础信息",
        "",
        f"- 内容编号：{c.content_id}",
        f"- 标题：{c.title}",
        f"- 关联 C 语义编号：{f['c_semantic_id']}",
        f"- 预测模式：{prediction.mode}",
        f"- Higgsfield 来源：{prediction.higgsfield_source}",
        f"- Higgsfield 状态：{prediction.higgsfield_status}",
        f"- Higgsfield 分数：{prediction.higgsfield_score}",
        f"- 账号 baseline 来源：{prediction.baseline_source}",
        f"- 账号 baseline 播放中位数：{prediction.baseline_plays}",
        "",
        "## 爆款因子标签",
        "",
        f"- 选题方向：{f['topic']}",
        f"- 用户痛点：{f['pain_point']}",
        f"- 开头钩子：{f['hook_type']}",
        f"- 标题结构：{f['title_pattern']}",
        f"- 封面形式：{f['cover_type']}",
        f"- 内容形式：{f['content_format']}",
        f"- 场景类型：{f['scene_type']}",
        f"- 情绪类型：{f['emotion_type']}",
        f"- 反转方式：{f['reversal_type']}",
        f"- 证明方式：{f['proof_type']}",
        f"- 产品出现时间：{f['product_appearance_time']}",
        f"- 卖点类型：{f['offer_type']}",
        f"- 行动引导：{f['cta_type']}",
        f"- 信任背书：{f['trust_factor']}",
        f"- B 类关键词组：{f['b_keyword_cluster']}",
        f"- A 类转化角度：{f['a_conversion_angle']}",
        "",
        "## A/B/C 评分",
        "",
        f"- A 类用户转化评分：{prediction.a_score}",
        f"- B 类平台结构评分：{prediction.b_score}",
        f"- C 类 AI 语义评分：{prediction.c_score}",
        f"- A/B/C 综合评分：{prediction.abc_score}",
        "",
        "## 综合预测",
        "",
        f"- 历史因子匹配评分：{prediction.historical_factor_score}",
        f"- A 类用户转化预测：{prediction.conversion_score}",
        f"- B/C GEO-AEO 语义预测：{prediction.semantic_score}",
        f"- 合规与内容冲突风险评分：{prediction.risk_score}",
        f"- 综合预测分：{prediction.overall_score}",
        f"- 预计播放区间：{prediction.expected_play_range}",
        f"- 预计播放 bucket：{prediction.expected_play_bucket}",
        f"- 预计 3 秒留存：{prediction.expected_3s_retention}",
        f"- 预计完播：{prediction.expected_completion_rate}",
        f"- 预计互动：{prediction.expected_interaction}",
        f"- 预计私信/咨询：{prediction.expected_private_message_or_consultation}",
        f"- 预计成交：{prediction.expected_purchase}",
        f"- 预计获客动作：{prediction.expected_customer_action}",
        f"- 预计 AI 是否能复述 C 语义：{prediction.expected_ai_restatement}",
        f"- 预计搜索是否可能命中：{prediction.expected_search_hit}",
        f"- 最大风险：{prediction.max_risk}",
        f"- 为什么建议发布或不发布：{prediction.recommendation}",
        "",
        "## 边界声明",
        "",
        "- 本文件是发布前盲预测，不是发布记录。",
        "- 本预测不自动发布，不读取账号 Cookie，不抓隐藏接口。",
        "- 不承诺保证爆款、保证成交或保证 AI 推荐。",
        "- Phase 5 才能创建 publish_log.md 和复盘文件。",
        "",
    ]
    return "\n".join(lines)


def candidate_paths(project_id: str, root: Path | None = None) -> list[Path]:
    directory = project_root(project_id, root) / "content_candidates"
    paths = sorted(path for path in directory.glob("*.yaml") if path.is_file())
    if not paths:
        raise Phase4PredictionError(f"缺少内容候选：{directory}")
    return paths


def predict_candidate(path: Path, mode: str = "local", project_id: str = DEFAULT_PROJECT_ID, root: Path | None = None) -> Prediction:
    if mode not in SUPPORTED_MODES:
        raise Phase4PredictionError(f"不支持的预测模式：{mode}")
    ensure_phase4_inputs(project_id, root)
    candidate = load_candidate(path)
    hf = higgsfield_result(mode, project_id, root)
    baseline = load_account_baseline(project_id, root)
    return score_candidate(candidate, mode, hf, baseline)


def write_blind_prediction(prediction: Prediction, project_id: str = DEFAULT_PROJECT_ID, root: Path | None = None) -> Path:
    base = project_root(project_id, root)
    output_dir = base / "predictions" / prediction.candidate.content_id
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "blind_prediction.md"
    output_path.write_text(render_blind_prediction(prediction), encoding="utf-8")
    return output_path


def predict_project(project_id: str = DEFAULT_PROJECT_ID, mode: str = "local", root: Path | None = None) -> list[Path]:
    paths: list[Path] = []
    for candidate_path in candidate_paths(project_id, root):
        prediction = predict_candidate(candidate_path, mode, project_id, root)
        paths.append(write_blind_prediction(prediction, project_id, root))
    return paths
