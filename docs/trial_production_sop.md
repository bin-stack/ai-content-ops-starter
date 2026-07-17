# AI 内容增长系统试生产 SOP

版本：v0.1-mvp

适用范围：一个产品、一个平台：抖音。本 SOP 面向非程序员执行真实试生产。

## 1. 试生产原则

- 本系统不自动发布内容，所有平台发布都由人工完成。
- 本系统不读取账号密码、不读取 Cookie、不抓隐藏接口、不自动爬同行账号。
- 所有发布后数据必须人工真实填写。
- `demo_sample_not_real` 只能用于演示流程，不可用于真实规则更新。
- local 模式只是本地规则预测，不代表真实平台结果。
- manual 模式用于人工填写 Higgsfield 或其他外部预测结果。
- real 模式等购买 Higgsfield 套餐后再启用；当前不要调用 Higgsfield real。

## 1.1 完整流程地图

本 SOP 依次说明：

- 如何准备一个新产品项目
- 如何填写 `product_asset.yaml`
- 如何生成 C 语义矩阵
- 如何生成 B 类平台结构语料
- 如何生成 A 类用户转化语料
- 如何生成内容候选
- 如何校验内容因子
- 如何生成发布前盲预测
- 如何人工发布
- 如何填写 `publish_log.md`
- 如何填写 T+3/T+7 `retro.md`
- 如何生成 `calibration_report.md`
- 如何生成 `attribution_report.md`
- 如何生成 `rubric_update_suggestion.yaml`
- 如何生成 `factor_learning_report.md`
- 如何生成 `next_round_content_plan.md`

## 2. 准备一个新产品项目

1. 安装依赖：

   ```bash
   python3 -m pip install -r requirements.txt
   ```

2. 初始化项目。示例项目名为 `demo-product`，真实项目可替换为自己的项目 id：

   ```bash
   python3 scripts/init_project.py --project demo-product
   ```

3. 初始化后检查目录：

   ```text
   projects/demo-product/product_asset.yaml
   projects/demo-product/content_candidates/
   projects/demo-product/predictions/
   projects/demo-product/publish/
   projects/demo-product/retros/
   projects/demo-product/reports/
   ```

## 3. 填写 product_asset.yaml

打开：

```text
projects/demo-product/product_asset.yaml
```

必须人工真实填写：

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

不能填写虚假功效、虚假资质、虚假认证、虚假价格、虚假销量、虚假评价。

## 4. 生成 C 语义矩阵

C 类负责 AI 理解和事实边界。

运行：

```bash
python3 scripts/generate_c_semantics.py --project demo-product
```

输出：

```text
projects/demo-product/c_semantic_matrix.yaml
```

如果产品事实不完整，系统会阻止生成 C。

## 5. 生成 B 类平台结构语料

B 类负责平台识别、搜索识别和关键词锚定。

运行：

```bash
python3 scripts/generate_b_semantics.py --project demo-product
```

输出：

```text
projects/demo-product/b_platform_semantics.yaml
```

没有 C 语义时，不允许生成 B。

## 6. 生成 A 类用户转化语料

A 类负责用户停留、完播、互动、私信、咨询和成交引导。

运行：

```bash
python3 scripts/generate_a_corpus.py --project demo-product
```

输出：

```text
projects/demo-product/a_conversion_corpus.yaml
```

没有 C 语义和 B 语料时，不允许生成 A。

## 7. 生成内容候选

确认 C/B/A 语料已生成后运行：

```bash
python3 scripts/tag_content_factors.py --project demo-product
```

输出：

```text
projects/demo-product/content_candidates/content_001.yaml
projects/demo-product/content_candidates/content_002.yaml
projects/demo-product/content_candidates/content_003.yaml
```

每条内容候选必须关联 `c_semantic_id`。

## 8. 校验内容因子

运行：

```bash
python3 scripts/tag_content_factors.py --project demo-product --validate-only
```

每条内容必须包含：

- topic
- pain_point
- hook_type
- title_pattern
- cover_type
- content_format
- scene_type
- emotion_type
- reversal_type
- proof_type
- product_appearance_time
- offer_type
- cta_type
- trust_factor
- c_semantic_id
- b_keyword_cluster
- a_conversion_angle

缺少 `c_semantic_id` 的内容不能进入发布前预测。

## 9. 生成发布前盲预测

local 模式：

```bash
python3 scripts/predict_content.py --project demo-product --mode local
```

mock 模式：

```bash
python3 scripts/predict_content.py --project demo-product --mode mock
```

manual 模式：

1. 人工填写：

   ```text
   projects/demo-product/predictions/manual_higgsfield_result.yaml
   ```

2. 运行：

   ```bash
   python3 scripts/predict_content.py --project demo-product --mode manual
   ```

real 模式：

- 当前只预留。
- 等购买 Higgsfield 套餐并确认 CLI 可用后再启用。
- 当前不要调用 Higgsfield real。

输出：

