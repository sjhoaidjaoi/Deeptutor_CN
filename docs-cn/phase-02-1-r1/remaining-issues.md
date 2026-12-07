# 剩余问题与边界

1. 本轮没有真实供应商付费调用，费用和供应商端到端行为仍需项目负责人另行
   授权 LIVE_TEST 才能验证。
2. 外部 CLI/Agent SDK 内部网络请求仍不可逐条观测；这些路径只能做
   invocation-level 预算，不能称为精确网络次数硬上限。
3. Anthropic 等不可注入 transport 的 SDK 路径仍是 invocation/stream
   context 级边界。
4. DashScope v2 精确传输只在已验证的 `2.1.5` API 可用时启用；旧 SDK 回退会
   明确降级为 invocation-level，并在 OFFLINE_TEST 中拒绝。
5. HTTPX 代理覆盖依赖 `0.28.x` 的 `_transport` / `_mounts` 结构。已添加
   版本回归；升级 HTTPX 时必须重新验证。
6. `global` 预算按当前账户 `usage.sqlite3` 统计，不是跨账户或整个部署实例的
   分布式总额。
7. Token/金额硬上限不在本轮范围；本轮治理的是模型请求次数。
8. 图片、视频、TTS、STT 等非 LLM/Embedding 服务未纳入本轮预算范围。
9. 未实现跨设备、跨数据库的预算协调。

这些限制不影响本轮两个已复现绕过的修复、当前生产 OpenAI-compatible 路径、
本地代理路径和 DashScope v2 Native Embedding 路径的验收，但不能被误述为
全供应商、全协议、跨账户的绝对费用上限。
