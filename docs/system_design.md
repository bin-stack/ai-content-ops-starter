# AI 内容增长系统系统设计

本文档是 Phase 0 规划产物，依据 `docs/AI内容增长系统_启动总文档.md` 编写。本文只描述系统设计，不实现业务代码。

## 1. 系统定位

AI 内容增长系统不是单纯的 GEO/AEO 系统、视频预测工具或内容脚本生成器，而是一套围绕“内容实验 -> 数据复盘 -> 规则进化 -> 下一轮内容生成”的增长闭环系统。

系统目标：

- 减少无效内容发布。
- 找出可复用的爆款、完播、互动、私信、咨询、成交、搜索命中、AI 复述和风险因子。
- 将有效因子反向写入产品语义资产、A/B/C 语料、发布前预测规则和下一轮内容计划。
- 提高平台对产品的识别概率，以及 AI 对产品的理解、复述和推荐理由形成概率。

MVP 阶段只服务一个产品、一个平台：抖音。系统以本地文件系统为数据层，不引入数据库，不自动发布，不读取账号 Cookie，不抓隐藏接口。

## 2. 核心语义链路

系统采用 C/B/A 三层语义编译链路：

```text
产品资料
↓
C 类 AI 语义矩阵
↓
B 类平台结构语料
↓
A 类人类转化语料
↓
发布验证
↓
数据回填
↓
AI 复测
↓
搜索可见性记录
↓
ABC 复盘
↓
C/B/A 规则优化
↓
下一轮内容
```

设计原则：

- C 是骨架，负责 AI 理解和事实边界。
- B 是结构，负责平台识别、搜索识别和关键词锚定。
- A 是外衣，负责用户停留、完播、互动、私信、咨询和成交。
- 内容生成不能直接从 A 类爆款文案开始，必须先有产品事实和 C 语义矩阵。

## 3. 七层架构

### 3.1 产品事实与 C 语义矩阵层

保存产品最基础的事实和 AI 语义骨架。

核心职责：

- 维护产品名称、品类、形态、目标用户、用户痛点、使用场景、购买/转化场景。
- 维护核心机制、核心卖点、差异化、不能说的话、希望 AI 如何推荐。
- 生成并保存 C 类 AI 语义矩阵。

核心文件：

- `projects/<project_id>/product_asset.yaml`
- `projects/<project_id>/c_semantic_matrix.yaml`

### 3.2 ABC 语义编译器层

从产品事实生成 C，从 C 生成 B，从 C/B 生成 A。

核心职责：

- 生成 C 类 AI 语义矩阵。
- 生成 B 类平台结构语料。
- 生成 A 类用户转化语料。
- 生成 AI 复测问题、搜索锚定词和 FAQ。
- 保持事实边界，不虚构功效、资质、认证、价格、销量、评价。

MVP 默认使用模板和本地规则生成，不强制接 OpenAI API。

核心文件：

- `projects/<project_id>/b_platform_semantics.yaml`
- `projects/<project_id>/a_conversion_corpus.yaml`

### 3.3 爆款/转化因子库层

每条内容都必须拆成可复盘因子。

核心字段：

- `topic`
- `pain_point`
- `hook_type`
- `title_pattern`
- `cover_type`
- `content_format`
- `scene_type`
- `emotion_type`
- `reversal_type`
- `proof_type`
- `product_appearance_time`
- `offer_type`
- `cta_type`
- `trust_factor`
- `c_semantic_id`
- `b_keyword_cluster`
- `a_conversion_angle`

核心产物：

- 高播放因子库
- 高完播因子库
- 高互动因子库
- 高私信/咨询/成交因子库
- 高搜索命中因子库
- 高 AI 复述因子库
- 高风险因子库

### 3.4 多源发布前预测层

发布前预测不只看播放量，而是综合视频本体、历史因子、A 类转化、B/C 语义和风险。

预测源：

- local：基于本地规则、A/B/C 质量、因子库和风险规则。
- manual：读取人工填写的外部预测结果，例如 `manual_higgsfield_result.yaml`。
- mock：使用 mock 数据测试开发流程。
- real：预留 Higgsfield CLI Virality Predictor 接入，购买套餐后启用。

建议权重：

- Higgsfield 视频本体预测：25%
- 历史因子匹配：25%
- A 类用户转化预测：20%
- B/C GEO-AEO 语义预测：20%
- 合规与内容冲突风险：10%

MVP 中 real 模式只能预留接口和降级路径。若 Higgsfield 权限不足、CLI 不可用或外部 API 不可用，系统必须提示使用 manual/local，不能中断整体流程。

### 3.5 cheat-on-content 式复盘校准层

复盘采用：

```text
Score -> Blind Prediction -> Publish -> Retro -> Evolve Rubric
```

每条内容必须有发布前盲预测。发布后再填真实数据，形成预测偏差、偏差原因和规则调整建议。

核心产物：

- `blind_prediction.md`
- `publish_log.md`
- `retro.md`
- `calibration_report.md`

### 3.6 A/B/C/转化归因层

发布后复盘必须分四层归因：