```text
projects/demo-product/predictions/<content_id>/blind_prediction.md
```

## 10. 人工发布

发布前人工检查：

- 内容是否符合产品事实。
- 是否使用了 C/B/A 语料。
- 是否有关联 C 语义编号。
- 是否有发布前盲预测。
- 是否存在虚假承诺或高风险表达。

然后由人工登录平台发布。系统不自动发布。

## 11. 填写 publish_log.md

真实项目必须人工填写：

- 公开视频 URL
- 发布时间
- 标题
- 标签
- 封面

命令示例：

```bash
python3 scripts/create_publish_log.py \
  --project demo-product \
  --content-id content_001 \
  --public-url https://example.com/your-public-video \
  --published-at "2026-06-15 09:00:00 Asia/Shanghai" \
  --title "真实发布标题" \
  --tags "#真实标签" \
  --cover "cover.png"
```

输出：

```text
projects/demo-product/publish/<content_id>/publish_log.md
```

没有公开视频 URL 时，不允许进入搜索可见性和 AI 复测。

## 12. 填写 T+3/T+7 retro.md

真实项目必须在发布后人工填写真实数据：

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

演示命令：

```bash
python3 scripts/create_retro.py --project demo-product --demo-sample
```

真实项目不要使用 `--demo-sample` 作为规则依据。`demo_sample_not_real` 不代表真实发布表现。

输出：

```text
projects/demo-product/retros/<content_id>/retro.md
```

## 13. 生成 calibration_report.md

运行：

```bash
python3 scripts/calibrate_prediction.py --project demo-product
```

输出：

```text
projects/demo-product/reports/<content_id>/calibration_report.md
```

校准报告用于比较发布前预测和发布后复盘结果。

## 14. 生成 attribution_report.md

运行：

```bash
python3 scripts/generate_attribution_report.py --project demo-product
```

输出：

```text
projects/demo-product/reports/<content_id>/attribution_report.md
```

归因报告判断偏差来自：

- A 类：用户是否被吸引
- B 类：平台是否识别
- C 类：AI 是否理解
- 转化路径：是否带来业务结果
- 样本、账号、发布时间等外部因素

如果 retro 数据不足，不会编造归因结论，只输出待补充数据清单。

## 15. 生成 rubric_update_suggestion.yaml

运行：

```bash
python3 scripts/evolve_rubric.py --project demo-product
```

输出：

```text
projects/demo-product/reports/<content_id>/rubric_update_suggestion.yaml
```

注意：该文件只是建议，不会直接修改 `config/scoring_weights.yaml` 或 `config/factor_taxonomy.yaml`。

## 16. 生成 factor_learning_report.md

同一命令会生成：

```text
projects/demo-product/reports/<content_id>/factor_learning_report.md
```

该报告记录：

- 爆款因子
- 转化因子
- 风险因子
- A/B/C/转化路径学习
- 是否属于高播放、高完播、高咨询、高成交、高搜索命中、高 AI 复述或高风险因子

如果是 `demo_sample_not_real`，只能作为演示，不代表真实学习结论。

## 17. 生成 next_round_content_plan.md

同一命令会生成：

```text
projects/demo-product/reports/<content_id>/next_round_content_plan.md
```

也可使用别名：

```bash
python3 scripts/generate_next_round_plan.py --project demo-product
```

该计划用于下一轮内容方向，不会自动生成发布任务，也不会自动发布。

## 18. 必须人工真实填写的数据

- product_asset.yaml 中的产品事实。
- manual_higgsfield_result.yaml 中的人工外部预测结果。
- publish_log.md 中的公开视频 URL、发布时间、标题、标签、封面。
- retro.md 中的播放、留存、互动、私信、咨询、成交、成交金额、用户问题、评论反馈、AI 复测和搜索可见性。

## 19. 不能伪造的结果

- Higgsfield 分数。
- AI 复测结果。
- 搜索排名或搜索可见性。
- 成交数据。
- 私信、咨询、线索和成交金额。
- 用户评价和评论反馈。

## 20. 禁止事项

- 不自动发布。
- 不读取账号密码。
- 不读取 Cookie。
- 不抓隐藏接口。
- 不自动爬同行账号。
- 不伪造 Higgsfield 分数。
- 不伪造 AI 复测。
- 不伪造搜索排名。
- 不伪造成交数据。
- 不承诺保证爆款。
- 不承诺保证 AI 推荐。

## 21. 试生产完成检查

一次真实试生产至少应产出：

- `product_asset.yaml`
- `c_semantic_matrix.yaml`
- `b_platform_semantics.yaml`
- `a_conversion_corpus.yaml`
- 至少 3 条内容候选
- `blind_prediction.md`
- `publish_log.md`
- `retro.md`
- `calibration_report.md`
- `attribution_report.md`
- `rubric_update_suggestion.yaml`
- `factor_learning_report.md`
- `next_round_content_plan.md`

运行测试：

```bash
python3 -m pytest
```
