# Phase 00 原版基线检查

## 服务与接口

| 检查 | 结果 | 证据 |
| --- | --- | --- |
| 后端进程监听 | PASS | `0.0.0.0:8001` |
| 前端进程监听 | PASS | `0.0.0.0:3782`，访问使用回环地址 |
| `GET /health/live` | PASS，HTTP 200 | `{"status":"alive"}` |
| `GET /health/ready` | PASS，HTTP 200 | `{"status":"ready"}` |
| `GET /`（后端） | PASS，HTTP 200 | Welcome API JSON |
| `GET /openapi.json` | PASS，HTTP 200 | 882,646 bytes |
| 前端首页 HTML | PASS，HTTP 200 | `<title>DeepTutor</title>` |
| 前端代理到后端 | PASS，HTTP 200 | `/api/settings/ui` |
| 启动器状态 | PASS | `status=ready` |

## 页面与交互

Playwright 使用本机 Chrome 158 无头模式执行，最终结果：

- 首页 `/`：PASS
- Settings `/settings`：PASS
- Language models `/settings#llm`：PASS
- Learning `/learning`：PASS
- Knowledge Center `/knowledge-bases`：PASS
- 原版侧边导航：PASS
- 浅色主题：PASS，背景 `rgb(255, 255, 255)`
- 深色主题：PASS，背景 `rgb(26, 25, 24)`
- 浏览器 console error：0
- 页面运行时异常：0
- HTTP 4xx/5xx：0
- 非导航性失败请求：0

连续切换页面时记录到若干 `net::ERR_ABORTED`，这是离开页面时浏览器主动取消旧页面请求，不是服务错误。证据保存在 `browser-evidence.json`。

## 数据与兼容性

- 原版 SQLite：PASS，已生成 `chat_history.db`、`workspaces.sqlite3`、阅读/掌握等 SQLite 存储。
- 原版 JSON/YAML：PASS，已生成 `data/user/settings/` 配置。
- 知识库本地目录机制：保留，未迁移。
- MySQL：NOT_APPLICABLE，本阶段不连接、不建库、不建表。
- 上游核心业务源码修改：无。

## 上游定向测试

| 测试 | 结果 |
| --- | --- |
| 规范 HTTP/WebSocket 路由表 | PASS，1 passed |
| SQLite 默认 `data/user/chat_history.db` 路径 | PASS，1 passed |
| 完整 SQLite 测试文件 | NOT_TESTED，第二个跨进程锁用例在当前受限执行环境中未返回，已停止 |
| 健康接口 pytest 用例 | NOT_TESTED，pytest 进程未返回；真实 `/health/live` 与 `/health/ready` HTTP 已验证 |

## 模型检查

- 语言模型配置页面：PASS
- Provider 机制：保留
- API Key：未提供
- 真实模型请求：BLOCKED
- 流式响应、错误处理和会话保存：NOT_TESTED

## 可选能力

以下模块显示 `ready=false`，属于本阶段允许延后的可选依赖：

- `parser-docling`
- `parser-liteparse`
- `parser-markitdown`
- `renderer-manim`（缺少 Manim、FFmpeg、LaTeX）

核心 `server`、`web`、`knowledge`、`parsing`、`reading`、`questions`、`research`、`solve`、`visualize` 等模块均显示 `ready=true`。
