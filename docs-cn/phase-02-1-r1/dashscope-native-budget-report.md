# DashScope Native Embedding 预算报告

## 当前实际路径

用户现有配置保持：

- LLM：`qwen-plus`
- Embedding：`text-embedding-v3`
- 维度：1024
- Adapter：DashScope Native

没有读取或输出真实 API Key，没有更改模型、维度或 Endpoint 配置。

## SDK 精确传输接入

已安装 DashScope `2.1.5` 提供：

- `dashscope.AsyncClient`
- `client.embeddings.create()`
- `client.multimodal.embeddings.create()`
- 可注入 `httpx.AsyncClient`
- `max_retries=0`

Adapter 仍使用原有文本/多模态路由判定，但把 Endpoint 转换为 SDK 服务根，
构造受治理 AsyncClient。每一条真实 HTTP 请求进入
`GovernedAsyncTransport`，因此当前 path 是 per-network-send 治理。

测试使用本地 `127.0.0.1` HTTP 服务，未调用真实百炼 API。

## 验证

| 项目 | 结果 |
|---|---|
| 文本 Embedding | PASS |
| 多模态 Embedding | PASS |
| 1024 维参数保持 | PASS |
| 预算耗尽后 SDK 网络不执行 | PASS |
| SDK 500 响应状态记为 `failed` | PASS |
| SDK 隐藏重试关闭 | PASS，`max_retries=0` 且服务仅收到 1 次 |
| LLM 与 Embedding 独立计数 | PASS |
| 文字版响应非空解析 | PASS |

## 兼容回退

若运行环境没有 DashScope v2 `AsyncClient`，保留旧 `TextEmbedding.call` /
`MultiModalEmbedding.call` 回退。该路径只能观测 SDK invocation：

- 来源明确标记为 `dashscope-native-embedding-invocation`
- 不宣称精确网络发送硬上限
- 无法验证的 HTTP 4xx 会记为失败，不再先记为成功
- OFFLINE_TEST 禁止这种不可注入路径

当前已安装版本实际使用 v2 精确传输，不走该不可观测回退。

## 报告原文

原始测试：

`request-budget-r1-pytest.log` / `request-budget-r1-pytest.xml`
