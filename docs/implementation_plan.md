# AI 内容增长系统实施计划

本文档定义 Phase 1 到 Phase 9 的实施顺序。当前 Phase 0 只产出规划文档，不写业务代码。

## 1. 实施原则

- 按阶段实现，不一次性做完全部。
- 每阶段必须有测试或 smoke test。
- 每阶段必须更新 README。
- 每阶段必须说明完成内容、未完成内容和风险。
- 遇到 Higgsfield 权限不足、CLI 不可用、外部 API 不可用时，不要卡死，使用 local/manual 兜底。
- 不偏离 MVP 范围。
- 不扩展到自动发布、账号抓取、同行爬虫、多平台全量系统、数据库或复杂网页后台。

## 2. Phase 1：项目骨架

目标：建立最小可运行项目结构。

产出：

- `README.md`
- `requirements.txt`
- `.env.example`
- `.gitignore`
- `config/system.yaml`
- `config/scoring_weights.yaml`
- `config/factor_taxonomy.yaml`
- `config/abc_rules.yaml`
- `config/risk_rules.yaml`
- `data/`
- `projects/demo-product/`
- `scripts/init_project.py`
- `src/`
- `templates/`
- `tests/`

主要实现：

- 建立建议目录结构。
- 提供 demo 产品项目初始化能力。
- 提供基础配置文件和模板文件。
- README 写清安装、初始化、运行 smoke test 的方式。

测试要求：

- smoke test 验证目录和关键模板可创建。
- 测试重复初始化不会破坏已有项目。

完成标准：

- 非程序员按 README 可初始化 demo 项目。
- `tests/` 中至少有一个项目初始化测试或 smoke test。

## 3. Phase 2：产品语义资产与 ABC 编译

目标：实现产品资产输入、C 生成、B 生成、A 生成。

产出：

- `templates/product_asset_template.yaml`
- `templates/c_semantic_template.yaml`
- `projects/demo-product/product_asset.yaml`
- `projects/demo-product/c_semantic_matrix.yaml`
- `projects/demo-product/b_platform_semantics.yaml`
- `projects/demo-product/a_conversion_corpus.yaml`
- `scripts/generate_c_semantics.py`
- `scripts/generate_b_semantics.py`
- `scripts/generate_a_corpus.py`
- `src/abc/`

主要实现：

- 第一版使用模板和本地规则，不强制接 OpenAI API。
- 从产品事实生成至少 8 条 C 语义矩阵。
- 从 C 生成 B 类平台结构语料。
- 从 C/B 生成 A 类用户转化语料。
- 保持事实边界，不虚构功效、资质、认证、价格、销量、评价。

测试要求：

- 缺少产品事实时阻止生成 C。
- 缺少 C 语义时阻止生成 B/A。
- 生成结果包含 C/B/A 必需字段。

完成标准：

- demo 产品能生成完整 C/B/A 语料。
- README 增加 ABC 编译使用说明。

## 4. Phase 3：内容因子标注

目标：实现内容候选与爆款/转化因子标注。

产出：

- `projects/demo-product/content_candidates/`
- `data/factors/`
- `scripts/tag_content_factors.py`
- `src/core/`

主要实现：

- 生成至少 3 条内容候选。
- 每条内容必须关联 `c_semantic_id`。
- 每条内容可标注 topic、pain_point、hook_type、title_pattern、cover_type、content_format、scene_type、emotion_type、reversal_type、proof_type、product_appearance_time、offer_type、cta_type、trust_factor、b_keyword_cluster、a_conversion_angle。

测试要求：

- 内容候选缺少 `c_semantic_id` 时失败。
- 内容候选缺少关键因子时给出明确提示。

完成标准：

- demo 项目有至少 3 条可预测的内容候选。
- README 增加内容候选与因子标注说明。

## 5. Phase 4：发布前预测

目标：实现 local、mock、manual 预测，并预留 Higgsfield real。

产出：

- `projects/demo-product/predictions/`
- `scripts/predict_content.py`
- `scripts/run_higgsfield.py`
- `scripts/generate_blind_prediction.py`
- `src/prediction/`
- `src/higgsfield/`

主要实现：

- local 模式基于 A/B/C 质量、内容因子、合规风险和本地规则评分。
- mock 模式使用 mock 数据跑通开发流程。
- manual 模式读取 `manual_higgsfield_result.yaml`。
- real 模式只预留 Higgsfield CLI 接口；CLI 不可用或套餐不足时提示切换 manual/local。
- 综合预测包含 Higgsfield 视频本体、历史因子、A 类转化、B/C 语义、合规风险五类维度。
- 生成 `blind_prediction.md`。

测试要求：

- local 模式无外部 API 可运行。
- mock 模式可生成稳定结果。
- manual 模式可读取人工结果。
- real 模式不可用时不阻塞整体流程。
- 没有关联 C 语义编号的内容不进入发布前预测。

完成标准：

- 每条合格内容候选可生成发布前盲预测。
- README 增加四种模式说明。

## 6. Phase 5：cheat-on-content 式复盘

