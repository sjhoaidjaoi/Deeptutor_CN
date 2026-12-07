# Phase 02.1-R1 验收报告

## 结论

BUDGET-001～006 的定向缺陷已修复。两个原始预算绕过均先复现、后修复；
预算消费现在由不可逆 `sent_at` 决定，过期预留只能在原子事务中回收，不能
重新获得发送授权。OpenAI-compatible、HTTPX 代理/mount、嵌套调用归属和当前
DashScope Native 路径均完成本地生产链路补验。

本轮没有发起真实付费模型或真实 Embedding 调用。

## 验收状态

| 状态项 | 状态 | 摘要 |
|---|---|---|
| `INTERRUPTED_BUDGET_STATUS` | PASS | 真实 SSE 中断后第二次发送前拒绝，本地仅 1 请求 |
| `EXPIRED_RESERVATION_STATUS` | PASS | 过期/取消/重复授权均原子拒绝 |
| `PROXY_BUDGET_STATUS` | PASS | 显式代理、env 代理、NO_PROXY、mount、重试均受治理 |
| `MISSING_CONTEXT_STATUS` | PASS | 非元数据 POST 无上下文明确拒绝 |
| `RUNTIME_MODE_STATUS` | PASS | NORMAL/OFFLINE_TEST/LIVE_TEST 隔离通过 |
| `DASHSCOPE_NATIVE_BUDGET_STATUS` | PASS | SDK 2.1.5 AsyncClient 精确 HTTP 发送治理 |
| `MULTIPROCESS_BUDGET_STATUS` | PASS | 12 个独立进程预算 5：5 通过、7 拒绝 |
| `USAGE_ATTRIBUTION_STATUS` | PASS | Provider/模型/服务/attempt/重试/fallback 正确 |
| `BUDGET_CONFIG_STATUS` | PASS | 非法类型、小数、NaN、Infinity、越界拒绝 |
| `REGRESSION_STATUS` | PASS | 61 + 277 专项/增量 Python 回归通过 |
| `OFFLINE_ISOLATION_STATUS` | PASS | QUICK 在 AppContainer 且网络禁用下通过 |
| `ZERO_PAID_CALL_STATUS` | PASS | 真实付费调用 0 |
| `SECURITY_STATUS` | PASS | 未读取/输出真实 Key，未包含数据库/会话/知识库 |
| `GIT_STATUS` | PASS | 独立本地提交，未推送远程 |
| `PHASE_02_1_R1_STATUS` | ACCEPTED_FOR_LOCAL_REVIEW | 等待负责人验收，未进入 Phase 02.2 |

## 关键行为证据

- 预算 1，首个请求已发送且流式中断：本地服务收到 1 次，第二次网络前拒绝。
- 旧预留过期回收后调用 `mark_request_sent()`：抛出
  `ModelBudgetReservationError`，底层 transport 不执行。
- 线程预算 5：5 次成功、15 次拒绝、5 条 `sent_at`。
- 多进程预算 5：5 次成功、7 次拒绝、5 条 `sent_at`。
- OpenAI SDK 自动重试预算 1：首次 429 后，代理只收到 1 次。
- DashScope 500：`max_retries=0`，本地只收到 1 次，数据库状态为 `failed`。
- 空 `usage.sqlite3`：配置 limit 正常返回，`used=0` 且 remaining 正确。

## QUICK

QUICK 原入口真实状态为 PASS，`exit_code=0`。执行边界为
`windows_appcontainer=true`、无网络 capability、loopback 探针均不可连接。
没有删除 AppContainer 前置检查，也没有把 BLOCKED 改写为 PASS。

## 限制

外部 CLI/旧 SDK 的不可观测内部发送仍只能是 invocation-level，不可称为精确
网络发送硬上限。完整清单见 `remaining-issues.md`。

## 交付

- 原始专项 pytest：`request-budget-r1-pytest.log/.xml`
- 原始增量回归：`related-regression-pytest.log/.xml`
- QUICK 证据：`logs/quick/run.json`
- 评审压缩包：`phase-02-1-r1-review.zip`
