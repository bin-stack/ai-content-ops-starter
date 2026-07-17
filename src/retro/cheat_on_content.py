"""Phase 5 cheat-on-content workflow.

This module implements:
- Blind Prediction -> Publish Log
- Publish Log -> T+3/T+7 Retro
- Retro -> Calibration Report

It intentionally does not create attribution reports or any Phase 6 artifacts.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse

from src.utils.project_paths import project_root as resolve_project_root


REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_PROJECT_ID = "demo-product"


class Phase5RetroError(ValueError):
    """Raised when Phase 5 gates are not satisfied."""


@dataclass(frozen=True)
class BlindPredictionSummary:
    content_id: str
    title: str
    c_semantic_id: str
    overall_score: int
    expected_play_range: str
    expected_3s_retention: str
    expected_completion_rate: str
    expected_interaction: str
    expected_consultation: str
    max_risk: str
    recommendation: str


@dataclass(frozen=True)
class PublishLog:
    content_id: str
    public_url: str
    published_at: str
    title: str
    tags: str
    cover: str
    data_status: str


@dataclass(frozen=True)
class RetroMetrics:
    content_id: str
    data_status: str
    views_t3: int
    views_t7: int
    retention_3s_t3: int
    retention_3s_t7: int
    retention_5s_t3: int
    retention_5s_t7: int
    completion_t3: int
    completion_t7: int
    likes_t7: int
    comments_t7: int
    saves_t7: int
    shares_t7: int
    private_messages_t7: int
    consultations_t7: int
    purchases_t7: int
    revenue_t7: int
    user_questions: str
    comment_feedback: str
    ai_retest_result: str
    search_visibility_result: str


def project_root(project_id: str, root: Path | None = None) -> Path:
    root = root or REPO_ROOT
    return resolve_project_root(root, project_id)


def blind_prediction_path(project_id: str, content_id: str, root: Path | None = None) -> Path:
    return project_root(project_id, root) / "predictions" / content_id / "blind_prediction.md"


def publish_log_path(project_id: str, content_id: str, root: Path | None = None) -> Path:
    return project_root(project_id, root) / "publish" / content_id / "publish_log.md"


def retro_path(project_id: str, content_id: str, root: Path | None = None) -> Path:
    return project_root(project_id, root) / "retros" / content_id / "retro.md"


def calibration_report_path(project_id: str, content_id: str, root: Path | None = None) -> Path:
    return project_root(project_id, root) / "reports" / content_id / "calibration_report.md"


def strip_markdown_value(line: str) -> str:
    _, _, value = line.partition("：")
    return value.strip()


def parse_percent_start(text: str) -> int:
    digits = []
    for char in text:
        if char.isdigit():
            digits.append(char)
        elif digits:
            break
    return int("".join(digits)) if digits else 0


def parse_blind_prediction(path: Path) -> BlindPredictionSummary:
    if not path.exists():
        raise Phase5RetroError(f"缺少发布前盲预测，不能进入发布记录：{path}")

    values: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped.startswith("- ") or "：" not in stripped:
            continue
        key = stripped[2:].split("：", 1)[0]
        values[key] = strip_markdown_value(stripped)

    required = (
        "内容编号",
        "标题",
        "关联 C 语义编号",
        "综合预测分",
        "预计播放区间",
        "预计 3 秒留存",
        "预计完播",
        "预计互动",
        "预计私信/咨询",
        "最大风险",
        "为什么建议发布或不发布",
    )
    missing = [key for key in required if not values.get(key)]
    if missing:
        raise Phase5RetroError(f"发布前盲预测缺少字段：" + "、".join(missing))

    score_text = values["综合预测分"]
    if not score_text.isdigit():
        raise Phase5RetroError(f"综合预测分不是整数：{score_text}")

    return BlindPredictionSummary(
        content_id=values["内容编号"],
        title=values["标题"],
        c_semantic_id=values["关联 C 语义编号"],
        overall_score=int(score_text),
        expected_play_range=values["预计播放区间"],
        expected_3s_retention=values["预计 3 秒留存"],
        expected_completion_rate=values["预计完播"],
        expected_interaction=values["预计互动"],
        expected_consultation=values["预计私信/咨询"],
        max_risk=values["最大风险"],
        recommendation=values["为什么建议发布或不发布"],
    )


def valid_public_url(url: str) -> bool:
    parsed = urlparse(url)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def demo_publish_values(content_id: str, prediction: BlindPredictionSummary) -> PublishLog:
    return PublishLog(
        content_id=content_id,
        public_url=f"https://example.com/demo/douyin/{content_id}",
        published_at="2026-06-15 09:00:00 Asia/Shanghai",
        title=prediction.title,
        tags="#AI内容增长 #抖音试生产 #内容复盘",
        cover=f"{content_id}_cover_demo.png",
        data_status="demo_sample_not_real",
    )


def render_publish_log(prediction: BlindPredictionSummary, publish: PublishLog) -> str:
    return "\n".join(
        [
            f"# 发布记录：{publish.content_id}",
            "",
            "## 发布基础信息",
            "",
            f"- 内容编号：{publish.content_id}",
            f"- 关联 C 语义编号：{prediction.c_semantic_id}",
            f"- 公开视频 URL：{publish.public_url}",
            f"- 发布时间：{publish.published_at}",
            f"- 标题：{publish.title}",
            f"- 标签：{publish.tags}",
            f"- 封面：{publish.cover}",
            f"- 数据状态：{publish.data_status}",
            "",
            "## 发布前预测快照",
            "",
            f"- 综合预测分：{prediction.overall_score}",
            f"- 预计播放区间：{prediction.expected_play_range}",
            f"- 预计 3 秒留存：{prediction.expected_3s_retention}",
            f"- 预计完播：{prediction.expected_completion_rate}",
            f"- 最大风险：{prediction.max_risk}",
            f"- 发布建议理由：{prediction.recommendation}",
            "",
            "## 边界声明",
            "",
            "- 本文件只是发布记录，不自动发布内容。",
            "- 如数据状态为 demo_sample_not_real，不得当作真实发布数据。",
            "- 没有公开视频 URL 时，不允许进入搜索可见性和 AI 复测。",
            "",
        ]
    )


def create_publish_log(
    project_id: str,
    content_id: str,
    root: Path | None = None,
    public_url: str | None = None,
    published_at: str | None = None,
    title: str | None = None,
    tags: str | None = None,
    cover: str | None = None,
    demo_sample: bool = False,
) -> Path:
    prediction = parse_blind_prediction(blind_prediction_path(project_id, content_id, root))
    if demo_sample:
        publish = demo_publish_values(content_id, prediction)
    else:
        missing = [
            label
            for label, value in {
                "公开视频 URL": public_url,
                "发布时间": published_at,
                "标题": title,
                "标签": tags,
                "封面": cover,
            }.items()
            if not value
        ]
        if missing:
            raise Phase5RetroError("发布记录缺少字段：" + "、".join(missing))
        publish = PublishLog(
            content_id=content_id,
            public_url=public_url or "",
            published_at=published_at or "",
            title=title or "",
            tags=tags or "",
            cover=cover or "",
            data_status="user_entered",
        )

    if not valid_public_url(publish.public_url):
        raise Phase5RetroError("没有有效公开视频 URL，不允许进入发布记录")

    path = publish_log_path(project_id, content_id, root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_publish_log(prediction, publish), encoding="utf-8")
    return path


def parse_publish_log(path: Path) -> PublishLog:
    if not path.exists():
        raise Phase5RetroError(f"缺少发布记录，不能创建复盘：{path}")
    values: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped.startswith("- ") or "：" not in stripped:
            continue
        key = stripped[2:].split("：", 1)[0]
        values[key] = strip_markdown_value(stripped)

    required = ("内容编号", "公开视频 URL", "发布时间", "标题", "标签", "封面", "数据状态")
    missing = [key for key in required if not values.get(key)]
    if missing:
        raise Phase5RetroError("发布记录缺少字段：" + "、".join(missing))
    if not valid_public_url(values["公开视频 URL"]):
        raise Phase5RetroError("没有有效公开视频 URL，不允许进入搜索可见性和 AI 复测相关流程")

    return PublishLog(
        content_id=values["内容编号"],
        public_url=values["公开视频 URL"],
        published_at=values["发布时间"],
        title=values["标题"],
        tags=values["标签"],
        cover=values["封面"],
        data_status=values["数据状态"],
    )


def demo_retro_values(content_id: str) -> RetroMetrics:
    base = {"content_001": 1500, "content_002": 1800, "content_003": 1200}.get(content_id, 1000)
    return RetroMetrics(
        content_id=content_id,
        data_status="demo_sample_not_real",
        views_t3=base,
        views_t7=base + 620,
        retention_3s_t3=61,
        retention_3s_t7=63,
        retention_5s_t3=48,
        retention_5s_t7=50,
        completion_t3=36,
        completion_t7=39,
        likes_t7=86,
        comments_t7=18,
        saves_t7=31,
        shares_t7=9,
        private_messages_t7=5,
        consultations_t7=3,
        purchases_t7=0,
        revenue_t7=0,
        user_questions="用户主要询问如何填写产品事实、是否需要外部 API、是否会自动发布。",
        comment_feedback="评论集中在内容复盘和发布前预测是否可落地。",
        ai_retest_result="demo sample: AI 可以复述系统是本地优先的内容增长实验工具。",
        search_visibility_result="demo sample: 搜索锚定词包括 AI 内容增长、内容复盘、抖音试生产。",
    )


def render_retro(publish: PublishLog, metrics: RetroMetrics) -> str:
    return "\n".join(
        [
            f"# T+3/T+7 复盘：{publish.content_id}",
            "",
            "## 发布信息",
            "",
            f"- 内容编号：{publish.content_id}",
            f"- 公开视频 URL：{publish.public_url}",
            f"- 发布时间：{publish.published_at}",
            f"- 标题：{publish.title}",
            f"- 标签：{publish.tags}",
            f"- 封面：{publish.cover}",
            f"- 数据状态：{metrics.data_status}",
            "",
            "## T+3 数据",
            "",
            f"- 播放量：{metrics.views_t3}",
            f"- 3 秒留存：{metrics.retention_3s_t3}%",
            f"- 5 秒留存：{metrics.retention_5s_t3}%",
            f"- 完播率：{metrics.completion_t3}%",
            "",
            "## T+7 数据",
            "",
            f"- 播放量：{metrics.views_t7}",
            f"- 3 秒留存：{metrics.retention_3s_t7}%",
            f"- 5 秒留存：{metrics.retention_5s_t7}%",
            f"- 完播率：{metrics.completion_t7}%",
            f"- 点赞：{metrics.likes_t7}",
            f"- 评论：{metrics.comments_t7}",
            f"- 收藏：{metrics.saves_t7}",
            f"- 转发：{metrics.shares_t7}",
            f"- 私信：{metrics.private_messages_t7}",
            f"- 咨询：{metrics.consultations_t7}",
            f"- 成交：{metrics.purchases_t7}",
            f"- 成交金额：{metrics.revenue_t7}",
            "",
            "## 用户反馈",
            "",
            f"- 用户高频问题：{metrics.user_questions}",
            f"- 评论区典型反馈：{metrics.comment_feedback}",
            f"- AI 复测结果：{metrics.ai_retest_result}",
            f"- 搜索可见性结果：{metrics.search_visibility_result}",
            "",
            "## 边界声明",
            "",
            "- 如数据状态为 demo_sample_not_real，不得当作真实发布数据。",
            "- 不能伪造 AI 复测结果、搜索排名或成交数据。",
            "- 本文件只做 T+3/T+7 复盘，不生成 A/B/C/转化归因报告。",
            "",
        ]
    )


def create_retro(project_id: str, content_id: str, root: Path | None = None, demo_sample: bool = False) -> Path:
    publish = parse_publish_log(publish_log_path(project_id, content_id, root))
    if not demo_sample:
        raise Phase5RetroError("非 demo 模式暂不自动填充复盘数据；请填写真实 T+3/T+7 数据后再校准")
    metrics = demo_retro_values(content_id)
    path = retro_path(project_id, content_id, root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_retro(publish, metrics), encoding="utf-8")
    return path


def parse_int_field(values: dict[str, list[str]], key: str, occurrence: int = -1) -> int:
    items = values.get(key, [])
    if not items:
        raise Phase5RetroError(f"复盘缺少字段：{key}")
    value = items[occurrence].strip().rstrip("%")
    if not value.isdigit():
        raise Phase5RetroError(f"复盘字段不是整数：{key}={items[occurrence]}")
    return int(value)


def parse_retro(path: Path) -> RetroMetrics:
    if not path.exists():
        raise Phase5RetroError(f"缺少 T+3/T+7 复盘，不能生成校准报告：{path}")
    values: dict[str, list[str]] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped.startswith("- ") or "：" not in stripped:
            continue
        key = stripped[2:].split("：", 1)[0]
        values.setdefault(key, []).append(strip_markdown_value(stripped))

    content_id = values.get("内容编号", [""])[0]
    data_status = values.get("数据状态", [""])[0]
    if not content_id:
        raise Phase5RetroError("复盘缺少内容编号")

    return RetroMetrics(
        content_id=content_id,
        data_status=data_status,
        views_t3=parse_int_field(values, "播放量", 0),
        views_t7=parse_int_field(values, "播放量", -1),
        retention_3s_t3=parse_int_field(values, "3 秒留存", 0),
        retention_3s_t7=parse_int_field(values, "3 秒留存", -1),
        retention_5s_t3=parse_int_field(values, "5 秒留存", 0),
        retention_5s_t7=parse_int_field(values, "5 秒留存", -1),
        completion_t3=parse_int_field(values, "完播率", 0),
        completion_t7=parse_int_field(values, "完播率", -1),
        likes_t7=parse_int_field(values, "点赞"),
        comments_t7=parse_int_field(values, "评论"),
        saves_t7=parse_int_field(values, "收藏"),
        shares_t7=parse_int_field(values, "转发"),
        private_messages_t7=parse_int_field(values, "私信"),
        consultations_t7=parse_int_field(values, "咨询"),
        purchases_t7=parse_int_field(values, "成交"),
        revenue_t7=parse_int_field(values, "成交金额"),
        user_questions=values.get("用户高频问题", [""])[0],
        comment_feedback=values.get("评论区典型反馈", [""])[0],
        ai_retest_result=values.get("AI 复测结果", [""])[0],
        search_visibility_result=values.get("搜索可见性结果", [""])[0],
    )


def actual_performance_score(metrics: RetroMetrics) -> int:
    engagement = min(100, metrics.likes_t7 + metrics.comments_t7 * 2 + metrics.saves_t7 * 2 + metrics.shares_t7 * 3)
    conversion = min(100, metrics.private_messages_t7 * 8 + metrics.consultations_t7 * 12 + metrics.purchases_t7 * 20)
    retention = round((metrics.retention_3s_t7 + metrics.retention_5s_t7 + metrics.completion_t7) / 3)
    scale = 80 if metrics.views_t7 >= 1500 else 65
    return round(scale * 0.25 + retention * 0.35 + engagement * 0.20 + conversion * 0.20)


def classify_deviation(predicted: int, actual: int) -> tuple[str, str, str]:
    diff = actual - predicted
    if abs(diff) <= 8:
        return "基本准确", "预测和复盘结果接近", "样本/发布时间或账号自然波动"
    if diff > 8:
        return "低估", "真实指标高于预测", "A 类吸引或转化路径表现强于预期"
    return "高估", "真实指标低于预测", "A 失败、B 失败、C 失败、转化路径失败或样本/发布时间问题，需要 Phase 6 进一步归因"


def render_calibration_report(prediction: BlindPredictionSummary, metrics: RetroMetrics) -> str:
    actual = actual_performance_score(metrics)
    status, comparison, reason = classify_deviation(prediction.overall_score, actual)
    above = []
    below = []
    expected_3s = parse_percent_start(prediction.expected_3s_retention)
    expected_completion = parse_percent_start(prediction.expected_completion_rate)
    if metrics.retention_3s_t7 >= expected_3s:
        above.append("3 秒留存")
    else:
        below.append("3 秒留存")
    if metrics.completion_t7 >= expected_completion:
        above.append("完播率")
    else:
        below.append("完播率")
    if metrics.private_messages_t7 + metrics.consultations_t7 > 0:
        above.append("私信/咨询")
    else:
        below.append("私信/咨询")

    return "\n".join(
        [
            f"# 校准报告：{prediction.content_id}",
            "",
            "## 预测是否准确",
            "",
            f"- 预测综合分：{prediction.overall_score}",
            f"- 复盘表现分：{actual}",
            f"- 校准结论：{status}",
            f"- 数据状态：{metrics.data_status}",
            "",
            "## 哪些指标高于预测",
            "",
            f"- {', '.join(above) if above else '无'}",
            "",
            "## 哪些指标低于预测",
            "",
            f"- {', '.join(below) if below else '无'}",
            "",
            "## 偏差原因",
            "",
            f"- {comparison}",
            f"- 初步判断：{reason}",
            "- 偏差分类候选：A 失败、B 失败、C 失败、转化路径失败、样本/账号/发布时间问题。",
            "- 详细 A/B/C/转化分层归因留到 Phase 6，不在本报告展开。",
            "",
            "## 复盘关键数据",
            "",
            f"- T+7 播放量：{metrics.views_t7}",
            f"- T+7 3 秒留存：{metrics.retention_3s_t7}%",
            f"- T+7 完播率：{metrics.completion_t7}%",
            f"- T+7 点赞：{metrics.likes_t7}",
            f"- T+7 评论：{metrics.comments_t7}",
            f"- T+7 收藏：{metrics.saves_t7}",
            f"- T+7 转发：{metrics.shares_t7}",
            f"- T+7 私信：{metrics.private_messages_t7}",
            f"- T+7 咨询：{metrics.consultations_t7}",
            f"- T+7 成交：{metrics.purchases_t7}",
            f"- T+7 成交金额：{metrics.revenue_t7}",
            "",
            "## 边界声明",
            "",
            "- 本报告只做预测校准，不生成 attribution_report.md。",
            "- 如果数据状态为 demo_sample_not_real，仅用于流程验证，不得当作真实业务结果。",
            "",
        ]
    )


def calibrate_prediction(project_id: str, content_id: str, root: Path | None = None) -> Path:
    prediction = parse_blind_prediction(blind_prediction_path(project_id, content_id, root))
    metrics = parse_retro(retro_path(project_id, content_id, root))
    path = calibration_report_path(project_id, content_id, root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_calibration_report(prediction, metrics), encoding="utf-8")
    return path


def content_ids_with_predictions(project_id: str, root: Path | None = None) -> list[str]:
    base = project_root(project_id, root) / "predictions"
    ids = sorted(path.parent.name for path in base.glob("*/blind_prediction.md"))
    if not ids:
        raise Phase5RetroError(f"缺少发布前盲预测：{base}")
    return ids
