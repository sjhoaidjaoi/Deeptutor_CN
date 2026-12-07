# 用量与调用归属报告

原版 `TurnUsage` 扩展为可携带 `owner_id`、`user_id`、`task_id` 和
`background`。服务端从当前认证范围与 Turn 上下文建立归属；客户端不能提交
可信用户 ID 或预算权限。

同一个 `usage.sqlite3` 中：

- `llm_calls` 仍是原有用量账本，并兼容扩展 request/provider/model/
  service_type/status 字段；
- `model_request_events` 记录每个已预留网络尝试的会话、Turn、任务、来源、
  先后请求、重试、fallback、测试模式、HTTP 状态、预算拒绝原因、Token 与耗时。

无 `session_id` 的后台调用仍进入 owner 与全局限额。LLM 与 Embedding 使用
不同 `service_type` 独立统计。旧数据库通过幂等 `ALTER TABLE` 增量扩展，
不迁移到其他数据库。
