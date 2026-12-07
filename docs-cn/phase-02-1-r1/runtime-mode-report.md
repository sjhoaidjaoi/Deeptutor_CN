# 运行模式与测试隔离报告

## 服务端模式契约

运行模式只从可信服务端进程环境读取：

| 环境变量 | 值 | 作用 |
|---|---|---|
| `DEEPTUTOR_MODEL_RUNTIME_MODE` | `normal` | 普通用户模式 |
| `DEEPTUTOR_MODEL_RUNTIME_MODE` | `offline_test` | 自动化离线测试 |
| `DEEPTUTOR_MODEL_RUNTIME_MODE` | `live_test` | 显式真实模型测试 |
| `DEEPTUTOR_MODEL_LIVE_TEST_AUTHORIZED` | truthy | LIVE_TEST 显式授权 |
| `DEEPTUTOR_MODEL_TEST_RUN_ID` | 不透明 ID | 独立测试批次范围 |

旧 `DEEPTUTOR_MODEL_BUDGET_TEST_MODE=true` 仅作为服务端 OFFLINE_TEST
兼容别名；不会从用户设置文件读取，也不会写入设置文件。

## NORMAL

- 生产预算可关闭；关闭时保留原版模型调用能力。
- 生产预算开启时，普通用户无需 LIVE_TEST 授权即可按服务/任务/会话/
  账户数据库/global 限制使用模型。
- LIVE 限制不作用于 NORMAL。

## OFFLINE_TEST

- 受治理 HTTP transport 只允许 loopback 主机。
- 外部模型目标在底层 transport 前拒绝。
- 不可注入传输的外部 SDK/CLI invocation 一律拒绝。
- 本地 OpenAI-compatible 服务、DashScope v2 SDK 注入 HTTP client 路径可运行。

## LIVE_TEST

- 默认无授权时拒绝。
- 授权存在但 `live_max_calls` 为 NULL 时拒绝。
- 授权与有限非零预算同时存在时才允许。
- 即使生产预算 `enabled=false`，LIVE_TEST 仍强制跟踪并执行预算。

## 设置 API

`ModelBudgetSettingsUpdate` 仍接受旧客户端字段 `test_mode` 与
`live_enabled` 以保持响应兼容，但写入前显式删除，服务端规范化始终固定为
`false`。

API 的预算整数字段使用 Pydantic strict int，拒绝布尔值、浮点小数、NaN、
Infinity、非法字符串和越界值。

## 测试运行范围

`model_test_run_scope(run_id)` 将同类测试调用归入一个独立批次。
`ConfigTestRunner` 为每次 run 建立独立作用域；不同批次不累计，同一批次
子任务共享 `test_run_max_calls`。

## 验证结果

- NORMAL 预算关闭兼容：PASS
- NORMAL 预算开启、无 LIVE 授权：PASS
- OFFLINE 外部目标拒绝：PASS
- OFFLINE 本地目标允许：PASS
- LIVE_TEST 默认拒绝：PASS
- LIVE_TEST 无有限预算拒绝：PASS
- LIVE_TEST 预算耗尽拒绝：PASS
- 预算关闭不绕过测试隔离：PASS
- 客户端不能提升测试权限：PASS
- 测试模式不写入生产设置：PASS
