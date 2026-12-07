# 预算状态机

## 发送消费事实

预算消费不再由最终业务 `status` 推导。权威条件是：

```sql
sent_at IS NOT NULL OR status = 'reserved'
```

语义：

- `sent_at` 一旦写入不可逆，代表请求可能已经到达网络。
- `reserved` 代表尚未发送但正在占用容量的活动预留。
- 过期、取消和业务终态可以改变 `status`，但不能让 `sent_at` 变为空。
- `rejected` 从不计入实际发送，也不会占用额度。

## 状态转换

| 当前状态 | 操作 | 下一状态 | 是否继续外发 |
|---|---|---|---|
| `reserved` | `mark_request_sent` 成功 | `sent` + `sent_at` | 是 |
| `reserved` | 安全取消 | `cancelled_before_send` | 否 |
| `reserved` | 超过 TTL 后回收 | `cancelled_before_send` | 否 |
| `reserved` | 超过 TTL 后申请授权 | 拒绝，`reservation_expired` | 否 |
| `sent` | 成功 | `success` / `usage_unknown` / `usage_estimated` | 已发送 |
| `sent` | 失败或 HTTP 4xx/5xx | `failed` | 已发送 |
| `sent` | 超时 | `cancelled_after_send`，`sent_at` 保留 | 已发送 |
| `sent` | 流中断或用户取消 | `interrupted` / `cancelled_after_send` | 已发送 |

## 原子发送授权

`mark_request_sent()` 在单个 `BEGIN IMMEDIATE` 事务中读取并条件更新预留。
事务期间验证 TTL、状态、`sent_at` 和受影响行数。失败时抛出
`ModelBudgetReservationError`，底层 transport 不得调用。

同一预留并发授权时，仅一个线程得到：

```text
["already_sent", "authorized"]
```

过期回收与旧预留授权竞态时，最终最多只有一个请求具有 `sent_at`。

## 兼容路径

- `enabled=false` 的 NORMAL 模式：`Reservation.tracked=false`，可正常外发，
  不写预算事件。
- 预留创建后被关闭或重新开启预算：内部调用显式传递 `tracked`，不会把
  “预算关闭”与“数据库丢失”混淆。
- LIVE_TEST：无论生产预算设置是否启用，都强制进入数据库预算路径。

## 用量与计数解耦

- Provider Token 写入 `prompt_tokens` / `completion_tokens` / `total_tokens`。
- 系统估算 Token 写入独立的 `estimated_*_tokens` 字段。
- 未知 Token 保持 NULL，状态为 `usage_unknown`。
- 后续结算不能覆盖已有 Provider 真实 Token，也不能清除 `sent_at`。
