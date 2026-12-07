# 零付费与离线隔离报告

## 结果

`ZERO_PAID_CALL_STATUS = PASS`，`TEST_ENVIRONMENT_STATUS = BLOCKED`。

本轮没有启用 LIVE，没有配置真实 Provider key，也没有访问真实模型服务。所有模型调用仅指向 `127.0.0.1` 的本地 OpenAI-compatible fixture。

| 计数 | 值 |
| --- | ---: |
| 真实 LLM 调用 | 0 |
| 真实 Embedding 调用 | 0 |
| 真实 Rerank 调用 | 0 |
| 其他真实付费模型调用 | 0 |
| 本地假模型请求 | 6 |
| 假模型认证拒绝 | 0 |

## 防护

- 独立 `DEEPTUTOR_HOME`、SQLite、知识库、设置、模型目录、端口和临时目录。
- 进程环境采用允许列表；Provider、代理、用户 Profile 注入被移除。
- Python guard 拒绝非 loopback connect/connect_ex/sendto/getaddrinfo。
- Node guard 拒绝非 loopback socket、DNS；规则修复后本地代理请求 200。
- 浏览器只放行本实例 loopback，其他 HTTP/WebSocket 请求被客户端阻断。
- 42 个残留用例只包含本地 Python/Git/HTTP fixture；没有 LIVE node。
- 浏览器实际访问的页面、脚本和 API 均来自测试实例，未出现外部请求。

## 未完成项

Windows 原生子进程没有统一的 OS 级出口防火墙。普通用户进程可运行 loopback 和 Chrome，但外部 TEST-NET 探测结果在多次尝试中不一致；因此不能宣称“所有原生子进程均由同一 OS 边界可靠阻断”。这也是环境状态保持 BLOCKED 的原因之一。

在该边界建立前，没有运行会主动访问外部模型或外部服务的高风险测试。
