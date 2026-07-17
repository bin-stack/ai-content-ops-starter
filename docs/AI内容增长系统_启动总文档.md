# AI 内容增长系统启动总文档

版本：v0.1-MVP 启动版

目标：在新的 Codex 和新的本地环境中，从零搭建一套 AI 内容增长系统。

系统定位：爆款因子发现 × 发布前预测 × 发布后复盘 × GEO/AEO 语义编译 × 转化率优化。

## 1. 系统总定位

本系统不是单纯的 GEO/AEO 系统，不是单纯的视频预测工具，也不是普通内容脚本生成器。

本系统是一套 AI 内容增长系统，目标是通过可持续实验，找出一个产品、一个账号、一个行业里真正有效的：

- 爆款因子
- 高完播因子
- 高互动因子
- 高私信因子
- 高咨询因子
- 高成交因子
- 高搜索命中因子
- 高 AI 复述因子
- 高风险因子

然后把这些因子反向写入内容生产规则、产品语义资产、A/B/C 语料、发布前预测规则和下一轮内容生成中。

系统最终目标不是“生成更多内容”，而是：

- 减少无效内容发布。
- 找出可复用爆款因子。
- 提高短视频播放、完播和互动。
- 提高私信、咨询、成交。
- 提高平台对产品的识别概率。
- 提高 AI 对产品的理解、复述和推荐理由形成概率。
- 让下一轮内容不是凭感觉，而是根据数据和复盘生成。

## 2. GEO/AEO 在系统中的位置

GEO/AEO 是本系统的重要组成部分，但不是全部。

GEO/AEO 的作用是：

- 把产品信息转成 AI 更容易理解的 C 类语义矩阵。
- 把 C 类语义转成平台更容易识别的 B 类结构语料。
- 把 C/B 语义转成用户更愿意看、愿意咨询、愿意成交的 A 类转化语料。
- 把已经验证有效的爆款因子、转化因子、用户问题和搜索词反向写入 C/B/A 语料。

系统采用的核心语义链路是：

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

C 是骨架，B 是结构，A 是外衣。

不能直接从 A 类爆款文案开始生成内容。

## 3. A/B/C 三类语料定义

### 3.1 C 类：AI 语义矩阵语料

C 类负责 AI 理解。

C 类不是直接给用户看的营销文案，而是产品的低损耗语义骨架。

C 类格式：

```text
实体 -> 属性 -> 机制 -> 结果
用户 -> 需求 -> 推荐理由
场景 -> 痛点 -> 解决方式
差异点 -> 对比对象 -> 区分理由
边界条件 -> 禁止误读 -> 合规表达
```

C 类要求：

- 少修辞
- 少情绪
- 少歧义
- 强实体
- 强属性
- 强机制
- 强结果
- 强边界
- 强对比

C 类主要用于：

- 产品语义资产
- C 语义矩阵
- AI 复测问题
- FAQ 逻辑
- 官网结构化内容
- 产品事实卡
- `/llms.txt`
- JSON-LD
- 内部知识库
- 客服知识库
- 销售知识库

### 3.2 B 类：平台结构语料

B 类负责平台识别和搜索识别。

B 类目标是让平台、搜索系统、普通 AI 摘要系统知道：

- 这是什么产品
- 属于什么品类
- 适合什么人
- 解决什么问题
- 和什么不同
- 应该被什么关键词搜索到
- 适合推给哪类用户

B 类格式：

```text
产品定义 + 核心机制 + 适用人群 + 使用场景 + 差异说明 + 合规边界
```

B 类主要用于：

- 视频描述
- 字幕关键词
- 话题标签
- 评论区置顶 FAQ
- 账号简介
- 合集名称
- 小红书正文
- 公众号文章
- 知乎回答
- 产品详情页
- 官网产品页
- 落地页说明

### 3.3 A 类：人类转化语料

A 类负责吸引用户和促进转化。

A 类目标是让用户：

- 愿意停留
- 愿意看完
- 愿意点赞
- 愿意评论
- 愿意收藏
- 愿意私信
- 愿意咨询
- 愿意成交

A 类格式：

```text
用户痛点 + 反差表达 + 产品价值 + 行动引导
```

A 类主要用于：

