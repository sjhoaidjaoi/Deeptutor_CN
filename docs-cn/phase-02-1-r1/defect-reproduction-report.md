# Phase 02.1-R1 缺陷复现报告

## 复现顺序

1. 在修改生产代码前，先新增两个回归测试。
2. 用当前 Phase 02.1 提交运行，确认测试失败。
3. 修改预算状态机，再运行同一测试确认通过。

## BUDGET-001：已发送请求因 `interrupted` 释放额度

测试：

`tests/services/llm/test_request_budget.py::test_sent_interrupted_request_keeps_its_budget_slot`

修复前真实输出：

```text
Failed: DID NOT RAISE ModelBudgetExceeded
```

复现过程：

1. `llm_max_calls=1`。
2. `reserve_request()` 获得请求 A。
3. `mark_request_sent()` 将 A 标记为已发送。
4. `settle_usage(..., status="interrupted")`。
5. 第二次 `reserve_request()` 错误获得新预留。

根因是预算计数依赖可变的 `status`，而 `interrupted` 不在旧计数字段中。R1
改为以不可逆的 `sent_at IS NOT NULL` 作为发送消费事实。

## BUDGET-002：过期预留重新获得发送授权

测试：

`tests/services/llm/test_request_budget.py::test_expired_reservation_cannot_be_authorized_for_send`

修复前真实输出：

```text
AttributeError: module 'deeptutor.services.llm.request_budget' has no attribute 'ModelBudgetReservationError'
```

该测试同时证明旧实现没有可识别的“发送授权失败”语义。R1 增加
`ModelBudgetReservationError`，并在 `BEGIN IMMEDIATE` 事务中验证：

- 预留存在；
- 状态为 `reserved`；
- `sent_at` 为空；
- 预留未过期；
- 条件更新受影响行数恰好为 1。

## 真实流式中断

测试：

`tests/services/llm/test_request_budget_r1.py::test_real_stream_interruption_keeps_budget_and_blocks_second_send`

使用真实 `OpenAICompatProvider.chat_stream()` 和本地 SSE 服务。服务发送首个
chunk 后关闭连接，触发真实流式传输中断。结果：

- 本地服务收到 1 个 POST；
- 首个请求保留 `sent_at`；
- 第二次请求在本地网络发送前被预算拒绝；
- 本地服务最终仍只收到 1 个请求。

## 修复后

最终专项批次：`61 passed`。

原始结果：

- `request-budget-r1-pytest.log`
- `request-budget-r1-pytest.xml`
