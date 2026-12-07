# Phase 02.1 验收报告

## 结论

预算控制已进入 OpenAI-compatible、Anthropic、Azure OpenAI、
OpenAI Codex、CodeBuddy HTTP、LLM Provider 重试/fallback、LLM/Embedding
传输和外部 Agent invocation 的真实生产调用边界。达到上限后，请求在本地
隔离服务收到前被拒绝；100 并发、预算 10 的结果为实际收到 10 个请求。

本轮没有发起真实付费模型调用。本地假服务通过仅证明生产调用链和预算逻辑
经过验证，不代表供应商端到端或真实费用验收完成。

## 验收状态

| 状态项 | 状态 | 说明 |
|---|---|---|
| MODEL_CALL_INVENTORY_STATUS | PASS | 已输出源码路径、传输、重试、用量和覆盖范围 |
| BUDGET_CONTRACT_STATUS | PASS | 服务端上下文、request_id、owner/session/turn/task 与来源完整 |
| PRODUCTION_INTEGRATION_STATUS | PASS | 生产 Adapter 通过隔离本地 HTTP 验证 |
| CONCURRENCY_BUDGET_STATUS | PASS | 100 并发上限 10，实际接收 10 |
| RETRY_BUDGET_STATUS | PASS | Provider 重试重新预留并在第三次发送前拒绝 |
| BACKGROUND_CALL_STATUS | PASS | 无 session 调用进入 owner/global；后台来源可归属 |
| EMBEDDING_BUDGET_STATUS | PASS | LLM/Embedding 独立计数并由生产 Embedding Adapter 验证 |
| USAGE_ATTRIBUTION_STATUS | PASS | 原版 SQLite 增量扩展，request_id 防重复结算 |
| STREAMING_CANCEL_STATUS | PASS | 发送前后取消规则明确；既有流中断回归通过 |
| AGENT_COMPATIBILITY_STATUS | PASS | Agent/Runtime/Subagent 141 项回归通过 |
| STORAGE_COMPATIBILITY_STATUS | PASS | 原版 SQLite/JSON 增量扩展，无数据库迁移 |
| OFFLINE_ISOLATION_STATUS | PASS_FOR_TASK | 本轮无真实凭证继承与外部调用；QUICK AppContainer 入口因当前普通进程被安全拒绝 |
| REGRESSION_STATUS | PASS | 各回归批次执行计数 1796 项通过（含重叠），无历史失败改写 |
| SECURITY_STATUS | PASS | 未读取/输出 API Key，未修改真实会话或知识库 |
| GIT_STATUS | PASS | 独立本地提交，未推送、未改写历史 |
| PHASE_02_1_STATUS | ACCEPTED_FOR_LOCAL_REVIEW | 待负责人验收；未进入 Phase 02.2 |

## 限制

外部 CLI/SDK 内部子请求、模型目录探测及图片/视频/TTS/STT 不在精确计数
范围。Token/金额硬上限未实现。
