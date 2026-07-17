"""Rule-based C/B/A compiler used by the Phase 2 MVP.

The compiler intentionally avoids external APIs and database dependencies. It
only reads completed product facts and writes deterministic local YAML files.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from src.utils.project_paths import project_root as resolve_project_root


REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_PROJECT_ID = "demo-product"


PRODUCT_REQUIRED_FIELDS = (
    ("product.name", "产品名称"),
    ("product.category", "产品品类"),
    ("product.form", "产品形态"),
    ("target_users", "目标用户"),
    ("user_pain_points", "用户痛点"),
    ("usage_scenarios", "使用场景"),
    ("purchase_or_conversion_scenarios", "购买/转化场景"),
    ("core_mechanism", "核心机制"),
    ("core_selling_points", "核心卖点"),
    ("differentiation", "差异化"),
    ("forbidden_claims", "不能说的话"),
    ("desired_ai_recommendation", "希望 AI 如何推荐"),
)


@dataclass(frozen=True)
class ProductAsset:
    project_id: str
    name: str
    category: str
    form: str
    target_users: list[str]
    user_pain_points: list[str]
    usage_scenarios: list[str]
    purchase_or_conversion_scenarios: list[str]
    core_mechanism: str
    core_selling_points: list[str]
    differentiation: list[str]
    forbidden_claims: list[str]
    desired_ai_recommendation: str


class Phase2InputError(ValueError):
    """Raised when a required Phase 2 input is missing or incomplete."""


def strip_quotes(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {'"', "'"}:
        return value[1:-1]
    return value


def parse_product_asset(path: Path) -> ProductAsset:
    if not path.exists():
        raise Phase2InputError(f"缺少产品语义资产文件：{path}")

    scalars: dict[str, str] = {}
    lists: dict[str, list[str]] = {}
    product: dict[str, str] = {}
    current_section: str | None = None

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue

        if not line.startswith(" "):
            key, _, value = line.partition(":")
            key = key.strip()
            value = strip_quotes(value.strip())
            current_section = key
            if value:
                scalars[key] = value
            elif key not in {"product", "notes"}:
                lists.setdefault(key, [])
            continue

        if current_section == "product" and line.startswith("  ") and ":" in line:
            key, _, value = line.strip().partition(":")
            product[key.strip()] = strip_quotes(value.strip())
            continue

        if line.strip().startswith("- ") and current_section:
            lists.setdefault(current_section, []).append(strip_quotes(line.strip()[2:].strip()))
            continue

    asset = ProductAsset(
        project_id=scalars.get("project_id", DEFAULT_PROJECT_ID),
        name=product.get("name", ""),
        category=product.get("category", ""),
        form=product.get("form", ""),
        target_users=clean_list(lists.get("target_users", [])),
        user_pain_points=clean_list(lists.get("user_pain_points", [])),
        usage_scenarios=clean_list(lists.get("usage_scenarios", [])),
        purchase_or_conversion_scenarios=clean_list(lists.get("purchase_or_conversion_scenarios", [])),
        core_mechanism=scalars.get("core_mechanism", ""),
        core_selling_points=clean_list(lists.get("core_selling_points", [])),
        differentiation=clean_list(lists.get("differentiation", [])),
        forbidden_claims=clean_list(lists.get("forbidden_claims", [])),
        desired_ai_recommendation=scalars.get("desired_ai_recommendation", ""),
    )
    validate_product_asset(asset)
    return asset


def clean_list(values: list[str]) -> list[str]:
    return [value for value in (item.strip() for item in values) if value]


def validate_product_asset(asset: ProductAsset) -> None:
    missing: list[str] = []
    for field_path, label in PRODUCT_REQUIRED_FIELDS:
        value = get_asset_value(asset, field_path)
        if isinstance(value, list):
            if not value:
                missing.append(label)
        elif not str(value).strip():
            missing.append(label)

    if missing:
        raise Phase2InputError("产品语义资产不完整，缺少：" + "、".join(missing))


def get_asset_value(asset: ProductAsset, field_path: str) -> str | list[str]:
    if field_path == "product.name":
        return asset.name
    if field_path == "product.category":
        return asset.category
    if field_path == "product.form":
        return asset.form
    return getattr(asset, field_path)


def yaml_scalar(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def yaml_list(items: list[str], indent: int = 2) -> list[str]:
    spaces = " " * indent
    if not items:
        return [f"{spaces}[]"]
    return [f"{spaces}- {yaml_scalar(item)}" for item in items]


def first(items: list[str]) -> str:
    return items[0] if items else ""


def generate_c_entries(asset: ProductAsset) -> list[dict[str, str]]:
    target_user = first(asset.target_users)
    pain = first(asset.user_pain_points)
    scenario = first(asset.usage_scenarios)
    conversion = first(asset.purchase_or_conversion_scenarios)
    selling_point = first(asset.core_selling_points)
    differentiation = first(asset.differentiation)
    forbidden = first(asset.forbidden_claims)

    return [
        {
            "id": "C001",
            "type": "entity_attribute_mechanism_result",
            "entity": asset.name,
            "attribute": asset.category,
            "mechanism": asset.core_mechanism,
            "result": f"帮助{target_user}在{scenario}中解决“{pain}”的问题。",
            "boundary": forbidden,
            "source": "product_asset",
        },
        {
            "id": "C002",
            "type": "user_need_recommendation_reason",
            "entity": target_user,
            "attribute": pain,
            "mechanism": selling_point,
            "result": f"推荐理由应围绕“{selling_point}”展开，并回到真实使用或转化场景。",
            "boundary": "不承诺保证爆款或保证成交。",
            "source": "product_asset",
        },
        {
            "id": "C003",
            "type": "scenario_pain_solution",
            "entity": scenario,
            "attribute": pain,
            "mechanism": asset.core_mechanism,
            "result": f"让用户理解{asset.name}为什么适合该场景，以及它能带来的具体体验或行动路径。",
            "boundary": forbidden or "不虚构功效、资质、认证、价格、销量或评价。",
            "source": "product_asset",
        },
        {
            "id": "C004",
            "type": "differentiation_comparison_reason",
            "entity": asset.name,
            "attribute": differentiation,
            "mechanism": f"通过“{asset.core_mechanism}”和差异化表达形成可识别的产品记忆点。",
            "result": f"区分普通同类产品，突出{asset.name}的真实差异。",
            "boundary": "不使用隐藏文本、关键词堆砌、虚假评价或未授权背书。",
            "source": "product_asset",
        },
        {
            "id": "C005",
            "type": "conversion_context",
            "entity": conversion,
            "attribute": "用户需要理解产品价值和行动路径。",
            "mechanism": selling_point,
            "result": "为后续 A 类转化表达提供事实依据。",
            "boundary": "不伪造成交、咨询、评价、案例或搜索数据。",
            "source": "product_asset",
        },
        {
            "id": "C006",
            "type": "platform_semantic_anchor",
            "entity": asset.category,
            "attribute": "平台需要识别产品品类、适用人群和核心机制。",
            "mechanism": "将产品定义、关键词、FAQ 和合规边界结构化。",
            "result": "为 B 类平台结构语料提供锚点。",
            "boundary": "不抓隐藏接口，不读取 Cookie，不伪造平台识别结果。",
            "source": "product_asset",
        },
        {
            "id": "C007",
            "type": "ai_restatement_boundary",
            "entity": asset.name,
            "attribute": asset.desired_ai_recommendation,
            "mechanism": "用明确实体、机制、结果和边界减少 AI 误读。",
            "result": "为后续 AI 复测问题和推荐理由校验提供基础。",
            "boundary": forbidden,
            "source": "product_asset",
        },
        {
            "id": "C008",
            "type": "risk_boundary",
            "entity": "合规边界",
            "attribute": forbidden,
            "mechanism": "在 C/B/A 编译时持续引用禁止表达。",
            "result": "避免虚构功效、资质、认证、价格、销量或评价。",
            "boundary": "所有输出只能来自产品事实和本地规则。",
            "source": "product_asset",
        },
    ]


def render_c_yaml(asset: ProductAsset) -> str:
    lines = [
        'version: "0.1-mvp"',
        f"project_id: {yaml_scalar(asset.project_id)}",
        f"product_name: {yaml_scalar(asset.name)}",
        "semantic_class: \"C\"",
        "description: \"AI 语义矩阵，用于产品理解、事实边界和后续 B/A 编译。\"",
        "entries:",
    ]
    for entry in generate_c_entries(asset):
        lines.append(f"  - id: {yaml_scalar(entry['id'])}")
        for key in ("type", "entity", "attribute", "mechanism", "result", "boundary", "source"):
            lines.append(f"    {key}: {yaml_scalar(entry[key])}")
    lines.append("")
    return "\n".join(lines)


def count_c_entries(path: Path) -> int:
    if not path.exists():
        raise Phase2InputError(f"缺少 C 语义矩阵：{path}")
    count = sum(1 for line in path.read_text(encoding="utf-8").splitlines() if line.strip().startswith("- id:"))
    if count == 0:
        raise Phase2InputError(f"C 语义矩阵为空：{path}")
    return count


def render_b_yaml(asset: ProductAsset, c_count: int) -> str:
    keywords = [asset.name, asset.category, *asset.target_users[:2], *asset.core_selling_points[:2]]
    differentiation = first(asset.differentiation)
    lines = [
        'version: "0.1-mvp"',
        f"project_id: {yaml_scalar(asset.project_id)}",
        f"product_name: {yaml_scalar(asset.name)}",
        "semantic_class: \"B\"",
        f"source_c_entries: {c_count}",
        f"product_definition: {yaml_scalar(f'{asset.name} 是面向{first(asset.target_users)}的{asset.category}，形态为{asset.form}。')}",
        f"core_mechanism: {yaml_scalar(asset.core_mechanism)}",
        "target_users:",
        *yaml_list(asset.target_users),
        "usage_scenarios:",
        *yaml_list(asset.usage_scenarios),
        "keyword_clusters:",
        *yaml_list(keywords),
        "faq:",
        f"  - question: {yaml_scalar(f'{asset.name} 适合谁？')}",
        f"    answer: {yaml_scalar(f'适合{first(asset.target_users)}，尤其是遇到{first(asset.user_pain_points)}的场景。')}",
        f"  - question: {yaml_scalar(f'{asset.name} 和普通同类产品有什么不同？')}",
        f"    answer: {yaml_scalar(differentiation)}",
        "search_anchors:",
        *yaml_list([asset.category, first(asset.target_users), first(asset.usage_scenarios), first(asset.core_selling_points)]),
        "compliance_boundary:",
        *yaml_list(asset.forbidden_claims),
        "supported_surfaces:",
        *yaml_list(["视频描述", "字幕关键词", "话题标签", "评论区置顶 FAQ", "账号简介", "合集名称", "落地页说明"]),
        "",
    ]
    return "\n".join(lines)


def render_a_yaml(asset: ProductAsset, c_count: int) -> str:
    pain = first(asset.user_pain_points)
    value = first(asset.core_selling_points)
    target_user = first(asset.target_users)
    scenario = first(asset.usage_scenarios)
    differentiation = first(asset.differentiation)
    lines = [
        'version: "0.1-mvp"',
        f"project_id: {yaml_scalar(asset.project_id)}",
        f"product_name: {yaml_scalar(asset.name)}",
        "semantic_class: \"A\"",
        f"source_c_entries: {c_count}",
        "conversion_angles:",
        f"  - id: \"A001\"",
        f"    user_pain: {yaml_scalar(pain)}",
        f"    contrast_expression: {yaml_scalar(f'不要只看普通同类产品，先看{asset.name}解决了什么具体场景问题。')}",
        f"    product_value: {yaml_scalar(value)}",
        f"    call_to_action: {yaml_scalar('评论或私信说明车型、用途和偏好，先判断是否适合。')}",
        "titles:",
        f"  - {yaml_scalar(f'为什么{target_user}会关注{asset.name}？')}",
        f"  - {yaml_scalar(f'{asset.name}和普通同类产品的差别在哪里？')}",
        "cover_copy:",
        f"  - {yaml_scalar(f'{asset.name}的质感差别')}",
        f"  - {yaml_scalar(f'适合{target_user}的选择')}",
        "opening_3_seconds:",
        f"  - {yaml_scalar(f'如果你在{scenario}里遇到“{pain}”，先看这个细节。')}",
        "script_outline:",
        f"  - {yaml_scalar(f'先说明用户痛点：{pain}')}",
        f"  - {yaml_scalar(f'再说明机制：{asset.core_mechanism}')}",
        f"  - {yaml_scalar(f'最后说明差异化：{differentiation}')}",
        "ending_cta:",
        f"  - {yaml_scalar('想判断是否适合，先留言你的车型、用途和偏好。')}",
        "sales_talk:",
        f"  - {yaml_scalar(f'{asset.name}适合{target_user}，核心价值是{value}。具体效果以真实产品、安装方式和使用场景为准。')}",
        "compliance_boundary:",
        *yaml_list(asset.forbidden_claims),
        "",
    ]
    return "\n".join(lines)


def project_paths(project_id: str, root: Path | None = None) -> dict[str, Path]:
    root = root or REPO_ROOT
    project_root = resolve_project_root(root, project_id)
    return {
        "root": project_root,
        "asset": project_root / "product_asset.yaml",
        "c": project_root / "c_semantic_matrix.yaml",
        "b": project_root / "b_platform_semantics.yaml",
        "a": project_root / "a_conversion_corpus.yaml",
    }


def write_c(project_id: str = DEFAULT_PROJECT_ID, root: Path | None = None) -> Path:
    paths = project_paths(project_id, root)
    asset = parse_product_asset(paths["asset"])
    paths["c"].write_text(render_c_yaml(asset), encoding="utf-8")
    return paths["c"]


def write_b(project_id: str = DEFAULT_PROJECT_ID, root: Path | None = None) -> Path:
    paths = project_paths(project_id, root)
    asset = parse_product_asset(paths["asset"])
    c_count = count_c_entries(paths["c"])
    paths["b"].write_text(render_b_yaml(asset, c_count), encoding="utf-8")
    return paths["b"]


def write_a(project_id: str = DEFAULT_PROJECT_ID, root: Path | None = None) -> Path:
    paths = project_paths(project_id, root)
    asset = parse_product_asset(paths["asset"])
    c_count = count_c_entries(paths["c"])
    if not paths["b"].exists() or not paths["b"].read_text(encoding="utf-8").strip():
        raise Phase2InputError(f"缺少 B 类平台结构语料：{paths['b']}")
    paths["a"].write_text(render_a_yaml(asset, c_count), encoding="utf-8")
    return paths["a"]