目标：实现 Score、Blind Prediction、Publish、T+3/T+7 Retro、Calibration。

产出：

- `templates/blind_prediction_template.md`
- `templates/retro_template.md`
- `templates/calibration_report_template.md`
- `projects/demo-product/publish/`
- `projects/demo-product/retros/`
- `scripts/create_publish_log.py`
- `scripts/create_retro.py`
- `scripts/calibrate_prediction.py`
- `src/retro/`

主要实现：

- 没有发布前盲预测，不允许进入发布记录。
- 发布记录需要公开视频 URL、发布时间、标题、标签、封面等信息。
- T+3/T+7 复盘需要真实播放、留存、互动、私信、咨询、成交、用户问题和评论反馈。
- 校准报告比较预测与真实结果，输出偏差原因。

测试要求：

- 无 `blind_prediction.md` 时阻止创建 `publish_log.md`。
- 无公开视频 URL 时阻止搜索可见性和 AI 复测相关流程。
- retro 填写真实数据后可生成校准报告。

完成标准：

- demo 内容完成从预测到发布记录再到 T+3/T+7 复盘的闭环。
- README 增加复盘流程说明。

## 7. Phase 6：A/B/C/转化归因

目标：实现 `calibration_report.md` 和 `attribution_report.md`。

产出：

- `projects/demo-product/reports/`
- `scripts/calibrate_prediction.py`
- `src/reports/`

主要实现：

- A 类归因：判断标题、封面、开头钩子、情绪、结尾引导是否有效。
- B 类归因：判断关键词、描述、话题、FAQ 和搜索锚定是否有效。
- C 类归因：判断 AI 是否理解产品、品类、C 语义、推荐理由和边界。
- 转化归因：判断私信、咨询、成交、成交金额、高频问题和信任理由。

测试要求：

- 复盘数据不足时输出明确缺失项。
- 完整 retro 可生成归因报告。

完成标准：

- 每条完成 T+3/T+7 复盘的内容都可生成归因报告。
- README 增加归因报告说明。

## 8. Phase 7：规则进化

目标：实现规则更新建议和下一轮内容计划。

产出：

- `templates/next_round_plan_template.md`
- `scripts/evolve_rubric.py`
- `scripts/generate_next_round_plan.py`
- `projects/demo-product/reports/rubric_update_suggestion.yaml`
- `projects/demo-product/reports/factor_learning_report.md`
- `projects/demo-product/reports/next_round_content_plan.md`

主要实现：

- 根据复盘结果输出爆款因子、转化因子、高风险因子更新建议。
- 根据 AI 复述、搜索命中和用户高频问题更新 C/B/A 语料建议。
- 生成下一轮内容选题方向。

测试要求：

- 有 retro 和 attribution report 时可生成规则更新建议。
- 播放高但私信低、播放低但咨询率高、AI 不能复述 C 语义等典型场景有对应建议。

完成标准：

- 系统完成从发布后复盘到下一轮内容计划的闭环。
- README 增加规则进化说明。

## 9. Phase 8：Higgsfield real 接入

目标：购买套餐后启用 real 模式。

产出：

- `src/higgsfield/` real adapter
- `scripts/run_higgsfield.py` real 模式实现
- `.env.example` 中的 Higgsfield 配置说明

主要实现：

- 调用 Higgsfield CLI 的 Virality Predictor。
- 解析 hook strength、attention、retention、viral potential、peak hook timestamp、drop-off timestamps。
- 账号套餐不足、CLI 不可用、网络不可用时，提示使用 manual/local，不中断整体流程。

测试要求：

- CLI 缺失时能优雅降级。
- manual/local 兜底仍可生成发布前预测。

完成标准：

- real 模式可用时接入真实结果。
- real 模式不可用时系统不阻塞。

## 10. Phase 9：试生产 SOP

目标：输出真实项目试生产操作说明。

产出：

- `docs/trial_production_sop.md`

主要实现：

- 说明如何准备产品资料。
- 说明如何生成 C/B/A 语料。
- 说明如何创建内容候选和因子标注。
- 说明如何运行发布前预测。
- 说明如何人工发布和填写发布记录。
- 说明 T+3/T+7 如何复盘。
- 说明如何读取规则更新建议和下一轮内容计划。
- 说明哪些数据不能伪造。

测试要求：

- 使用 SOP 能跑通 demo 产品。
- SOP 与 README 不冲突。

完成标准：

- 非程序员可按 SOP 完成一次真实项目试生产。

## 11. 总体验收顺序

1. 先验收 Phase 1 项目骨架。
2. 再验收 Phase 2 ABC 编译。
3. 再验收 Phase 3 内容候选和因子标注。
4. 再验收 Phase 4 发布前预测。
5. 再验收 Phase 5 发布记录与复盘。
6. 再验收 Phase 6 归因报告。
7. 再验收 Phase 7 规则进化和下一轮内容计划。
8. 最后在条件满足时验收 Phase 8 Higgsfield real 和 Phase 9 SOP。

