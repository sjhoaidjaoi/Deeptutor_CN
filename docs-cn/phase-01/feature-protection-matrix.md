# 原版功能保护清单

机器可读版本：`feature-protection-matrix.json`

状态表示：

- `VERIFIED`：本阶段有页面、接口或真实调用证据。
- `PARTIALLY_VERIFIED`：源码、入口和已有测试存在，但没有完成完整真实业务闭环。
- `NOT_TESTED`：尚未执行。
- `BLOCKED`：需要外部账户或服务。
- `NOT_AVAILABLE`：源码中不具备该功能。

| ID | 原版功能 | 主要入口 | 真实模型/额外 API | 当前状态 |
| --- | --- | --- | --- | --- |
| home | 首页 | `/`, `/chat` | 否 | VERIFIED |
| chat | Chat | `/chat`, `/ws` | qwen-plus | VERIFIED |
| history | 历史会话 | `/api/sessions` | SQLite | VERIFIED |
| workspace | 内容工作空间 | `/space` | 本地文件 | VERIFIED |
| providers | Providers | `/settings/connections` | 否 | VERIFIED |
| language-models | Language models | `/settings/llm` | qwen-plus | VERIFIED |
| task-models | Task models | `/settings/task-models` | qwen-plus | VERIFIED |
| embedding-models | Embedding models | `/settings/embedding` | text-embedding-v3 | VERIFIED |
| deep-solve | 深度解题 | `/chat?capability=deep_solve` | 是 | PARTIALLY_VERIFIED |
| knowledge-explanation | 知识讲解 | `/chat` | qwen-plus | VERIFIED |
| smart-practice | 智能练习 | `/learning/practice` | 否 | PARTIALLY_VERIFIED |
| question-bank | 题库 | `/space/questions` | 否 | PARTIALLY_VERIFIED |
| mastery-path | 学习路径 | `/learning/mastery` | 是 | PARTIALLY_VERIFIED |
| learning-records | 学习记录 | `/learning`, `/space/journal` | 否 | PARTIALLY_VERIFIED |
| notes | 笔记与 Co-Writer | `/co-writer` | 否 | PARTIALLY_VERIFIED |
| calendar | 日历 | `/calendar` | 否 | PARTIALLY_VERIFIED |
| task-board | Task Board | `/kanban` | 否 | PARTIALLY_VERIFIED |
| knowledge-base | 知识库 | `/knowledge-bases` | Embedding | VERIFIED |
| document-upload-reading | 文档上传与阅读 | `/knowledge-bases/{kb}` | 解析与 Embedding | VERIFIED |
| deep-research | Deep Research | `/chat?capability=deep_research` | 是 | PARTIALLY_VERIFIED |
| tools | Tools | `/settings/tools`, Agent events | 是 | VERIFIED |
| capabilities | Capabilities | `/settings/capabilities` | 视能力而定 | PARTIALLY_VERIFIED |
| skills | Skills | `/space/skills` | 否 | PARTIALLY_VERIFIED |
| mcp | MCP | `/space/mcp` | 外部 MCP | PARTIALLY_VERIFIED |
| partners | Partners | `/partners` | 外部 IM | PARTIALLY_VERIFIED |
| memory | 长期记忆 | `/memory` | 否 | PARTIALLY_VERIFIED |
| theme | 深浅色主题 | `/settings/appearance` | 否 | VERIFIED |
| markdown-latex-code-table | 富内容渲染 | Chat | 否 | PARTIALLY_VERIFIED |
| empty-message-protection | 空消息保护 | `/ws`, TurnRequest | 否 | VERIFIED |

没有源码或运行证据的功能不会标记为 `VERIFIED`。高级业务能力只登记真实入口、源码和自动化测试，不把“入口存在”误写成“业务闭环已验收”。