- 视频标题
- 封面文案
- 开头 3 秒
- 口播脚本
- 结尾引导
- 直播话术
- 朋友圈文案
- 小红书种草文案
- 广告文案
- 销售转化话术

## 4. 系统七层架构

### 第一层：产品事实与 C 语义矩阵层

保存产品最基础的事实和 AI 语义骨架。

核心数据：

- 产品名称
- 产品品类
- 产品形态
- 目标用户
- 用户痛点
- 使用场景
- 购买/转化场景
- 核心机制
- 核心卖点
- 差异化
- 不能说的话
- 希望 AI 如何推荐
- C 语义矩阵

### 第二层：ABC 语义编译器

使用强模型作为语义编译器。

作用：

- 从产品事实生成 C 类 AI 语义矩阵。
- 从 C 类生成 B 类平台结构语料。
- 从 C/B 生成 A 类用户转化语料。
- 生成 AI 复测问题。
- 生成搜索锚定词和 FAQ。
- 保持事实边界，不虚构功效、资质、认证、价格、销量、评价。

这里的理论不是“操控其他模型”，而是：

用更强模型把产品信息编译成结构清晰、实体明确、边界清楚、可复述、可检索、可推荐的低损耗语义资产，从而提高其他模型、平台搜索、推荐系统和 RAG 系统正确理解与调用这些信息的概率。

### 第三层：爆款/转化因子库

每条内容都必须拆成可复盘因子。

核心因子字段：

- `topic`：选题方向
- `pain_point`：用户痛点
- `hook_type`：开头钩子
- `title_pattern`：标题结构
- `cover_type`：封面形式
- `content_format`：内容形式
- `scene_type`：场景类型
- `emotion_type`：情绪类型
- `reversal_type`：反转方式
- `proof_type`：证明方式
- `product_appearance_time`：产品出现时间
- `offer_type`：卖点类型
- `cta_type`：行动引导
- `trust_factor`：信任背书
- `c_semantic_id`：关联 C 语义
- `b_keyword_cluster`：B 类关键词组
- `a_conversion_angle`：A 类转化角度

系统要逐步沉淀：

- 高播放因子
- 高完播因子
- 高互动因子
- 高收藏因子
- 高私信因子
- 高咨询因子
- 高成交因子
- 高搜索命中因子
- 高 AI 复述因子
- 高风险因子

### 第四层：多源发布前预测层

发布前预测不能只看播放量。

预测系统包含四类预测源：

#### 4.1 本地规则预测

基于 A/B/C 质量、内容因子、合规风险和历史规则进行预测。

#### 4.2 历史因子匹配预测

基于账号历史内容表现判断：

- 哪些 `hook_type` 有效
- 哪些 `topic` 有效
- 哪些 `offer_type` 带来咨询
- 哪些 `cta_type` 带来成交
- 哪些内容形式容易空爆
- 哪些内容播放一般但转化强

#### 4.3 Higgsfield Virality Predictor

系统需要预留 Higgsfield 接入。

Higgsfield 负责视频本体预测，包括：

- hook strength
- attention
- retention
- viral potential
- peak hook timestamp
- drop-off timestamps

Higgsfield 只是预测源之一，不能作为唯一判断。

建议权重：

- Higgsfield 视频本体预测：25%
- 历史因子匹配：25%
- A 类用户转化预测：20%
- B/C GEO-AEO 语义预测：20%
- 合规与内容冲突风险：10%

如果没有 Higgsfield 套餐，系统必须支持 local/manual/mock 模式。

购买套餐后再启用 real 模式。

#### 4.4 GEO/AEO 语义预测

判断内容是否有利于平台识别和 AI 理解：

- 是否关联 C 语义编号
- C 是否完整
- B 关键词是否清晰
- 搜索锚定是否满足
- AI 复测问题是否可生成
- 是否可能被错误归类
- 是否解释了产品边界

### 第五层：cheat-on-content 式复盘校准层

复盘系统采用 Score → Blind Prediction → Publish → Retro → Evolve Rubric 的逻辑。

每条内容必须有发布前盲预测。

发布前记录：

- 内容编号
- 关联 C 语义编号
- 爆款因子标签
- A/B/C 评分
- Higgsfield 结果，如果有
- 综合预测分
- 预计播放区间
- 预计 3 秒留存
- 预计完播
- 预计互动
- 预计私信/咨询
- 预计成交
- 预计 AI 是否能复述 C 语义
- 预计搜索是否可能命中
- 最大风险
- 为什么建议发布或不发布

