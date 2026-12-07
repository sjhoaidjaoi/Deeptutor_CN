# Phase 02.1-R1 变更摘要

## 生产代码

- `deeptutor/services/llm/request_budget.py`
  - 以 `sent_at` 为不可逆发送消费事实。
  - 原子发送授权与明确失败异常。
  - 过期回收与授权竞态保护。
  - NORMAL/OFFLINE_TEST/LIVE_TEST 模式。
  - HTTPX root、代理、mount 全覆盖。
  - 缺失上下文与元数据 GET 例外。
  - 逻辑请求/attempt、测试运行范围、估算 Token 分栏。
- `deeptutor/services/llm/metrics.py`
  - 记录 service_type、逻辑/实际 request ID、usage_source。
- `deeptutor/services/llm/usage_ledger.py`
  - 原用量 JSON 增加归属字段，仍复用 `llm_calls`。
- `deeptutor/services/embedding/adapters/dashscope_native.py`
  - DashScope v2 AsyncClient + 注入 HTTPX + `max_retries=0`。
  - 文本/多模态精确网络预算。
  - 旧 SDK 明确 invocation-level 回退。
- `deeptutor/services/config/runtime_settings.py`
  - 严格整数配置校验。
  - 测试/LIVE 身份不再由用户设置文件控制。
- `deeptutor/services/config/test_runner.py`
  - 每次配置测试运行使用独立预算范围。
- `deeptutor/api/routers/settings.py`
  - strict int 请求模型。
  - 忽略并固定旧客户端测试模式字段。

## 测试

- 保留原有 6 个预算测试并增加 2 个缺陷复现。
- 新增 `test_request_budget_r1.py`，覆盖代理、流、多线程、多进程、模式、
  归属与配置边界。
- 新增 `test_dashscope_native_budget.py`，覆盖当前 Native 文本/多模态路径。

## 未变更

- 未升级 DeepTutor，未重装环境。
- 未修改用户模型、Embedding、1024 维配置。
- 未迁移数据库或会话。
- 未修改 UI 布局。
- 未重构 Agent Runtime。
- 未进入 Phase 02.2。
