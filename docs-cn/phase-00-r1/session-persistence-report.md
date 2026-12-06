# 会话持久化报告

## 重启前

多轮测试会话：

- ID：`unified_1796559278247_53b6e76e`
- 标题：`请用中文解释操作系统中进程与线程的区别，并给出简单例子。`
- 消息数：4
- 角色：user / assistant / user / assistant
- 状态：`completed`

工具测试会话：

- ID：`unified_1796559436189_830cd666`
- 消息数：2
- 持久化工具事件：`tool_call`、`tool_result`

RAG 会话：

- ID：`unified_1796559667687_81327466`
- 消息数：2
- 回答包含 `R1-ORBIT-731`

## 页面刷新

Playwright 重新加载 `/chat/unified_1796559278247_53b6e76e` 后：

- HTTP 200
- 页面正文包含前一轮“线程安全”回答
- Markdown 表格正常渲染
- 导航栏显示已持久化会话

## 安全重启

使用项目脚本：

```powershell
.\scripts\phase00\stop.ps1
.\scripts\phase00\start.ps1 -Detach
```

重启结果：

- 旧启动器优雅停止
- 新启动器状态：`ready`
- 后端 `/health/ready`：200 `{"status":"ready"}`
- 前端首页：HTTP 200

## 重启后

通过原版 Session API 再次读取：

- 多轮会话仍有 4 条消息，包含“线程安全”
- 工具会话仍有 2 个工具事件，工具名 `workspace_list`
- RAG 会话仍包含 `R1-ORBIT-731` 和知识库名称
- 模型与 Embedding 配置仍为 `qwen-plus` / `text-embedding-v3`
- 知识库仍为 ready，`needs_reindex=false`

底层存储仍为：

- `data/user/chat_history.db`
- `data/user/.runtime/workspaces.sqlite3`
- JSON/YAML 设置文件
- `data/knowledge_bases/phase00-r1-smoke/`

结论：SESSION_PERSISTENCE_STATUS = PASS