- A 类复盘：人有没有被吸引，关注播放、3 秒留存、5 秒留存、完播、点赞、评论、收藏、转发。
- B 类复盘：平台有没有识别，关注搜索词命中、评论关键词、描述/话题带来的搜索流量、FAQ 效果。
- C 类复盘：AI 有没有理解，关注 AI 是否提到产品、理解品类、复述 C 语义、形成推荐理由、错误归类。
- 转化复盘：有没有业务结果，关注私信、咨询、线索、成交、成交金额、购买意向和高频问题。

核心产物：

- `attribution_report.md`
- `calibration_report.md`

### 3.7 规则进化与下一轮内容生成层

每次复盘后，系统必须输出规则更新建议，并写入下一轮内容计划。

需要更新的库：

- 爆款因子库
- 转化因子库
- 高风险因子库
- C 语义矩阵
- B 类关键词/FAQ/搜索锚定库
- A 类转化表达库
- 发布前预测评分规则
- 下一轮内容选题方向

核心产物：

- `rubric_update_suggestion.yaml`
- `factor_learning_report.md`
- `next_round_content_plan.md`

## 4. 数据流

MVP 数据流如下：

1. 填写 `product_asset.yaml`。
2. 生成 `c_semantic_matrix.yaml`。
3. 基于 C 生成 `b_platform_semantics.yaml`。
4. 基于 C/B 生成 `a_conversion_corpus.yaml`。
5. 创建内容候选并关联 `c_semantic_id`。
6. 标注内容因子。
7. 运行 local/mock/manual 预测并生成发布前盲预测。
8. 手动发布到抖音后填写发布记录。
9. T+3/T+7 填写真实数据并生成复盘。
10. 生成校准报告、归因报告、规则更新建议和下一轮内容计划。

## 5. 运行模式

### local 模式

不调用 Higgsfield，不调用外部 API。基于产品资料、A/B/C 语料、因子库和本地规则预测。

### manual 模式

人工填写 Higgsfield 页面结果或其他外部预测结果，系统读取 `manual_higgsfield_result.yaml`。

### mock 模式

使用 mock 数据测试开发流程，确保没有真实外部依赖也能跑通 MVP。

### real 模式

预留 Higgsfield CLI 接入。MVP 不要求真实可用；若套餐不足或 CLI 不可用，必须优雅降级到 manual/local。

## 6. 门禁机制

必须实现以下门禁：

1. 没有产品事实，不生成 C。
2. 没有 C 语义，不生成 B/A。
3. 没有关联 C 语义编号的内容，不进入发布前预测。
4. 没有发布前盲预测，不允许进入发布记录。
5. 没有公开视频链接，不进入搜索可见性和 AI 复测。
6. 没有 T+3/T+7 复盘，不允许该方向继续放大。
7. 不能伪造 Higgsfield 分数。
8. 不能伪造搜索排名。
9. 不能伪造 AI 复测结果。
10. 不能伪造成交数据。
11. 不能使用隐藏文本、关键词堆砌、虚假评价等方式欺骗平台或 AI。
12. 不能承诺“保证爆款”或“保证 AI 推荐”。

## 7. 建议目录结构

```text
ai-content-growth-system/
  README.md
  requirements.txt
  .env.example
  .gitignore
  config/
    system.yaml
    scoring_weights.yaml
    factor_taxonomy.yaml
    abc_rules.yaml
    risk_rules.yaml
  data/
    products/
    contents/
    predictions/
    retros/
    factors/
    search/
    ai_retests/
  projects/
    demo-product/
      product_asset.yaml
      c_semantic_matrix.yaml
      b_platform_semantics.yaml
      a_conversion_corpus.yaml
      content_candidates/
      videos/
      predictions/
      publish/
      retros/
      reports/
  scripts/
    init_project.py
    generate_c_semantics.py
    generate_b_semantics.py
    generate_a_corpus.py
    tag_content_factors.py
    predict_content.py
    run_higgsfield.py
    generate_blind_prediction.py
    create_publish_log.py
    create_retro.py
    calibrate_prediction.py
    evolve_rubric.py
    generate_next_round_plan.py
    run_pipeline.py
  src/
    core/
    abc/
    prediction/
    retro/
    higgsfield/
    reports/
    utils/
  templates/
    product_asset_template.yaml
    c_semantic_template.yaml
    blind_prediction_template.md
    retro_template.md
    calibration_report_template.md
    next_round_plan_template.md
  docs/
    system_design.md
    mvp_scope.md
    implementation_plan.md
    acceptance_criteria.md
    trial_production_sop.md
  tests/
```

## 8. 主要风险与控制

- 范围膨胀风险：MVP 不做自动发布、多平台、数据库、复杂看板、同行爬虫。
- 数据真实性风险：Higgsfield、搜索排名、AI 复测和成交数据都必须来自真实填写或真实外部结果，不能伪造。
- 预测误用风险：发布前预测只能作为实验决策参考，不能承诺“保证爆款”或“保证 AI 推荐”。
- 语义失真风险：A 类转化语料必须回到 C 类事实边界，不允许虚构资质、功效、价格、销量或评价。
- 外部依赖风险：Higgsfield real、外部 API 和 AI 复测均必须有 local/manual/mock 兜底。