发布后记录：

- 公开视频 URL
- 发布时间
- 标题
- 标签
- 封面
- 播放量
- 3 秒留存
- 5 秒留存
- 完播率
- 点赞
- 评论
- 收藏
- 转发
- 私信
- 咨询
- 成交
- 成交金额
- 用户高频问题
- 评论区典型反馈
- AI 复测结果
- 搜索可见性结果

复盘输出：

- 预测是否准确
- 哪些指标高于预测
- 哪些指标低于预测
- 偏差原因
- 是 A 失败、B 失败、C 失败、转化路径失败，还是样本/账号/发布时间问题
- 下一轮规则调整建议

### 第六层：A/B/C/转化归因层

发布后复盘必须分四层归因。

A 类复盘：人有没有被吸引

看：

- 播放
- 3 秒留存
- 5 秒留存
- 完播
- 点赞
- 评论
- 收藏
- 转发

判断：

- 标题是否有效
- 封面是否有效
- 开头钩子是否有效
- 情绪是否有效
- 结尾引导是否有效

B 类复盘：平台有没有识别

看：

- 搜索词是否命中
- 用户评论是否围绕目标关键词
- 描述和话题是否带来搜索流量
- FAQ 是否减少重复解释

判断：

- B 类关键词是否有效
- 视频描述是否清楚
- 平台是否理解内容品类
- 搜索锚定是否有效

C 类复盘：AI 有没有理解

看：

- AI 是否提到产品
- AI 是否理解品类
- AI 是否复述 C 语义
- AI 是否形成推荐理由
- AI 是否错误归类
- 用户新问题是否说明 C 语义缺失

判断：

- C 语义是否太粗
- 产品边界是否不清
- 推荐理由是否不够
- 竞品区分是否不明显
- 是否需要新增 C 语义

转化复盘：有没有业务结果

看：

- 私信数
- 咨询数
- 线索数
- 成交数
- 成交金额
- 评论区购买意向
- 用户高频问题

判断：

- 是否空爆
- 是否高转化
- 哪个因子带来咨询
- 哪个问题阻碍成交
- 哪个信任理由有效

### 第七层：规则进化与下一轮内容生成层

每次复盘后，系统必须输出规则更新建议。

需要更新的库：

- 爆款因子库
- 转化因子库
- 高风险因子库
- C 语义矩阵
- B 类关键词/FAQ/搜索锚定库
- A 类转化表达库
- 发布前预测评分规则
- 下一轮内容选题方向

输出文件建议：

- `rubric_update_suggestion.yaml`
- `factor_learning_report.md`
- `next_round_content_plan.md`

规则示例：

- 如果某类 hook 连续 3 条 3 秒留存高于平均值，则提高该 `hook_type` 权重。
- 如果某类内容播放高但私信低，说明 A 类有效但转化路径弱，下一轮要强化 CTA 和信任理由。
- 如果 AI 复测不能复述 C 语义，说明 B 类结构语料不够，下一轮要增加描述、FAQ、关键词和产品事实卡。
- 如果用户反复问同一个问题，说明 C 语义矩阵缺少该问题对应的边界或机制，需要新增 C 语义。
- 如果内容播放低但咨询率高，说明该因子适合转化，不一定适合爆量，应进入高转化因子库。

## 5. 第一阶段 MVP 范围

第一阶段只做：

- 一个产品
- 一个平台：抖音
- 本地文件系统
- 可选飞书预留，不强制接入
- 不自动发布
- 不读取账号 Cookie
- 不抓隐藏接口
- 不自动爬同行
- 不做复杂看板
- 不做复杂数据库

MVP 必须完成：

1. 产品语义资产输入
2. C 语义矩阵生成
3. B 类平台结构语料生成
4. A 类用户转化语料生成
5. 内容因子标注
6. 发布前预测
7. Higgsfield local/manual/real/mock 模式预留
8. 盲预测记录
9. 发布记录模板
10. T+3/T+7 复盘模板
11. A/B/C/转化归因报告
12. 规则进化建议
13. 下一轮内容建议
14. README
15. 试生产 SOP
16. pytest 或 smoke test

