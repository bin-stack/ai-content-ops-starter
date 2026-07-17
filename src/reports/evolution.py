"""Phase 7 rule evolution suggestions and next-round planning."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from src.core.content_factors import parse_candidate_factors
from src.reports.attribution import (
    Phase6AttributionError,
    content_ids_with_calibration,
    first,
    int_value,
    is_demo_data,
    parse_markdown_values,
    retro_missing_fields,
)
from src.retro.cheat_on_content import (
    blind_prediction_path,
    calibration_report_path,
    project_root,
    retro_path,
)


REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_PROJECT_ID = "demo-product"
CONFIG_FILES = (
    "config/scoring_weights.yaml",
    "config/factor_taxonomy.yaml",
    "config/abc_rules.yaml",
    "config/risk_rules.yaml",
)


class Phase7EvolutionError(ValueError):
    """Raised when Phase 7 inputs are missing."""


@dataclass(frozen=True)
class EvolutionInputs:
    content_id: str
    blind_prediction: Path
    calibration_report: Path
    attribution_report: Path
    retro: Path
    candidate: Path
    config_files: tuple[Path, ...]


@dataclass(frozen=True)
class Scenario:
    key: str
    label: str
    triggered: bool
    suggestion: str


def output_paths(project_id: str, content_id: str, root: Path | None = None) -> dict[str, Path]:
    base = project_root(project_id, root or REPO_ROOT) / "reports" / content_id
    return {
        "rubric": base / "rubric_update_suggestion.yaml",
        "learning": base / "factor_learning_report.md",
        "plan": base / "next_round_content_plan.md",
    }


def source_inputs(project_id: str, content_id: str, root: Path | None = None) -> EvolutionInputs:
    root = root or REPO_ROOT
    base = project_root(project_id, root)
    inputs = EvolutionInputs(
        content_id=content_id,
        blind_prediction=blind_prediction_path(project_id, content_id, root),
        calibration_report=calibration_report_path(project_id, content_id, root),
        attribution_report=base / "reports" / content_id / "attribution_report.md",
        retro=retro_path(project_id, content_id, root),
        candidate=base / "content_candidates" / f"{content_id}.yaml",
        config_files=tuple(root / rel for rel in CONFIG_FILES),
    )
    missing = [
        str(path)
        for path in (
            inputs.blind_prediction,
            inputs.calibration_report,
            inputs.attribution_report,
            inputs.retro,
            inputs.candidate,
            *inputs.config_files,
        )
        if not path.exists()
    ]
    if missing:
        raise Phase7EvolutionError("规则进化缺少输入文件：" + "、".join(missing))
    return inputs


def yaml_scalar(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def yaml_list(items: list[str], indent: int = 2) -> list[str]:
    spaces = " " * indent
    if not items:
        return [f"{spaces}[]"]
    return [f"{spaces}- {yaml_scalar(item)}" for item in items]


def config_snapshot(inputs: EvolutionInputs) -> list[str]:
    return [str(path.relative_to(REPO_ROOT)) if path.is_relative_to(REPO_ROOT) else str(path) for path in inputs.config_files]


def analyze_scenarios(
    blind_values: dict[str, list[str]],
    retro_values: dict[str, list[str]],
    attribution_text: str,
    factors: dict[str, str],
) -> list[Scenario]:
    views = int_value(retro_values, "播放量", -1) or 0
    private_messages = int_value(retro_values, "私信") or 0
    consultations = int_value(retro_values, "咨询") or 0
    ai_retest = first(retro_values, "AI 复测结果")
    search_visibility = first(retro_values, "搜索可见性结果")
    questions = first(retro_values, "用户高频问题")
    higgsfield_score = int_from_first(blind_values, "Higgsfield 分数")
    overall_score = int_from_first(blind_values, "综合预测分")

    high_play = views >= 2200
    low_play = views < 1600
    low_private = private_messages <= 1 and consultations <= 1
    high_consultation = private_messages + consultations >= 5
    ai_cannot_restate = contains_any(ai_retest, ("不能复述", "无法复述", "不理解", "错误归类"))
    repeated_question = bool(questions)
    no_search_hit = contains_any(search_visibility, ("无命中", "未命中", "没有命中", "不可见"))
    higgsfield_high_actual_low = higgsfield_score >= 80 and low_play
    higgsfield_low_high_conversion = 0 < higgsfield_score <= 55 and high_consultation

    return [
        Scenario(
            "high_play_low_private",
            "播放高但私信低：A 类吸引有效，但转化路径弱",
            high_play and low_private,
            "保留标题、封面和开头钩子，下一轮强化 CTA、信任理由和私信触发问题。",
        ),
        Scenario(
            "low_play_high_consultation",
            "播放低但咨询高：爆量弱，但转化因子强",
            low_play and high_consultation,
            "不要淘汰该方向；进入高咨询因子观察池，下一轮优化标题/封面扩大样本。",
        ),
        Scenario(
            "ai_cannot_restate_c",
            "AI 不能复述 C 语义：需要重写 C 或加强 B",
            ai_cannot_restate,
            "补充产品边界、推荐理由和 B 类结构描述，再复测 AI 是否能复述。",
        ),
        Scenario(
            "repeated_user_question",
            "用户反复问同一个问题：需要新增 FAQ 或新增 C 语义",
            repeated_question,
            f"围绕用户高频问题新增 FAQ，并评估是否新增 C 语义：{questions}",
        ),
        Scenario(
            "no_search_hit",
            "搜索无命中：需要优化 B 类关键词和搜索锚定",
            no_search_hit,
            "重写 B 类关键词组、视频描述和搜索锚定词，增加评论区 FAQ。",
        ),
        Scenario(
            "higgsfield_high_actual_low",
            "Higgsfield 高分但实际低播放：可能是平台、账号、标题、封面或发布时机问题",
            higgsfield_high_actual_low,
            "复查标题、封面、发布时间和账号样本，不直接下调视频本体判断。",
        ),
        Scenario(
            "higgsfield_low_actual_high_conversion",
            "Higgsfield 低分但实际高转化：视频本体不强，但转化因子可能有效",
            higgsfield_low_high_conversion,
            "保留转化因子，下一轮优化视频本体表达，不因低视频分淘汰该卖点。",
        ),
    ]


def int_from_first(values: dict[str, list[str]], key: str) -> int:
    raw = first(values, key)
    return int(raw) if raw.isdigit() else 0


def contains_any(text: str, keywords: tuple[str, ...]) -> bool:
    return any(keyword in text for keyword in keywords)


def build_pending_files(content_id: str, missing: list[str], demo: bool, inputs: EvolutionInputs) -> dict[str, str]:
    rubric = render_rubric_yaml(
        content_id=content_id,
        demo=demo,
        should_update=False,
        increase=[],
        decrease=[],
        keep=[],
        add_factor=[],
        reduce_factor=[],
        add_c=[],
        rewrite_b=[],
        rewrite_a=[],
        risk=["待补充数据后再进化规则"],
        reason="retro.md 数据不足，不能编造规则结论。待补充：" + "、".join(missing),
        confidence="low",
        scenarios=[],
        inputs=inputs,
    )
    learning = "\n".join(
        [
            f"# 因子学习报告：{content_id}",
            "",
            "## 数据状态",
            "",
            "- retro.md 数据不足，不能编造真实学习结论。",
            "- 待补充数据后再进化规则。",
            "- 待补充数据清单：",
            *[f"  - {item}" for item in missing],
            "",
        ]
    )
    plan = "\n".join(
        [
            f"# 下一轮内容计划：{content_id}",
            "",
            "## 数据状态",
            "",
            "- retro.md 数据不足，不能生成真实下一轮内容计划。",
            "- 待补充数据后再进化规则。",
            "- 发布前需要补充的数据：",
            *[f"  - {item}" for item in missing],
            "",
        ]
    )
    return {"rubric": rubric, "learning": learning, "plan": plan}


def render_rubric_yaml(
    content_id: str,
    demo: bool,
    should_update: bool,
    increase: list[str],
    decrease: list[str],
    keep: list[str],
    add_factor: list[str],
    reduce_factor: list[str],
    add_c: list[str],
    rewrite_b: list[str],
    rewrite_a: list[str],
    risk: list[str],
    reason: str,
    confidence: str,
    scenarios: list[Scenario],
    inputs: EvolutionInputs,
) -> str:
    lines = [
        'version: "0.1-mvp"',
        'phase: "phase-7-rule-evolution-suggestion"',
        f"content_id: {yaml_scalar(content_id)}",
        f"demo_learning_only: {'true' if demo else 'false'}",
        f"not_for_real_rubric_update: {'true' if demo else 'false'}",
        f"should_update_scoring_weights: {'true' if should_update else 'false'}",
        "increase_weight:",
        *yaml_list(increase),
        "decrease_weight:",
        *yaml_list(decrease),
        "keep_weight:",
        *yaml_list(keep),
        "add_factor:",
        *yaml_list(add_factor),
        "reduce_factor:",
        *yaml_list(reduce_factor),
        "add_c_semantic_suggestion:",
        *yaml_list(add_c),
        "rewrite_b_keyword_suggestion:",
        *yaml_list(rewrite_b),
        "rewrite_a_expression_suggestion:",
        *yaml_list(rewrite_a),
        "risk_warning:",
        *yaml_list(risk),
        f"reason: {yaml_scalar(reason)}",
        f"confidence: {yaml_scalar(confidence)}",
        "scenario_coverage:",
    ]
    if scenarios:
        for scenario in scenarios:
            lines.extend(
                [
                    f"  - key: {yaml_scalar(scenario.key)}",
                    f"    label: {yaml_scalar(scenario.label)}",
                    f"    triggered: {'true' if scenario.triggered else 'false'}",
                    f"    suggestion: {yaml_scalar(scenario.suggestion)}",
                ]
            )
    else:
        lines.append("  []")
    lines.extend(
        [
            "source_config_files:",
            *yaml_list(config_snapshot(inputs)),
            "write_policy:",
            '  - "只输出建议文件，不直接修改 config/scoring_weights.yaml"',
            '  - "只输出建议文件，不直接修改 config/factor_taxonomy.yaml"',
            '  - "只输出建议文件，不直接修改 C/B/A 语料文件"',
            "",
        ]
    )
    return "\n".join(lines)


def build_full_files(
    content_id: str,
    demo: bool,
    blind_values: dict[str, list[str]],
    retro_values: dict[str, list[str]],
    attribution_text: str,
    factors: dict[str, str],
    scenarios: list[Scenario],
    inputs: EvolutionInputs,
) -> dict[str, str]:
    triggered = [scenario for scenario in scenarios if scenario.triggered]
    high_consultation = (int_value(retro_values, "私信") or 0) + (int_value(retro_values, "咨询") or 0) >= 5
    high_play = (int_value(retro_values, "播放量", -1) or 0) >= 2200
    high_completion = (int_value(retro_values, "完播率", -1) or 0) >= 40
    search_hit = contains_any(first(retro_values, "搜索可见性结果"), ("搜索", "锚定", "关键词", "命中")) and not contains_any(first(retro_values, "搜索可见性结果"), ("无命中", "未命中"))
    ai_restatement = contains_any(first(retro_values, "AI 复测结果"), ("复述", "系统是", "语义"))
    high_risk = "高风险" in attribution_text or "风险" in first(retro_values, "用户高频问题")

    increase = ["conversion_path_weight"] if high_consultation else []
    decrease = ["video_body_weight"] if any(s.key == "higgsfield_low_actual_high_conversion" and s.triggered for s in scenarios) else []
    keep = ["bc_semantic_prediction_weight", "risk_weight"]
    add_factor = [
        factors.get("hook_type", ""),
        factors.get("topic", ""),
        factors.get("a_conversion_angle", ""),
    ]
    add_factor = [item for item in add_factor if item]
    reduce_factor = [factors.get("cover_type", "")] if any(s.key == "higgsfield_high_actual_low" and s.triggered for s in scenarios) else []
    add_c = [scenario.suggestion for scenario in scenarios if scenario.key in {"ai_cannot_restate_c", "repeated_user_question"} and scenario.triggered]
    rewrite_b = [scenario.suggestion for scenario in scenarios if scenario.key == "no_search_hit" and scenario.triggered]
    rewrite_a = ["强化标题、开头 3 秒和 CTA，使用户知道下一步该咨询什么。"]
    risk = ["demo_sample_not_real 仅可作为流程示例"] if demo else []
    if high_risk:
        risk.append("出现潜在高风险或用户疑问，真实发布前必须人工复核。")

    reason = "基于 calibration_report.md 与 attribution_report.md 的 Phase 7 建议；不直接修改真实规则。"
    if triggered:
        reason += " 已触发场景：" + "；".join(s.label for s in triggered)
    else:
        reason += " 当前未触发强制调整场景，建议保持权重，仅观察下一轮。"

    rubric = render_rubric_yaml(
        content_id=content_id,
        demo=demo,
        should_update=bool(triggered) and not demo,
        increase=increase,
        decrease=decrease,
        keep=keep,
        add_factor=add_factor,
        reduce_factor=reduce_factor,
        add_c=add_c,
        rewrite_b=rewrite_b,
        rewrite_a=rewrite_a,
        risk=risk,
        reason=reason,
        confidence="demo" if demo else "medium",
        scenarios=scenarios,
        inputs=inputs,
    )
    learning = render_factor_learning_report(
        content_id, demo, factors, retro_values, high_play, high_completion, high_consultation, search_hit, ai_restatement, high_risk, scenarios
    )
    plan = render_next_round_plan(content_id, demo, factors, scenarios, retro_values)
    return {"rubric": rubric, "learning": learning, "plan": plan}


def render_factor_learning_report(
    content_id: str,
    demo: bool,
    factors: dict[str, str],
    retro_values: dict[str, list[str]],
    high_play: bool,
    high_completion: bool,
    high_consultation: bool,
    search_hit: bool,
    ai_restatement: bool,
    high_risk: bool,
    scenarios: list[Scenario],
) -> str:
    lines = [
        f"# 因子学习报告：{content_id}",
        "",
        "## 数据状态",
        "",
    ]
    if demo:
        lines.append("- 当前只是 demo 示例，不代表真实学习结论。")
    lines.extend(
        [
            "",
            "## 本条内容学到的爆款因子",
            "",
            f"- hook_type：{factors.get('hook_type', '')}",
            f"- topic：{factors.get('topic', '')}",
            f"- title_pattern：{factors.get('title_pattern', '')}",
            f"- cover_type：{factors.get('cover_type', '')}",
            "",
            "## 本条内容学到的转化因子",
            "",
            f"- offer_type：{factors.get('offer_type', '')}",
            f"- cta_type：{factors.get('cta_type', '')}",
            f"- trust_factor：{factors.get('trust_factor', '')}",
            f"- a_conversion_angle：{factors.get('a_conversion_angle', '')}",
            "",
            "## 本条内容暴露的风险因子",
            "",
            f"- {'存在潜在风险，真实发布前需复核' if high_risk else '当前未从复盘中识别到高风险因子'}",
            "",
            "## A 类表现学习",
            "",
            f"- 播放量：{int_value(retro_values, '播放量', -1) or 0}",
            f"- 完播率：{int_value(retro_values, '完播率', -1) or 0}%",
            f"- 学习：标题、封面、开头钩子和情绪表达需要结合真实播放与留存继续观察。",
            "",
            "## B 类识别学习",
            "",
            f"- 搜索可见性：{first(retro_values, '搜索可见性结果')}",
            f"- 学习：{'搜索锚定可继续保留' if search_hit else '需要加强 B 类关键词和 FAQ'}",
            "",
            "## C 类理解学习",
            "",
            f"- AI 复测结果：{first(retro_values, 'AI 复测结果')}",
            f"- 学习：{'C 语义可被复述，继续保留核心语义' if ai_restatement else '需要重写 C 或加强 B'}",
            "",
            "## 转化路径学习",
            "",
            f"- 私信：{int_value(retro_values, '私信') or 0}",
            f"- 咨询：{int_value(retro_values, '咨询') or 0}",
            f"- 成交：{int_value(retro_values, '成交') or 0}",
            f"- 学习：{'高咨询倾向，保留转化因子继续测试' if high_consultation else '转化路径仍需加强 CTA 和信任理由'}",
            "",
            "## 因子分类判断",
            "",
            f"- 是否属于高播放因子：{'是' if high_play else '否'}",
            f"- 是否属于高完播因子：{'是' if high_completion else '否'}",
            f"- 是否属于高咨询因子：{'是' if high_consultation else '否'}",
            f"- 是否属于高成交因子：{'是' if (int_value(retro_values, '成交') or 0) > 0 else '否'}",
            f"- 是否属于高搜索命中因子：{'是' if search_hit else '否'}",
            f"- 是否属于高 AI 复述因子：{'是' if ai_restatement else '否'}",
            f"- 是否属于高风险因子：{'是' if high_risk else '否'}",
            "",
            "## 典型场景覆盖",
            "",
        ]
    )
    for scenario in scenarios:
        lines.append(f"- {scenario.label}：{'触发' if scenario.triggered else '未触发'}。{scenario.suggestion}")
    lines.append("")
    return "\n".join(lines)


def render_next_round_plan(content_id: str, demo: bool, factors: dict[str, str], scenarios: list[Scenario], retro_values: dict[str, list[str]]) -> str:
    triggered_labels = [scenario.label for scenario in scenarios if scenario.triggered]
    lines = [
        f"# 下一轮内容计划：{content_id}",
        "",
        "## 数据状态",
        "",
    ]
    if demo:
        lines.append("- 当前只是 demo 示例，不代表真实下一轮内容计划。")
    lines.extend(
        [
            "",
            "## 下一轮内容方向",
            "",
            f"- 围绕 `{factors.get('topic', '')}` 继续测试，但必须以真实发布数据复核。",
            "",
            "## 推荐继续测试的 hook_type",
            "",
            f"- {factors.get('hook_type', '')}",
            "",
            "## 推荐继续测试的 topic",
            "",
            f"- {factors.get('topic', '')}",
            "",
            "## 推荐保留的 C 语义",
            "",
            f"- {factors.get('c_semantic_id', '')}",
            "",
            "## 推荐加强的 B 类关键词或 FAQ",
            "",
            f"- 关键词组：{factors.get('b_keyword_cluster', '')}",
            f"- FAQ 建议：围绕用户高频问题补充 FAQ：{first(retro_values, '用户高频问题')}",
            "",
            "## 推荐优化的 A 类标题、开头 3 秒和 CTA",
            "",
            f"- 标题方向：沿用 `{factors.get('title_pattern', '')}`，增加更具体的场景词。",
            f"- 开头 3 秒：保留 `{factors.get('hook_type', '')}`，更早说明用户收益。",
            f"- CTA：从 `{factors.get('cta_type', '')}` 优化为更明确的咨询问题。",
            "",
            "## 不建议继续放大的方向",
            "",
            "- 不建议仅凭 demo 数据放大任何方向。",
            "- 不建议跳过发布前盲预测直接发布。",
            "- 不建议把搜索、AI 复测或成交 demo 数据当作真实结果。",
            "",
            "## 下一条内容候选建议",
            "",
            f"- 选题：围绕 `{factors.get('topic', '')}` 做一个更具体的用户问题版本。",
            f"- 钩子：使用 `{factors.get('hook_type', '')}`，但在前 3 秒直接展示复盘或咨询阻碍。",
            f"- 结构：痛点 -> 反差 -> 产品机制 -> 真实数据字段 -> CTA。",
            "",
            "## 发布前需要补充的数据",
            "",
            "- 真实公开视频 URL",
            "- 真实发布时间",
            "- T+3/T+7 播放、留存、完播、互动、私信、咨询、成交和成交金额",
            "- 真实 AI 复测结果和搜索可见性结果",
            "",
            "## 典型场景响应",
            "",
        ]
    )
    if triggered_labels:
        lines.extend(f"- 已触发：{label}" for label in triggered_labels)
    else:
        lines.append("- 当前未触发强制调整场景，建议保守继续观察。")
    lines.append("")
    return "\n".join(lines)


def evolve_content(project_id: str, content_id: str, root: Path | None = None) -> dict[str, Path]:
    root = root or REPO_ROOT
    inputs = source_inputs(project_id, content_id, root)
    retro_values = parse_markdown_values(inputs.retro)
    retro_text = inputs.retro.read_text(encoding="utf-8")
    calibration_text = inputs.calibration_report.read_text(encoding="utf-8")
    attribution_text = inputs.attribution_report.read_text(encoding="utf-8")
    blind_values = parse_markdown_values(inputs.blind_prediction)
    factors = parse_candidate_factors(inputs.candidate)
    demo = is_demo_data(retro_text, calibration_text, attribution_text)
    missing = retro_missing_fields(retro_values)

    if missing:
        rendered = build_pending_files(content_id, missing, demo, inputs)
    else:
        scenarios = analyze_scenarios(blind_values, retro_values, attribution_text, factors)
        rendered = build_full_files(content_id, demo, blind_values, retro_values, attribution_text, factors, scenarios, inputs)

    paths = output_paths(project_id, content_id, root)
    for key, path in paths.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(rendered[key], encoding="utf-8")
    return paths


def evolve_project(project_id: str = DEFAULT_PROJECT_ID, root: Path | None = None) -> list[dict[str, Path]]:
    root = root or REPO_ROOT
    return [evolve_content(project_id, content_id, root) for content_id in content_ids_with_calibration(project_id, root)]

