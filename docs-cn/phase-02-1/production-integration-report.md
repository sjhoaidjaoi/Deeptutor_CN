# 生产调用链接入报告

## 已验证

`tests/services/llm/test_request_budget.py` 使用项目现有生产 Adapter：

- `OpenAICompatProvider` 指向 `127.0.0.1` 临时 HTTP 服务；
- `build_openai_client()` 指向同一服务并发发起 100 个请求；
- `OpenAICompatibleEmbeddingAdapter` 发送真实本地 Embedding POST；
- 测试凭证为合成值，未读取原版用户凭证。

预算为 1 时，本地服务只收到第一个请求；第二个请求在服务端收到前被拒绝。
并发预算为 10、请求数为 100 时，本地服务实际收到 10 个请求，90 个被拒绝。

重试预算为 2 且本地服务持续返回 503 时，实际发送恰好 2 次，第三次发送
在本地服务前被拒绝。响应使用 `retry` 标记归属。

## 未覆盖

真实供应商端到端调用未执行。外部 CLI/Agent SDK 内部请求、SDK 内部未暴露
的重试、模型目录探测，以及图片/视频/TTS/STT 请求不属于本阶段已覆盖的
LLM/Embedding 传输边界。
