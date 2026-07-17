# 新 Codex 自主安装执行协议

## 执行要求

你正在安装 AI Content Ops Starter 公开发行版。不要只输出计划；请从 Phase 0 开始实际执行，持续推进到验收完成。只有必须由用户完成的账号授权、密钥录入或扫码登录才暂停，用户完成后继续原步骤。

公开仓库：`https://github.com/bin-stack/ai-content-ops-starter.git`

## 安装阶段允许与禁止

允许自动检查环境、克隆公开仓库、创建虚拟环境、安装锁定依赖、运行测试、初始化一个用户命名的空项目、创建未填写的 `.env` 模板、检查外部能力和打开官方登录页面。

安装阶段禁止生成付费图片或视频、上传业务素材、发布、对外互动、填写虚构业务数据、修改评分规则、复制 Cookie、输出密钥、强制覆盖本地文件或把用户数据提交到公开仓库。

## Phase 0：识别环境

1. 确认操作系统、主目录和可用工作目录。
2. 检查 Git 和 Python；Python 必须为 3.11 或更新版本，推荐 3.12。
3. 默认安装位置：macOS/Linux 使用 `~/Documents/ai-content-ops-starter`，Windows 使用 `$HOME\Documents\ai-content-ops-starter`。
4. 缺少基础工具时使用官方来源安装；需要系统权限时让用户确认该动作。

## Phase 1：获取公开仓库

仓库不存在时执行：

```bash
git clone https://github.com/bin-stack/ai-content-ops-starter.git
```

公开仓库读取不要求用户登录 GitHub。仓库已存在时先运行 `git status -sb`；工作区干净才执行 `git pull --ff-only`，存在修改时保留并报告，不得重置。

## Phase 2：安装与验证

macOS：

```bash
chmod +x bootstrap/setup_macos.sh
./bootstrap/setup_macos.sh
```

Windows PowerShell：

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\bootstrap\setup_windows.ps1
```

Linux 可按 `bootstrap/setup_macos.sh` 中的 Python 命令执行。

验收要求：虚拟环境和依赖安装成功、全部测试通过、`bootstrap/verify_install.py` 的核心项没有 `FAIL`。

## Phase 3：创建用户自己的项目

询问用户一个简短的英文项目 ID，例如 `tea-gift`。不得使用真实品牌名作为默认值，也不得把真实数据写入 `demo-product`。

macOS/Linux：

```bash
.venv/bin/python scripts/init_project.py --project <project-id>
```

Windows：

```powershell
.\.venv\Scripts\python.exe scripts\init_project.py --project <project-id>
```

初始化后只检查目录和模板存在，不自动替用户编造 `product_asset.yaml`、账号数据或对标数据。

## Phase 4：本机凭据与外部工具

`.env` 不存在时从 `.env.example` 创建；已存在时不得覆盖。Lovart、Higgsfield或其他服务使用用户自己的账号和凭据。不得要求用户在聊天中发送密钥，只让用户在本机 `.env` 或系统密钥管理器中填写。

检查并如实报告：

- Python core：必须可用。
- Chrome 或 Codex 浏览器控制：用于授权后的页面可见数据。
- Lovart/Seedance 2.0：外部可选视频生成路径，本仓库不捆绑账号或模型访问权。
- Higgsfield：外部可选预测路径；没有官方 API/CLI 时保持 manual，不能声称 real 已接入。
- 其他技能：只安装来源明确的同名官方或用户批准工具。

安装阶段只检查或打开登录页面，不启动付费生成任务。

## Phase 5：理解系统

依次阅读 `AGENTS.md`、`docs/SYSTEM_CONSTITUTION.md`、`docs/system_design.md`、`docs/trial_production_sop.md` 和用户新建项目的模板。

向用户复述并等待确认：

- 第一目标是真实客户和有效咨询。
- 每日选题前先更新自己账号、关注列表对标、补充对标和热点。
- C 是事实与 AI 语义边界；B 是平台识别结构；A 是注意力与转化表达。
- 选题、成片、发布和规则修改都需用户确认。
- 不同品类的数据和校准历史必须隔离。
- 外部模型只是生产或预测工具，不能代替事实、业务和合规判断。

用户确认前，不生成内容，不运行 `to-prediction`。

## Phase 6：最终验收

执行测试、严格审计、安装检查和 `git status -sb`。最终报告必须包含仓库路径与分支、Python 版本、测试数量、审计结果、新项目路径、外部工具真实状态、安全检查和下一步。

完成标准是核心本地流程可运行、新项目已建立、系统规则已正确复述。外部工具尚未授权时标记 `AUTH REQUIRED`，不能用“基本完成”掩盖。

## 用户发送给 Codex 的最短指令

```text
请读取并严格执行 CODEX_SETUP.md。从 Phase 0 开始自行安装和验证，
需要我授权或扫码时打开页面通知我，完成后继续。
安装阶段不要生成付费内容、不要发布、不要修改运营规则。
```
