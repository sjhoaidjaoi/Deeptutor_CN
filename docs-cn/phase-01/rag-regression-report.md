# Phase 01 知识库与 RAG 回归报告

## Web 上传闭环

使用原版 Web 页面真实选择并上传：

`docs-cn/phase-01/test-fixtures/web-upload-facts.md`

创建知识库：`phase01-web-upload`

| 项目 | 实际值 |
| --- | --- |
| Provider | LlamaIndex |
| Embedding | DashScope `text-embedding-v3` |
| 维度 | 1024 |
| 文档数 | 1 |
| 索引版本 | `version-1` |
| 索引签名 | `2aab35570ded68f2` |
| 状态 | `ready` |
| `rag_initialized` | true |
| `needs_reindex` | false |

证据：

- `docs-cn/phase-01/web-upload-evidence.json`
- `docs-cn/phase-01/screenshots/web-upload-knowledge-base.png`

该闭环不是 CLI 上传测试；文件选择、上传、解析、索引和状态显示均通过原版 Web 页面完成。

## 检索与回答

测试事实包含唯一代号 `WINDWARD-KOALA-482`、主节点端口 `7429`、中文术语“并行调度回声”和徽章 `ECHO-CREDIT-7`。

真实会话：

`unified_1796562135510_edb2acb4`

终态：`completed`。

回答包含全部三个要求事实，并明确引用知识库文档和段落。检索来源相似度记录为 `0.7035`。独立检索耗时 6,397.2 ms，top score `0.5556`。

客户端观测：

- TTFT：13,569.7 ms。
- 总耗时：16,028.8 ms。
- Token：12,760。
- 模型调用：2 次；其中 1 次为失败后的恢复路径，1 次完成并返回内容。

证据：

- `docs-cn/phase-01/rag-evidence.json`
- `docs-cn/phase-01/screenshots/desktop-rag-answer.png`

## 检索模式

当前为 `vector-only`。`llama-index-retrievers-bm25` 在当前 Python 3.14 依赖集合中不可用，上游按设计记录警告并降级。真实向量检索和 RAG 回答正常，本阶段未修改检索核心算法。

## 持久化

知识库保留在：

`data/knowledge_bases/phase01-web-upload`

既有 `phase00-r1-smoke` 知识库未覆盖、重索引或删除。使用项目自带停止/启动脚本完成安全重启后：

- 后端 `/health/ready` 为 ready。
- Web 首页 HTTP 200。
- `phase01-web-upload` 仍为 `ready`。
- 索引签名仍为 `2aab35570ded68f2`。
- `needs_reindex=false`，文档数仍为 1。
- Embedding 仍为 `text-embedding-v3` / 1024 维。
- RAG 会话仍为 `completed`，回答仍包含 `7429` 与 `ECHO-CREDIT-7`。

重启证据写入 `rag-evidence.json` 的 `postRestartVerification`。

RAG_REGRESSION_STATUS = PASS
