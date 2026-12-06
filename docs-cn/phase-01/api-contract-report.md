# Phase 01 API 契约报告

## 数据来源

契约直接来自当前运行中的 `http://127.0.0.1:8001/openapi.json`，并由以下脚本生成：

```powershell
.\.venv\Scripts\python.exe .\scripts\cn-regression\export_api_contract.py
```

机器可读结果：

`docs-cn/phase-01/api-contract-summary.json`

生成的前端类型：

- `web/contracts/generated/api.ts`
- `web/contracts/generated/turn-protocol.ts`

`npm run contracts:check` 通过。

## HTTP 契约

| 项目 | 实际值 |
| --- | --- |
| OpenAPI 标题 | `DeepTutor API` |
| 版本 | `1.0.0` |
| Path 数量 | 621 |
| Operation 数量 | 747 |

分类计数：认证 31、文件 16、知识库 86、学习 106、任务/日历 22、能力/工具 5、会话 20、设置/模型 125、其他 336。

已登记的主要移动端接入资源：

- 认证：`/api/auth/status`、登录、设备登录、会话交接、设备管理。
- 会话：`GET /api/sessions`、`GET /api/sessions/{session_id}`。
- 文件与上传：知识库上传路由和附件文件路由。
- 知识库：创建、详情、上传、索引状态与查询。
- 模型设置：Provider、Language model、Task model、Embedding model。
- 工作空间：工作空间及文件路由。
- 任务：Task Board 和日历接口。

## WebSocket 契约

| 项目 | 实际值 |
| --- | --- |
| 统一端点 | `/ws` |
| 协议版本 | `2.0` |
| 客户端命令 | 11 种 |
| 流事件 | 15 种 |
| 认证 | 启用认证时使用同源 Session Cookie；当前本地开发默认关闭 |
| 恢复 | `seq` 游标、`subscribe_turn`、`subscribe_session` |
| 取消 | `cancel_turn` 必须带 `turn_id` 与 `command_id` |

命令：

`StartTurnCommand`、`SubscribeTurnCommand`、`SubscribeSessionCommand`、`ResumeTurnCommand`、`UnsubscribeCommand`、`CancelTurnCommand`、`RegenerateCommand`、`SubmitUserReplyCommand`、`UserInputCommand`、`CheckActiveTurnCommand`、`PingCommand`。

事件：

`stage_start`、`stage_end`、`thinking`、`observation`、`content`、`tool_call`、`tool_result`、`progress`、`sources`、`result`、`error`、`session`、`session_meta`、`wait_for_input`、`done`。

## Android 接入边界

- 不把 Provider 密钥嵌入客户端。
- 使用 `/api/sessions` 加载历史，使用 `/ws` 执行 Agent 回合。
- 上传使用原版 multipart 知识库上传代理。
- WebSocket 事件不能只依赖 OpenAPI，应复用 `turn-protocol.ts`。
- 重连使用 `seq` 游标恢复，命令 ID 必须稳定且不可复用。
- Phase 01 未安装 Android Studio，也未编写 Android 客户端。

API_CONTRACT_STATUS = PASS
