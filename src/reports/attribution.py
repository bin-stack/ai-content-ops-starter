"""Phase 6 A/B/C/conversion attribution report generation."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from src.core.content_factors import parse_candidate_factors
from src.retro.cheat_on_content import (
    Phase5RetroError,
    blind_prediction_path,
    calibration_report_path,
    project_root,
    publish_log_path,
    retro_path,
)


REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_PROJECT_ID = "demo-product"

REQUIRED_RETRO_FIELDS = (
    "播放量",
    "3 秒留存",
    "5 秒留存",
    "完播率",
    "点赞",
    "评论",
    "收藏",
    "转发",
    "私信",
    "咨询",
    "成交",
    "成交金额",
    "用户高频问题",
    "评论区典型反馈",
    "AI 复测结果",
    "搜索可见性结果",
)


class Phase6AttributionError(ValueError):
    """Raised when required Phase 6 source files are missing."""


@dataclass(frozen=True)
class SourceBundle:
    content_id: str
    blind_prediction: Path
    publish_log: Path
    retro: Path
    calibration_report: Path
    candidate: Path


def content_ids_with_calibration(project_id: str, root: Path | None = None) -> list[str]:
    base = project_root(project_id, root or REPO_ROOT) / "reports"
    ids = sorted(path.parent.name for path in base.glob("*/calibration_report.md"))
    if not ids:
        raise Phase6AttributionError(f"缺少 calibration_report.md：{base}")
    return ids


def source_bundle(project_id: str, content_id: str, root: Path | None = None) -> SourceBundle:
    root = root or REPO_ROOT
    base = project_root(project_id, root)
    bundle = SourceBundle(
        content_id=content_id,
        blind_prediction=blind_prediction_path(project_id, content_id, root),
        publish_log=publish_log_path(project_id, content_id, root),
        retro=retro_path(project_id, content_id, root),
        calibration_report=calibration_report_path(project_id, content_id, root),
        candidate=base / "content_candidates" / f"{content_id}.yaml",
    )
    missing = [str(path) for path in bundle.__dict__.values() if isinstance(path, Path) and not path.exists()]
    if missing:
        raise Phase6AttributionError("归因缺少输入文件：" + "、".join(missing))
    return bundle


def strip_value(line: str) -> str:
    _, _, value = line.partition("：")
    return value.strip()


def parse_markdown_values(path: Path) -> dict[str, list[str]]:
    values: dict[str, list[str]] = {}
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line.startswith("- ") or "：" not in line:
            continue
        key = line[2:].split("：", 1)[0]
        values.setdefault(key, []).append(strip_value(line))
    return values


def first(values: dict[str, list[str]], key: str, default: str = "") -> str:
    items = values.get(key, [])
    return items[0] if items else default


def last(values: dict[str, list[str]], key: str, default: str = "") -> str:
    items = values.get(key, [])
    return items[-1] if items else default


def int_value(values: dict[str, list[str]], key: str, occurrence: int = -1) -> int | None:
    items = values.get(key, [])
    if not items:
        return None
    value = items[occurrence].strip().rstrip("%")
    return int(value) if value.isdigit() else None


def retro_missing_fields(values: dict[str, list[str]]) -> list[str]:
    missing: list[str] = []
    for field in REQUIRED_RETRO_FIELDS:
        items = values.get(field, [])
        if not items or not any(item.strip() for item in items):
            missing.append(field)
    if len(values.get("播放量", [])) < 2:
        missing.append("T+3/T+7 播放量")
    if len(values.get("3 秒留存", [])) < 2:
        missing.append("T+3/T+7 3 秒留存")
    if len(values.get("5 秒留存", [])) < 2:
        missing.append("T+3/T+7 5 秒留存")
    if len(values.get("完播率", [])) < 2:
        missing.append("T+3/T+7 完播率")
    return sorted(set(missing))


def is_demo_data(*texts: str) -> bool:
    return any("demo_sample_not_real" in text for text in texts)


def status_label(ok: bool) -> str:
    return "有效" if ok else "待优化"


def contains_any(text: str, keywords: tuple[str, ...]) -> bool:
    return any(keyword in text for keyword in keywords)


def render_pending_report(content_id: str, missing: list[str], demo: bool) -> str:
    lines = [
        f"# A/B/C/转化归因报告：{content_id}",
        "",
        "## 数据状态",
        "",
    ]
    if demo:
        lines.append("- 当前归因为 demo 示例，不代表真实发布表现。")
    lines.extend(
        [
            "- 复盘数据不足，不能编造归因结论。",
            "",
            "## 待补充数据清单",
            "",
        ]
    )
    lines.extend(f"- {item}" for item in missing)
    lines.extend(
        [
            "",
            "## 边界声明",
            "",
            "- 未生成 A/B/C/转化归因结论。",
            "- 不生成 rubric_update_suggestion.yaml、factor_learning_report.md 或 next_round_content_plan.md。",
            "",
        ]
    )
    return "\n".join(lines)


def render_full_report(
    content_id: str,
    candidate_factors: dict[str, str],
    blind_values: dict[str, list[str]],
    publish_values: dict[str, list[str]],
    retro_values: dict[str, list[str]],
    calibration_text: str,
    demo: bool,
) -> str:
    title = first(publish_values, "标题")
    cover = first(publish_values, "封面")
    tags = first(publish_values, "标签")
    views_t7 = int_value(retro_values, "播放量", -1) or 0
    retention_3s = int_value(retro_values, "3 秒留存", -1) or 0
    retention_5s = int_value(retro_values, "5 秒留存", -1) or 0
    completion = int_value(retro_values, "完播率", -1) or 0
    likes = int_value(retro_values, "点赞") or 0
    comments = int_value(retro_values, "评论") or 0
    saves = int_value(retro_values, "收藏") or 0
    shares = int_value(retro_values, "转发") or 0
    private_messages = int_value(retro_values, "私信") or 0
    consultations = int_value(retro_values, "咨询") or 0
    purchases = int_value(retro_values, "成交") or 0
    revenue = int_value(retro_values, "成交金额") or 0
    questions = first(retro_values, "用户高频问题")
    feedback = first(retro_values, "评论区典型反馈")
    ai_retest = first(retro_values, "AI 复测结果")
    search_visibility = first(retro_values, "搜索可见性结果")
    c_id = first(blind_values, "关联 C 语义编号", candidate_factors.get("c_semantic_id", ""))

    title_ok = bool(title) and views_t7 >= 1500
    cover_ok = bool(cover) and retention_3s >= 60
    hook_ok = retention_3s >= 60
    emotion_ok = comments > 0 or likes >= 50
    cta_ok = private_messages + consultations + saves > 0

    keywords_ok = bool(candidate_factors.get("b_keyword_cluster")) and bool(search_visibility)
    description_ok = bool(title and tags)
    topic_faq_ok = bool(questions or feedback)
    search_anchor_ok = contains_any(search_visibility, ("搜索", "锚定", "关键词", "命中"))

    ai_mentions_product = contains_any(ai_retest, ("AI 内容增长", "内容增长系统", "产品"))
    ai_understands_category = contains_any(ai_retest, ("本地优先", "内容增长", "实验工具", "MVP"))
    ai_restates_c = contains_any(ai_retest, ("复述", "语义", "系统是"))
    ai_recommend_reason = contains_any(ai_retest, ("工具", "驱动", "复盘", "推荐"))
    ai_wrong_category = contains_any(ai_retest, ("错误归类", "误分类", "不理解"))

    pm_ok = private_messages > 0
    consultation_ok = consultations > 0
    purchase_ok = purchases > 0 or revenue > 0
    trust_ok = bool(candidate_factors.get("trust_factor")) and contains_any(feedback + questions, ("落地", "API", "自动发布", "复盘", "预测"))
    blockers_exposed = bool(questions)

    lines = [
        f"# A/B/C/转化归因报告：{content_id}",
        "",
        "## 数据状态",
        "",
    ]
    if demo:
        lines.append("- 当前归因为 demo 示例，不代表真实发布表现。")
    lines.extend(
        [
            f"- 内容编号：{content_id}",
            f"- 关联 C 语义编号：{c_id}",
            f"- 校准报告来源：已读取 calibration_report.md",
            "",
            "## A 类归因：用户是否被吸引",
            "",
            f"- 标题是否有效：{status_label(title_ok)}。标题：{title}",
            f"- 封面是否有效：{status_label(cover_ok)}。封面：{cover}",
            f"- 开头钩子是否有效：{status_label(hook_ok)}。钩子类型：{candidate_factors.get('hook_type', '')}",
            f"- 情绪是否有效：{status_label(emotion_ok)}。情绪类型：{candidate_factors.get('emotion_type', '')}",
            f"- 结尾引导是否有效：{status_label(cta_ok)}。CTA：{candidate_factors.get('cta_type', '')}",
            f"- 依据：播放 {views_t7}，3 秒留存 {retention_3s}%，5 秒留存 {retention_5s}%，完播 {completion}%，点赞 {likes}，评论 {comments}，收藏 {saves}，转发 {shares}。",
            "",
            "## B 类归因：平台是否识别",
            "",
            f"- 关键词是否有效：{status_label(keywords_ok)}。关键词组：{candidate_factors.get('b_keyword_cluster', '')}",
            f"- 视频描述是否清楚：{status_label(description_ok)}。标题和标签已记录：{title} / {tags}",
            f"- 话题和 FAQ 是否有效：{status_label(topic_faq_ok)}。反馈：{feedback}",
            f"- 搜索锚定是否有效：{status_label(search_anchor_ok)}。搜索可见性结果：{search_visibility}",
            f"- 依据：搜索词命中、评论关键词、描述/话题、FAQ 反馈均来自 retro.md 字段。",
            "",
            "## C 类归因：AI 是否理解",
            "",
            f"- AI 是否提到产品：{status_label(ai_mentions_product)}。",
            f"- AI 是否理解品类：{status_label(ai_understands_category)}。",
            f"- AI 是否复述 C 语义：{status_label(ai_restates_c)}。",
            f"- AI 是否形成推荐理由：{status_label(ai_recommend_reason)}。",
            f"- AI 是否错误归类：{'是，需修正 C/B 语义' if ai_wrong_category else '未发现错误归类'}。",
            f"- 依据：{ai_retest}",
            "",
            "## 转化归因：是否带来业务结果",
            "",
            f"- 私信是否有效：{status_label(pm_ok)}。私信：{private_messages}",
            f"- 咨询是否有效：{status_label(consultation_ok)}。咨询：{consultations}",
            f"- 成交是否有效：{status_label(purchase_ok)}。成交：{purchases}，成交金额：{revenue}",
            f"- 信任理由是否有效：{status_label(trust_ok)}。信任理由：{candidate_factors.get('trust_factor', '')}",
            f"- 用户高频问题是否暴露转化阻碍：{'是' if blockers_exposed else '否'}。用户高频问题：{questions}",
            f"- 依据：私信、咨询、成交、成交金额、评论区购买意向和用户高频问题来自 retro.md。",
            "",
            "## 偏差来源判断",
            "",
            f"- 校准摘要：{extract_calibration_summary(calibration_text)}",
            "- 初步归因：若 A/B/C/转化任一层为待优化，应优先补足该层数据和表达；如果各层均有效，偏差更可能来自样本、账号或发布时间等外部因素。",
            "",
            "## 边界声明",
            "",
            "- 本报告只做 Phase 6 归因，不修改评分规则。",
            "- 不生成 rubric_update_suggestion.yaml、factor_learning_report.md 或 next_round_content_plan.md。",
            "- 不调用 Higgsfield real，不自动发布，不读取账号、Cookie 或隐藏接口。",
            "",
        ]
    )
    return "\n".join(lines)


def extract_calibration_summary(text: str) -> str:
    for line in text.splitlines():
        if line.strip().startswith("- 校准结论："):
            return strip_value(line.strip())
    return "已读取校准报告，未找到校准结论字段"


def generate_attribution_report(project_id: str, content_id: str, root: Path | None = None) -> Path:
    root = root or REPO_ROOT
    bundle = source_bundle(project_id, content_id, root)
    blind_values = parse_markdown_values(bundle.blind_prediction)
    publish_text = bundle.publish_log.read_text(encoding="utf-8")
    publish_values = parse_markdown_values(bundle.publish_log)
    retro_text = bundle.retro.read_text(encoding="utf-8")
    retro_values = parse_markdown_values(bundle.retro)
    calibration_text = bundle.calibration_report.read_text(encoding="utf-8")
    candidate_factors = parse_candidate_factors(bundle.candidate)

    demo = is_demo_data(publish_text, retro_text, calibration_text)
    missing = retro_missing_fields(retro_values)
    if missing:
        report = render_pending_report(content_id, missing, demo)
    else:
        report = render_full_report(content_id, candidate_factors, blind_values, publish_values, retro_values, calibration_text, demo)

    output = project_root(project_id, root) / "reports" / content_id / "attribution_report.md"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(report, encoding="utf-8")
    return output


def generate_project_attribution_reports(project_id: str = DEFAULT_PROJECT_ID, root: Path | None = None) -> list[Path]:
    root = root or REPO_ROOT
    return [generate_attribution_report(project_id, content_id, root) for content_id in content_ids_with_calibration(project_id, root)]

