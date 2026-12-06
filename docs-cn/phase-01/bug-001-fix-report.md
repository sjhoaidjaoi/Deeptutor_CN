# BUG-001 空消息问题修复报告

## 根因

原版 Web 前端会禁用空输入发送按钮，但底层 WebSocket 在无正文、无附件时仍可创建等待输入的持久化任务。该任务不会产生有效回答，并可能留下活动任务状态。

## 合法空正文语义

修复前确认以下输入有真实业务含义，必须保留：

- 带附件的空正文消息。
- 结构化笔记生成：`note_generation`。
- 重新生成：`regenerate=true`，复用已持久化提示。
- 控制命令、取消、恢复和用户回复不使用“新消息正文”校验。

## 最小修复

修改文件：

`deeptutor/core/turn_request.py`

新增 `TurnRequest` 的 after-validator。一个新任务仅在满足以下任一条件时合法：

- `content.strip()` 非空。
- 存在附件。
- 存在结构化笔记生成。
- `regenerate` 为真。

否则抛出与原版 Pydantic 校验风格一致的错误：

`A new turn requires message text or an attachment.`

未修改 Agent Runtime、Web 发送按钮或原版 UI。

## 测试

新增：

`tests/core/test_turn_request_empty_input.py`

覆盖空字符串、空格、换行、制表符、缺少字段、`null`、中文、英文、附件、结构化笔记生成和再生成。结果为 `11 passed`。

修改：

`tests/api/test_unified_ws_protocol.py`

增加 4 个空白 WebSocket 参数化用例，断言：

- 返回 `protocol_error / invalid_command`。
- 不调用 `start_turn`。
- 拒绝后同连接 `ping` 仍返回 `pong`。

最终定向执行该文件的空白输入用例，结果为 `4 passed`。另通过运行中的真实 WebSocket 验证：空字符串、空格、换行/制表符均被拒绝；拒绝后连接仍可用；后续合法最简短中文请求完成并返回 `EMPTY_FIX_OK`。请求模型选择与再生成定向测试为 `61 passed`。

EMPTY_MESSAGE_FIX_STATUS = PASS
