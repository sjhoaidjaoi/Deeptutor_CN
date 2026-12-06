# Phase 00-R1 验收报告

## 最终状态

| 状态项 | 结果 |
| --- | --- |
| PROVIDER_STATUS | PASS |
| LANGUAGE_MODEL_STATUS | PASS |
| TASK_MODEL_STATUS | PASS |
| EMBEDDING_STATUS | PASS |
| REAL_CHAT_STATUS | PASS |
| STREAMING_STATUS | PASS |
| MULTI_TURN_STATUS | PASS |
| AGENT_TOOL_STATUS | PASS |
| KNOWLEDGE_BASE_STATUS | PASS |
| SESSION_PERSISTENCE_STATUS | PASS |
| ERROR_HANDLING_STATUS | PASS |
| WEB_REGRESSION_STATUS | PASS |
| GIT_STATUS | PASS |
| PHASE_00_R1_STATUS | PASS |

## 核心结论

1. 已复用用户现有 DashScope Provider，没有重复创建服务商，也没有替换业务空间 Base URL。
2. `qwen-plus` 为默认语言模型，真实连接测试、中文对话、流式输出、Markdown 渲染和多轮上下文均通过。
3. 任务模型引用同一 `qwen-plus`，原版短任务测试返回真实标题文本。
4. `text-embedding-v3` 通过 DashScope 原生文本 Embedding 端点生成真实 1024 维向量。
5. 独立知识库完成了文档上传、解析、向量索引、检索、Agent RAG 回答及来源说明。
6. Agent 真实调用 `workspace_list`，工具执行结果被模型使用，事件在重启后仍可读取。
7. 安全重启前后多轮会话、工具事件、RAG 回答、模型配置和知识库索引均保留。
8. Web 原版页面、模型配置页、任务模型页、Embedding 页、聊天和知识库均通过无头浏览器回归。
9. 未发现浏览器 console error、页面异常、HTTP 4xx/5xx 或非导航性失败请求。

## 错误处理与已知限制

- 非法 JSON 返回 `invalid_json`。
- 缺少必填字段返回 `invalid_command`。
- 任务可以取消，返回 cancelled 终态。
- 前端在聊天输入为空时禁用 Send。
- 直接调用 WebSocket 时，空字符串内容可创建一个等待输入会话；本次已安全取消。该行为未破坏数据，当前原版 UI 由 Send 禁用保护。
- `qwen-turbo` 真实请求返回 HTTP 429，已移除，不伪装为可用。
- `qwen3-vl-plus` 属于后续视觉增强项，本阶段没有性能或成本理由额外添加并做图像调用。
- Python 3.14 下 BM25 retriever 不在上游依赖集合中，hybrid 检索记录警告并降级为 vector-only。

## 数据安全

- 未接入或迁移 MySQL。
- 未读取其他项目密钥或 Codex 认证。
- 未将 API Key 输出到终端、报告、JSON 或截图。
- 未开发 Phase 01 业务功能。

Phase 00-R1 已满足基础模型、Agent、Embedding、知识库、多轮会话和原版 Web 的真实调用验收。
