from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]


def test_phase9_docs_exist() -> None:
    assert (REPO_ROOT / "docs" / "trial_production_sop.md").is_file()
    assert (REPO_ROOT / "docs" / "mvp_status.md").is_file()


def test_readme_records_mvp_and_trial_flow() -> None:
    readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")

    assert "v1.0.0-public" in readme
    assert "推荐试生产流程" in readme
    assert "CODEX_SETUP.md" in readme
    assert "外部工具" in readme
    assert "真实 API/CLI 未捆绑" in readme
    assert "当前系统不做什么" in readme


def test_no_phase8_real_files_created() -> None:
    forbidden = [
        REPO_ROOT / "src" / "higgsfield" / "real_adapter.py",
        REPO_ROOT / "projects" / "demo-product" / "reports" / "higgsfield_real_result.yaml",
        REPO_ROOT / "scripts" / "setup_higgsfield_real.py",
    ]

    for path in forbidden:
        assert not path.exists()


def test_sop_contains_data_truth_and_forbidden_actions() -> None:
    sop = (REPO_ROOT / "docs" / "trial_production_sop.md").read_text(encoding="utf-8")

    for required in (
        "如何准备",
        "product_asset.yaml",
        "生成 C 语义矩阵",
        "生成 B 类平台结构语料",
        "生成 A 类用户转化语料",
        "生成内容候选",
        "校验内容因子",
        "生成发布前盲预测",
        "人工发布",
        "publish_log.md",
        "T+3/T+7 retro.md",
        "calibration_report.md",
        "attribution_report.md",
        "rubric_update_suggestion.yaml",
        "factor_learning_report.md",
        "next_round_content_plan.md",
        "不能伪造",
        "不自动发布",
        "不读取 Cookie",
        "不承诺保证爆款",
        "不承诺保证 AI 推荐",
    ):
        assert required in sop


def test_mvp_status_records_freeze_state() -> None:
    status = (REPO_ROOT / "docs" / "mvp_status.md").read_text(encoding="utf-8")

    for required in (
        "当前版本：v1.0.0-public",
        "Phase 1",
        "Phase 7",
        "Phase 8：Higgsfield real 接入",
        "Phase 9：试生产 SOP",
        "local",
        "mock",
        "manual",
        "real",
        "39 passed",
        "当前不支持的功能",
        "下一阶段路线",
    ):
        assert required in status
