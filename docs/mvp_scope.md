# AI 内容增长系统 MVP 范围

本文档定义第一阶段 MVP 的边界、必做内容、明确不做内容、延期内容和成功标准。本文只做规划，不实现业务代码。

## 1. MVP 目标

第一阶段 MVP 要验证一条最小可用增长闭环：

```text
产品事实输入
-> C 语义矩阵
-> B 平台结构语料
-> A 用户转化语料
-> 内容候选与因子标注
-> 发布前预测
-> 发布记录
-> T+3/T+7 复盘
-> A/B/C/转化归因
-> 规则进化
-> 下一轮内容建议
```

MVP 的核心目标不是自动化发布或追求复杂系统，而是用本地文件和可检查的流程证明：

- 内容能从产品事实和 C 语义出发，而不是从爆款文案直接出发。
- 每条内容都有可复盘因子。
- 发布前预测和发布后真实数据能被比较。
- 复盘结果能形成下一轮规则和内容计划。

## 2. MVP 固定边界

第一阶段只做：

- 一个产品。
- 一个平台：抖音。
- 本地文件系统。
- 可选飞书预留，不强制接入。
- local/manual/mock 预测优先。
- Higgsfield real 只预留接口和降级路径。
- 第一版 ABC 编译可使用模板和本地规则，不强制接 OpenAI API。
- pytest 或 smoke test。

## 3. MVP 必做功能

MVP 必须完成：

1. 产品语义资产输入。
2. C 语义矩阵生成。
3. B 类平台结构语料生成。
4. A 类用户转化语料生成。
5. 内容候选创建。
6. 内容因子标注。
7. 发布前预测。
8. Higgsfield local/manual/real/mock 模式预留。
9. 发布前盲预测记录。
10. 发布记录模板。
11. T+3/T+7 复盘模板。
12. A/B/C/转化归因报告。
13. 规则进化建议。
14. 下一轮内容建议。
15. README。
16. 试生产 SOP。
17. pytest 或 smoke test。

## 4. 明确不做

第一阶段禁止做：

- 不自动发布抖音。
- 不读取账号密码。
- 不读取 Cookie。
- 不抓隐藏接口。
- 不自动爬同行账号。
- 不伪造 Higgsfield 预测。
- 不伪造 AI 复测。
- 不伪造搜索排名。
- 不伪造成交数据。
- 不直接搭复杂网页后台。
- 不一开始接多平台。
- 不一开始接数据库。
- 不引入 OpenClaw 或 Hermes 作为核心执行框架。
- 不承诺“保证爆款”或“保证 AI 推荐”。
- 不使用隐藏文本、关键词堆砌、虚假评价等方式欺骗平台或 AI。

## 5. 延期功能

以下功能推迟到 MVP 验证后：

- Higgsfield real 模式真实调用和套餐能力适配。
- OpenAI API 或其他强模型真实接入。
- 多产品、多账号、多平台支持。
- 自动发布抖音或其他平台。
- 平台账号登录、Cookie 管理或账号数据抓取。
- 同行账号自动爬取和竞品数据采集。
- 数据库存储。
- 复杂网页后台或 BI 看板。
- 飞书、企业微信或其他推送渠道的完整集成。
- 搜索排名自动查询。
- AI 复测自动调用多模型。
- 团队协作权限、审批流和任务分配。

## 6. 数据模型范围

MVP 使用 YAML 和 Markdown 文件作为数据模型，不引入数据库 schema。

必须规划的核心文件模型：

- `product_asset.yaml`：产品事实、用户、场景、痛点、机制、卖点、差异化、禁止表达。
- `c_semantic_matrix.yaml`：C 类 AI 语义矩阵，包含实体、属性、机制、结果、边界和推荐理由。
- `b_platform_semantics.yaml`：平台结构语料，包含产品定义、关键词、话题、FAQ、搜索锚定和合规边界。
- `a_conversion_corpus.yaml`：用户转化语料，包含标题、封面文案、开头 3 秒、口播脚本、CTA 和转化角度。
- `content_candidates/*.yaml`：内容候选，必须关联 `c_semantic_id`。
- `predictions/*/blind_prediction.md`：发布前盲预测。
- `publish/*/publish_log.md`：人工填写的发布记录。
- `retros/*/retro.md`：T+3/T+7 复盘。
- `reports/*/calibration_report.md`：预测校准报告。
- `reports/*/attribution_report.md`：A/B/C/转化归因报告。
- `reports/*/rubric_update_suggestion.yaml`：规则更新建议。
- `reports/*/next_round_content_plan.md`：下一轮内容计划。

## 7. 脚本范围

MVP 规划以下脚本，后续执行阶段按阶段实现：

- `scripts/init_project.py`
- `scripts/generate_c_semantics.py`
- `scripts/generate_b_semantics.py`
- `scripts/generate_a_corpus.py`
- `scripts/tag_content_factors.py`
- `scripts/predict_content.py`
- `scripts/run_higgsfield.py`
- `scripts/generate_blind_prediction.py`
- `scripts/create_publish_log.py`
- `scripts/create_retro.py`
- `scripts/calibrate_prediction.py`
- `scripts/evolve_rubric.py`
- `scripts/generate_next_round_plan.py`
- `scripts/run_pipeline.py`

## 8. 测试范围

MVP 测试以 pytest 或 smoke test 为主。

必须覆盖：

- 初始化 demo 产品项目。
- 缺少产品事实时阻止生成 C。
- 缺少 C 语义时阻止生成 B/A。
- 内容候选没有 `c_semantic_id` 时阻止进入发布前预测。
- 没有发布前盲预测时阻止创建发布记录。
- 没有公开视频链接时阻止搜索可见性和 AI 复测。
- local 模式可在无外部 API 情况下运行。
- mock 模式可生成测试用预测数据。
- manual 模式可读取人工填写结果。
- real 模式在 Higgsfield 不可用时优雅提示并降级。
- T+3/T+7 复盘数据可生成校准和归因报告。
- 规则更新建议和下一轮内容计划可生成。

## 9. MVP 完成定义

MVP 完成后必须满足：

- 可以初始化一个 demo 产品项目。
- 可以填写产品语义资产。
- 可以生成至少 8 条 C 语义矩阵。
- 可以从 C 生成 B 类平台结构语料。
- 可以从 C/B 生成 A 类用户转化语料。
- 可以生成至少 3 条内容候选。
- 每条内容都有关联 C 语义编号。
- 每条内容都能标注内容因子。
- 可以生成发布前预测和 `blind_prediction.md`。
- 可以生成 `publish_log.md`。
- 可以生成 T+3/T+7 `retro.md`。
- 可以在 retro 填写真实数据后生成 `calibration_report.md`。
- 可以输出规则进化建议和下一轮内容建议。
- 支持 local/manual/mock 模式。
- real 模式预留 Higgsfield 接入，并能优雅处理套餐不足或 CLI 不可用。
- 所有测试通过。
- README 能指导非程序员运行 MVP。
- SOP 能指导真实项目试生产。

