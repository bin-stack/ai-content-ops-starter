# AI Content Ops Starter

当前版本：`v1.0.0-public`

一套本地优先、以真实客户和有效咨询为第一目标的 AI 内容运营实验系统。它把产品事实、平台表达、用户转化、发布前预测和发布后复盘组织成可检查的闭环，而不是批量套用所谓爆款文案。

本仓库是公开发行版，只包含通用代码、模板和明确标记为虚构的演示数据。它不包含任何真实账号、客户、对标池、Cookie、密钥或媒体素材。

## 让 Codex 自行安装

把下面这句话交给新的 Codex：

```text
请读取并严格执行这个公开仓库根目录的 CODEX_SETUP.md。
不要只给我计划，请从 Phase 0 开始自行安装和验证。
需要我完成账号授权、密钥录入或扫码登录时，打开对应页面并通知我；
我完成后继续原步骤。安装阶段不要生成付费内容、不要发布、不要修改运营规则。
```

公开安装文档：[CODEX_SETUP.md](CODEX_SETUP.md)

## 手动安装

macOS/Linux：

```bash
git clone https://github.com/bin-stack/ai-content-ops-starter.git
cd ai-content-ops-starter
chmod +x bootstrap/setup_macos.sh
./bootstrap/setup_macos.sh
```

Windows PowerShell：

```powershell
git clone https://github.com/bin-stack/ai-content-ops-starter.git
Set-Location ai-content-ops-starter
Set-ExecutionPolicy -Scope Process Bypass
.\bootstrap\setup_windows.ps1
```

安装脚本会创建 `.venv`、安装锁定依赖、运行测试并检查核心文件。

## 创建自己的项目

不要在 `demo-product` 中保存真实业务数据。为每个品类创建独立项目：

```bash
.venv/bin/python scripts/init_project.py --project my-product
```

Windows 使用：

```powershell
.\.venv\Scripts\python.exe scripts\init_project.py --project my-product
```

然后填写：

- `projects/my-product/product_asset.yaml`
- `projects/my-product/account/account_baseline.yaml`
- `projects/my-product/benchmarks/benchmark_pool.yaml`

一个项目只服务一个品类和一个当前账号。不同项目的事实、语料、账号基线、对标池和校准历史不得混用。

## A/B/C 定义

- C：事实与 AI 语义边界，保证产品、机制、适用人群、结果和合规边界不被说错。
- B：平台识别、分类、搜索、字幕和信息结构，让平台正确理解内容。
- A：标题、首秒钩子、叙事、价值表达和行动引导，让用户愿意观看和咨询。

生成提示是在 C 事实、B 平台结构、A 转化表达和已确认视觉参考的共同约束下形成的生产指令，不是独立的事实来源。

## 推荐试生产流程

1. 更新自己账号、关注列表对标、补充对标和相关热点。
2. 填写真实产品事实和账号基线。
3. 按 `C -> B -> A` 生成品类语料。
4. 形成一个主选题和一个备用选题，等待用户确认。
5. 生成内容候选、文案、分镜和发布前盲预测。
6. 使用用户自己的外部视频工具生产成片。
7. 用户确认成片、文案和发布信息后人工发布。
8. 登记真实发布数据，在 T+3/T+7 完成复盘。
9. 生成 A/B/C/转化归因和规则修改建议。
10. 用户确认后才修改规则并记录版本。

完整 SOP：[docs/trial_production_sop.md](docs/trial_production_sop.md)。最高业务规则：[docs/SYSTEM_CONSTITUTION.md](docs/SYSTEM_CONSTITUTION.md)。

## 常用命令

生成 C/B/A：

```bash
.venv/bin/python scripts/generate_c_semantics.py --project my-product
.venv/bin/python scripts/generate_b_semantics.py --project my-product
.venv/bin/python scripts/generate_a_corpus.py --project my-product
```

生成并校验候选：

```bash
.venv/bin/python scripts/tag_content_factors.py --project my-product
.venv/bin/python scripts/tag_content_factors.py --project my-product --validate-only
```

生成本地发布前预测：

```bash
.venv/bin/python scripts/predict_content.py --project my-product --mode local
```

运行测试与公开发行审计：

```bash
.venv/bin/python -m pytest -q
.venv/bin/python scripts/audit_migration.py --strict
```

## 外部工具

- Lovart Seedance 2.0：可作为视频生成路径，但不由本仓库提供，用户使用自己的账号与凭据。
- Higgsfield：可作为发布前视频本体辅助预测；当前核心只支持 local/mock/manual，真实 API/CLI 未捆绑。
- Chrome 或 Codex 浏览器控制：用于用户授权后读取页面可见的账号和公开数据，不迁移 Cookie。
- cheat-on-content：本项目参考其校准实验方法；来源和许可证见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

外部模型、平台和账号并不是本仓库的一部分。缺少外部工具时，核心的本地语义、预测、记录和复盘流程仍可运行。

## 当前系统不做什么

- 不自动发布。
- 不读取账号密码或 Cookie。
- 不抓隐藏接口。
- 不自动爬取同行账号。
- 不伪造播放、咨询、成交、搜索排名或预测结果。
- 不承诺保证爆款、保证推荐或保证成交。
- 不在用户确认前自动修改评分规则或 A/B/C 语料。

## 数据安全

真实项目可以保存在本地，也可以由用户放入自己的私有仓库。不要把 `.env`、API 密钥、浏览器资料和真实客户数据提交到公开仓库。发现安全问题请阅读 [SECURITY.md](SECURITY.md)。

## License

[MIT](LICENSE)。第三方服务、模型、商标和内容受各自条款约束，MIT License 不授予第三方服务或品牌的使用权。
