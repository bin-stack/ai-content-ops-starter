# Agent 架构设计与落地说明

当前 v0.2-agent 采用“主编排器 + 薄封装专家 Agent”的实现方式，不重写 v0.1-mvp 的业务规则。

## 1. 设计目标

- 保留原有 Python CLI 和本地 YAML / Markdown 文件流。
- 把阶段顺序、前置检查、demo 数据授权和合规边界集中到 agent 层。
- 让后续可以替换单个 Agent 的内部实现，例如从本地规则升级到 LLM 或外部工具。
- 不引入自动发布、账号 Cookie、隐藏接口抓取、自动规则写回或真实 Higgsfield 调用。

## 2. 新增模块

- `src/agents/context.py`：agent 运行上下文和结构化运行报告。
- `src/agents/guard.py`：合规边界和 demo 数据授权检查。
- `src/agents/orchestrator.py`：主 Orchestrator 与各 Phase 的薄封装 Agent。
- `scripts/run_agent_pipeline.py`：agent pipeline CLI。

## 3. Agent 列表

| Agent | 对应阶段 | 当前实现 |
|---|---|---|
| ProductFactAgent | Phase 1 | 校验 `product_asset.yaml` 完整性 |
| CSemanticAgent | Phase 2 | 调用 `write_c` |
| BPlatformAgent | Phase 2 | 调用 `write_b` |
| AConversionAgent | Phase 2 | 调用 `write_a` |
| CandidateAgent | Phase 3 | 调用 `write_demo_candidates` |
| BlindPredictionAgent | Phase 4 | 调用 `predict_project` |
| PublishRegistryAgent | Phase 5 | 仅在 `--demo-sample` 下创建 demo 发布记录 |
| RetroAgent | Phase 5 | 仅在 `--demo-sample` 下创建 demo 复盘 |
| CalibrationAgent | Phase 5 | 调用 `calibrate_prediction` |
| AttributionAgent | Phase 6 | 调用 `generate_project_attribution_reports` |
| RuleEvolutionAgent | Phase 7 | 调用 `evolve_project`，只输出建议 |

## 4. 运行方式

生成到发布前盲预测：

```bash
python3 scripts/run_agent_pipeline.py --project demo-product --stage to-prediction --mode local
```

基于已有真实 publish / retro 生成报告：

```bash
python3 scripts/run_agent_pipeline.py --project demo-product --stage reports
```

跑 demo 闭环时必须显式声明 demo 数据：

```bash
python3 scripts/run_agent_pipeline.py --project demo-product --stage demo-closed-loop --demo-sample
```

不带 `--demo-sample` 时，agent 层会拒绝创建 `demo_sample_not_real` 发布记录和复盘。

## 5. 外部插件与工具接入位置

当前不真实调用外部插件。后续可按以下边界接入：

- Higgsfield：只放在 `src/higgsfield/adapter.py` 后面，继续保留 local/manual/mock/real 降级。
- AI 复测：优先作为人工或明确工具结果写入 `retro.md`，不得伪造。
- 搜索 / GEO / AEO 复测：优先作为人工或明确工具结果写入 `retro.md`，不得伪造排名。
- 模型 API：可替换 C/B/A 或 Candidate Agent 内部实现，但输出必须仍落到现有文件 schema。
- 浏览器或自动化工具：不得读取账号密码、Cookie 或隐藏接口，不得自动发布。

## 6. 下一步建议

1. 把 ProductFactAgent 扩展成表单/问答式产品事实补全。
2. 把 CandidateAgent 从固定 demo 候选升级为基于 A/B/C 的真实候选生成。
3. 为 BlindPredictionAgent 增加不可覆盖预测保护。
4. 为 RuleEvolutionAgent 增加人工审批后的规则版本管理。
5. 在真实试生产后，再考虑 SQLite 和 Web UI。

