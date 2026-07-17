"""Content candidate and factor tagging helpers for Phase 3."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from src.abc.local_compiler import ProductAsset, parse_product_asset
from src.utils.project_paths import project_root as resolve_project_root


REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_PROJECT_ID = "demo-product"

REQUIRED_FACTOR_FIELDS = (
    "topic",
    "pain_point",
    "hook_type",
    "title_pattern",
    "cover_type",
    "content_format",
    "scene_type",
    "emotion_type",
    "reversal_type",
    "proof_type",
    "product_appearance_time",
    "offer_type",
    "cta_type",
    "trust_factor",
    "c_semantic_id",
    "b_keyword_cluster",
    "a_conversion_angle",
)


@dataclass(frozen=True)
class CandidateSpec:
    content_id: str
    title: str
    cover_copy: str
    opening_3_seconds: str
    script_outline: str
    factors: dict[str, str]


class Phase3InputError(ValueError):
    """Raised when content candidates cannot be tagged or validated."""


def yaml_scalar(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def project_root(project_id: str, root: Path | None = None) -> Path:
    root = root or REPO_ROOT
    return resolve_project_root(root, project_id)


def ensure_phase2_outputs(project_id: str, root: Path | None = None) -> None:
    base = project_root(project_id, root)
    required = (
        base / "c_semantic_matrix.yaml",
        base / "b_platform_semantics.yaml",
        base / "a_conversion_corpus.yaml",
    )
    missing = [str(path) for path in required if not path.exists() or not path.read_text(encoding="utf-8").strip()]
    if missing:
        raise Phase3InputError("缺少 Phase 2 C/B/A 产物，不能生成内容候选：" + "、".join(missing))


def demo_candidates() -> list[CandidateSpec]:
    return [
        CandidateSpec(
            content_id="content_001",
            title="别急着写爆款文案，先把产品事实整理清楚",
            cover_copy="内容增长先有语义骨架",
            opening_3_seconds="如果你的内容复盘只剩播放量，先停一下，把产品事实补齐。",
            script_outline="痛点：靠感觉发内容；机制：先 C 后 B/A；结尾：从产品事实开始。",
            factors={
                "topic": "产品事实先行",
                "pain_point": "内容发布依赖感觉，发布后无法沉淀规则",
                "hook_type": "反常识提醒",
                "title_pattern": "否定动作 + 正确顺序",
                "cover_type": "概念锚定",
                "content_format": "口播讲解",
                "scene_type": "抖音内容试生产前",
                "emotion_type": "焦虑缓解",
                "reversal_type": "先不写文案，先建语义",
                "proof_type": "流程证明",
                "product_appearance_time": "开头 3 秒",
                "offer_type": "减少无效内容发布",
                "cta_type": "填写产品事实",
                "trust_factor": "本地文件可检查",
                "c_semantic_id": "C001",
                "b_keyword_cluster": "AI 内容增长系统, 本地优先的内容增长实验系统",
                "a_conversion_angle": "从产品事实到内容复盘闭环",
            },
        ),
        CandidateSpec(
            content_id="content_002",
            title="一次内容发布，至少要留下预测、结果和复盘",
            cover_copy="别让复盘只剩播放量",
            opening_3_seconds="播放量不是答案，预测和真实结果的偏差才是下一轮规则。",
            script_outline="痛点：只有结果没有原因；机制：盲预测加 T+3/T+7 复盘；结尾：先保留可复盘字段。",
            factors={
                "topic": "发布前盲预测意识",
                "pain_point": "发布后只看播放量，无法知道哪类因子有效",
                "hook_type": "指标误区",
                "title_pattern": "动作要求 + 最小记录",
                "cover_type": "问题警示",
                "content_format": "流程拆解",
                "scene_type": "发布前评估内容候选",
                "emotion_type": "理性提醒",
                "reversal_type": "不追热点，先保留实验记录",
                "proof_type": "字段清单证明",
                "product_appearance_time": "第 5 秒",
                "offer_type": "把发布变成实验",
                "cta_type": "保存预测记录",
                "trust_factor": "可回看预测偏差",
                "c_semantic_id": "C003",
                "b_keyword_cluster": "发布前预测, 内容复盘, 抖音试生产",
                "a_conversion_angle": "从预测偏差找到下一轮规则",
            },
        ),
        CandidateSpec(
            content_id="content_003",
            title="内容播放低但咨询高，可能不是失败",
            cover_copy="别把高转化内容误删",
            opening_3_seconds="有些内容不爆，但会带来咨询；复盘时别只按播放量淘汰。",
            script_outline="痛点：空爆和高转化混淆；机制：A/B/C/转化分层归因；结尾：把高咨询因子留下。",
            factors={
                "topic": "转化因子沉淀",
                "pain_point": "播放和咨询表现不一致时，难以判断内容价值",
                "hook_type": "反转判断",
                "title_pattern": "低指标 + 价值反转",
                "cover_type": "风险提示",
                "content_format": "案例式讲解",
                "scene_type": "发布后复盘",
                "emotion_type": "认知刷新",
                "reversal_type": "低播放不等于无效",
                "proof_type": "转化指标证明",
                "product_appearance_time": "中段",
                "offer_type": "沉淀高转化因子",
                "cta_type": "保留高咨询内容方向",
                "trust_factor": "真实数据回填",
                "c_semantic_id": "C005",
                "b_keyword_cluster": "高转化因子, 内容归因, 咨询复盘",
                "a_conversion_angle": "从业务结果判断内容价值",
            },
        ),
    ]


def project_asset(project_id: str = DEFAULT_PROJECT_ID, root: Path | None = None) -> ProductAsset:
    return parse_product_asset(project_root(project_id, root) / "product_asset.yaml")


def product_candidates(asset: ProductAsset) -> list[CandidateSpec]:
    name = asset.name
    target_user = first(asset.target_users)
    pain = first(asset.user_pain_points)
    scenario = first(asset.usage_scenarios)
    value = first(asset.core_selling_points)
    differentiation = first(asset.differentiation)
    category = asset.category
    conversion_scenario = first(asset.purchase_or_conversion_scenarios)
    boundary = first(asset.forbidden_claims)

    return [
        CandidateSpec(
            content_id="content_001",
            title=f"{name}和普通同类产品，差别到底在哪里？",
            cover_copy="别只看外观，先看差别",
            opening_3_seconds=f"如果你是{target_user}，遇到“{pain}”，先别急着选普通款。",
            script_outline=f"痛点：{pain}；机制：{asset.core_mechanism}；结尾：用{differentiation}解释为什么值得进一步了解。",
            factors={
                "topic": "产品差异化解释",
                "pain_point": pain,
                "hook_type": "对比式开场",
                "title_pattern": "产品名 + 普通同类 + 差别",
                "cover_type": "前后对比",
                "content_format": "口播讲解",
                "scene_type": scenario,
                "emotion_type": "理性种草",
                "reversal_type": "不是更复杂，而是更适合特定场景",
                "proof_type": "机制说明",
                "product_appearance_time": "开头 3 秒",
                "offer_type": value,
                "cta_type": "评论使用场景",
                "trust_factor": differentiation,
                "c_semantic_id": "C004",
                "b_keyword_cluster": f"{name}, {category}, {target_user}",
                "a_conversion_angle": "从同类差异建立咨询理由",
            },
        ),
        CandidateSpec(
            content_id="content_002",
            title=f"{target_user}为什么会需要{name}？",
            cover_copy="这个场景很容易被忽略",
            opening_3_seconds=f"很多人不是不需要{name}，是没意识到它解决的是这个细节。",
            script_outline=f"痛点：{pain}；场景：{scenario}；价值：{value}；结尾：引导用户说出自己的场景。",
            factors={
                "topic": "用户场景教育",
                "pain_point": pain,
                "hook_type": "场景代入",
                "title_pattern": "目标用户 + 为什么需要 + 产品",
                "cover_type": "场景提问",
                "content_format": "场景拆解",
                "scene_type": scenario,
                "emotion_type": "被理解感",
                "reversal_type": "不是所有人都需要，但这个场景需要",
                "proof_type": "场景证明",
                "product_appearance_time": "第 5 秒",
                "offer_type": value,
                "cta_type": "私信判断是否适合",
                "trust_factor": "基于产品事实和使用场景判断",
                "c_semantic_id": "C003",
                "b_keyword_cluster": f"{name}, {scenario}, {category}",
                "a_conversion_angle": "从使用场景触发咨询",
            },
        ),
        CandidateSpec(
            content_id="content_003",
            title=f"咨询{name}前，先说清用途和真实需求",
            cover_copy="有效咨询，先说清这几件事",
            opening_3_seconds=f"想判断{name}是否适合，先别只问一个结果，把真实使用需求说清楚。",
            script_outline=f"咨询场景：{conversion_scenario}；产品价值：{value}；边界：{boundary}；结尾：引导用户提交具体需求。",
            factors={
                "topic": "咨询需求筛选",
                "pain_point": pain,
                "hook_type": "咨询问题承接",
                "title_pattern": "咨询产品前 + 需求清单",
                "cover_type": "需求提示",
                "content_format": "咨询答疑",
                "scene_type": conversion_scenario,
                "emotion_type": "确定感",
                "reversal_type": "先判断需求匹配，再讨论具体方案",
                "proof_type": "产品事实与需求匹配",
                "product_appearance_time": "中段",
                "offer_type": value,
                "cta_type": "评论或私信具体用途和需求",
                "trust_factor": f"基于产品事实判断，并主动说明边界：{boundary}",
                "c_semantic_id": "C005",
                "b_keyword_cluster": f"{name}, {conversion_scenario}, {category}",
                "a_conversion_angle": "用需求筛选形成有效咨询",
            },
        ),
    ]


def first(items: list[str]) -> str:
    return items[0] if items else ""


def render_candidate(candidate: CandidateSpec) -> str:
    lines = [
        'version: "0.1-mvp"',
        f"content_id: {yaml_scalar(candidate.content_id)}",
        f"title: {yaml_scalar(candidate.title)}",
        f"cover_copy: {yaml_scalar(candidate.cover_copy)}",
        f"opening_3_seconds: {yaml_scalar(candidate.opening_3_seconds)}",
        f"script_outline: {yaml_scalar(candidate.script_outline)}",
        'status: "factor_tagged"',
        "factors:",
    ]
    for field in REQUIRED_FACTOR_FIELDS:
        lines.append(f"  {field}: {yaml_scalar(candidate.factors[field])}")
    lines.append("")
    return "\n".join(lines)


def parse_candidate_factors(path: Path) -> dict[str, str]:
    if not path.exists():
        raise Phase3InputError(f"内容候选不存在：{path}")

    in_factors = False
    factors: dict[str, str] = {}
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.rstrip()
        if line.strip() == "factors:":
            in_factors = True
            continue
        if in_factors:
            if line and not line.startswith(" "):
                break
            if ":" not in line:
                continue
            key, _, value = line.strip().partition(":")
            factors[key.strip()] = strip_quotes(value.strip())
    return factors


def strip_quotes(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {'"', "'"}:
        return value[1:-1]
    return value


def validate_candidate(path: Path) -> None:
    factors = parse_candidate_factors(path)
    missing = [field for field in REQUIRED_FACTOR_FIELDS if not factors.get(field)]
    if missing:
        raise Phase3InputError(f"{path.name} 缺少关键因子：" + "、".join(missing))
    if not factors.get("c_semantic_id"):
        raise Phase3InputError(f"{path.name} 缺少 c_semantic_id")


def write_demo_candidates(project_id: str = DEFAULT_PROJECT_ID, root: Path | None = None) -> list[Path]:
    ensure_phase2_outputs(project_id, root)
    asset = project_asset(project_id, root)
    base = project_root(project_id, root)
    candidates_dir = base / "content_candidates"
    candidates_dir.mkdir(parents=True, exist_ok=True)

    written: list[Path] = []
    for candidate in product_candidates(asset):
        path = candidates_dir / f"{candidate.content_id}.yaml"
        path.write_text(render_candidate(candidate), encoding="utf-8")
        validate_candidate(path)
        written.append(path)

    write_factor_registry(root)
    return written


def write_factor_registry(root: Path | None = None) -> Path:
    root = root or REPO_ROOT
    path = root / "data" / "factors" / "content_factor_registry.yaml"
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        'version: "0.1-mvp"',
        'phase: "phase-3-content-factor-tagging"',
        "required_factor_fields:",
    ]
    for field in REQUIRED_FACTOR_FIELDS:
        lines.append(f"  - {yaml_scalar(field)}")
    lines.extend(
        [
            "factor_libraries:",
            '  - "high_play"',
            '  - "high_retention"',
            '  - "high_interaction"',
            '  - "high_private_message"',
            '  - "high_consultation"',
            '  - "high_purchase"',
            '  - "high_search_hit"',
            '  - "high_ai_restatement"',
            '  - "high_risk"',
            "",
        ]
    )
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def validate_project_candidates(project_id: str = DEFAULT_PROJECT_ID, root: Path | None = None) -> list[Path]:
    candidates_dir = project_root(project_id, root) / "content_candidates"
    paths = sorted(path for path in candidates_dir.glob("*.yaml") if path.is_file())
    if not paths:
        raise Phase3InputError(f"缺少内容候选：{candidates_dir}")
    for path in paths:
        validate_candidate(path)
    return paths