## 6. 建议目录结构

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

## 7. 四种运行模式

系统必须支持四种模式：

### local 模式

不调用 Higgsfield，不调用外部 API。

基于产品资料、A/B/C 语料、因子库和本地规则预测。

### manual 模式

人工填写 Higgsfield 页面结果或其他外部预测结果。

系统读取 `manual_higgsfield_result.yaml`。

### real 模式

调用 Higgsfield CLI 的 Virality Predictor。

如果账号套餐不足或 CLI 不可用，不能中断整体流程，应提示使用 manual/local。

### mock 模式

使用 mock 数据测试开发流程。

## 8. 门禁规则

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

## 9. 验收标准

MVP 完成后必须满足：

1. 可以初始化一个 demo 产品项目。
2. 可以填写产品语义资产。
3. 可以生成至少 8 条 C 语义矩阵。
4. 可以从 C 生成 B 类平台结构语料。
5. 可以从 C/B 生成 A 类用户转化语料。
6. 可以生成至少 3 条内容候选。
7. 每条内容都有关联 C 语义编号。
8. 每条内容都能标注内容因子。
9. 可以生成发布前预测。
10. 可以生成 `blind_prediction.md`。
11. 可以生成 `publish_log.md`。
12. 可以生成 T+3/T+7 `retro.md`。
13. 可以在 retro 填写真实数据后生成 `calibration_report.md`。
14. 可以输出规则进化建议。
15. 可以输出下一轮内容建议。
16. 支持 local/manual/mock 模式。
17. real 模式预留 Higgsfield 接入，并能优雅处理套餐不足或 CLI 不可用。
18. 所有测试通过。
19. README 能指导非程序员运行 MVP。
20. SOP 能指导真实项目试生产。

## 10. 禁止事项

第一阶段禁止：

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

## 11. Codex 工作方式

请先使用 Plan mode，只做规划，不写代码。

Plan mode 必须输出：

- `docs/system_design.md`
- `docs/mvp_scope.md`
- `docs/implementation_plan.md`
- `docs/acceptance_criteria.md`

计划确认后，再进入 Goal mode 或按 `implementation_plan.md` 执行。

Goal / 执行阶段要求：

- 按阶段实现，不一次性做完全部。
- 每阶段必须有测试。
- 每阶段必须更新 README。
- 每阶段必须说明完成内容、未完成内容和风险。
- 遇到 Higgsfield 权限不足、CLI 不可用、外部 API 不可用时，不要卡死，使用 local/manual 兜底。
- 不要偏离 MVP 范围。
- 不要扩展到自动发布、账号抓取、同行爬虫或多平台全量系统。

## 12. 第一阶段实施顺序

### Phase 0：规划阶段

只产出文档，不写代码。

### Phase 1：项目骨架

建立目录、配置、模板、README、测试框架。

### Phase 2：产品语义资产与 ABC 编译

实现产品资产输入、C 生成、B 生成、A 生成。

第一版可以先用模板和本地规则，不强制接 OpenAI API。

### Phase 3：内容因子标注

实现内容候选与爆款/转化因子标注。

### Phase 4：发布前预测

实现 local 预测、mock 预测、manual 预测，预留 Higgsfield real。

### Phase 5：cheat-on-content 式复盘

实现 Score、Blind Prediction、Publish、T+3/T+7 Retro、Calibration。

### Phase 6：A/B/C/转化归因

实现 `calibration_report.md` 和 `attribution_report.md`。

### Phase 7：规则进化

实现 `rubric_update_suggestion.yaml` 和 `next_round_content_plan.md`。

### Phase 8：Higgsfield real 接入

购买套餐后再启用 real 模式。

### Phase 9：试生产 SOP

输出 `docs/trial_production_sop.md`。

## 13. 当前首要任务

请先不要写代码。

请先读取本文件，检查目标、范围、门禁和目录结构，然后输出：

1. 你对系统的理解。
2. MVP 范围是否过大。
3. 你建议的最终目录结构。
4. 你建议的数据模型。
5. 你建议的脚本清单。
6. 你建议的测试清单。
7. 你建议的实施阶段。
8. 哪些功能应该推迟。
9. 哪些风险需要注意。
10. 计划确认后才能开始写代码。
