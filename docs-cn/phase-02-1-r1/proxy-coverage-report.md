# HTTP 代理与 transport 覆盖报告

## 实际版本

- HTTPX：`0.28.1`
- OpenAI Python SDK：`3.65.0`
- DashScope SDK：`2.1.5`

HTTPX 0.28.1 在每次发送前通过 `AsyncClient._transport_for_url()` 从
`_mounts` 选择代理或自定义 transport。旧实现只包装根 `_transport`，因此
显式代理、环境变量代理和 mounted transport 可以绕过预算。

R1 构造客户端后包装：

- `client._transport`
- `client._mounts` 中每个非空 transport

这是 HTTPX 0.28 私有字段适配；专项测试实际断言 0.28.x 下所有 mounts
均为 `GovernedAsyncTransport`。未来升级 HTTPX 时该测试会先失败，避免静默
失去治理。

## 验证矩阵

| 路径 | 验证方式 | 结果 |
|---|---|---|
| 直接请求 | 本地 HTTP 服务 + 生产 OpenAI provider | PASS |
| 显式代理 | `proxy=` 指向本地 HTTP 代理 | PASS |
| 环境变量代理 | `HTTP_PROXY` + `trust_env` | PASS |
| NO_PROXY | 本地目标绕过代理，代理收到 0 | PASS |
| 自定义 mount | `mounts={"all://model.test": ...}` | PASS |
| 缺失上下文 | 受治理 POST 抛 `ModelBudgetContextMissing` | PASS |
| 必要元数据 GET | 仅 `/models` 豁免 | PASS |
| SDK 重试 | OpenAI SDK 首次 429 后重试被发送前拒绝 | PASS |
| 代理连接失败 | 首次连接失败保留额度，第二次拒绝 | PASS |
| 预算耗尽 | 代理未收到第二个模型请求 | PASS |

所有代理服务均为 `127.0.0.1` 临时服务，没有连接真实外网代理。

## 缺失上下文

预算启用或运行模式为 OFFLINE_TEST/LIVE_TEST 时，非元数据模型请求没有
服务端调用上下文会明确拒绝。只有 GET/HEAD 且路径以 `/models` 结尾的
模型目录元数据请求豁免。

该例外集中定义在 `_is_exempt_metadata_request()`，没有使用“所有 GET
都放行”的宽泛规则。

## 保留能力

没有关闭 HTTPX/OpenAI 代理能力，也没有强制 `trust_env=false`。用户的
显式代理、环境代理、`NO_PROXY`、SSL 验证开关和 mounted transport 仍由
原版 HTTPX/OpenAI SDK 处理。
