# Phase 02.1 模型请求预算与调用治理设计

## 边界

治理实现位于 `deeptutor/services/llm/request_budget.py`，复用原版
`usage.sqlite3`、`TurnUsage`、Provider Factory、Agentic Client、Embedding
Client 与外部 Subagent 注册表，没有建立第二套模型管理或用量系统。

预留在真正发送前执行。OpenAI SDK 和原生 `httpx` 请求通过
`GovernedAsyncTransport` 在每个网络发送边界检查；Anthropic 因当前 SDK
使用不可注入的 `httpx2`，在 `messages.create` 与 `messages.stream` 边界检查。
DashScope SDK 和外部 Agent SDK 只把一次可观测调用计入预算，内部子请求
明确标记为不可精确治理。

## 原子性与状态

预算事件存放在 `model_request_events` 表。`reserve_request()` 使用
SQLite `BEGIN IMMEDIATE`，在同一事务内清理过期预留、检查服务/任务/会话/
全局/测试/LIVE 上限并插入预留。SQLite 事务提供跨线程和跨进程原子性；
WAL 与 30 秒 busy timeout 用于并发和重启恢复。

发送前取消标记 `cancelled_before_send` 并释放额度；已发送后取消标记
`cancelled_after_send` 并保留额度。调用次数按已预留/已尝试发送计算，
成功、失败、流中断与未知用量分别记录。重复结算通过 request_id 更新同一行，
不会重复计数。

Token 和金额硬上限未实现。未知 Token 使用 NULL / `usage_unknown`，不以 0
冒充供应商真实用量。

## 配置

配置位于原版设置服务的 `data/user/settings/model_budget.json`。默认
`enabled=false`，保持旧用户兼容；LIVE 默认 `live_max_calls=0`。空值表示
该范围不限，`0` 表示不允许调用。负数、非整数、布尔值和越界值由设置服务与
API 拒绝。
