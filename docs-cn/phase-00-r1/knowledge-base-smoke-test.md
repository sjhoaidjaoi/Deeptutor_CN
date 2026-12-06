# 知识库与 RAG 验收

## 测试知识库

| 项目 | 值 |
| --- | --- |
| 名称 | `phase00-r1-smoke` |
| Provider | LlamaIndex |
| 文档数 | 1 |
| Embedding | DashScope `text-embedding-v3` |
| Dimension | 1024 |
| 状态 | `ready` |
| 索引版本 | `version-1` |
| 索引签名 | `2aab35570ded68f2` |
| Ready 状态 | true |
| Needs reindex | false |

测试资料：

`test-fixtures/deeptutor_r1_facts.md`

资料包含模型无法仅靠通用知识推断的自定义事实：

- 项目代号“青禾星图”
- 内部验收口令 `R1-ORBIT-731`
- 虚构读书会的时间与教室
- 蓝色封面书籍的图书馆规则
- 极光实验启用条件与 `LIGHTWIND-204`

## 文档上传、解析与向量索引

原版 CLI 使用 LlamaIndex 创建知识库并完成文档复制、解析、变换和真实 Embedding：

```text
deeptutor kb create phase00-r1-smoke --doc ...deeptutor_r1_facts.md
Knowledge base created successfully.
```

生成的真实索引文件包括：

- `default__vector_store.json`
- `docstore.json`
- `index_store.json`
- `meta.json`
- `.embedding-checkpoint.json`

## 真实检索

查询：

> 青禾星图的内部验收口令是什么

实际返回：

- Provider：`llamaindex`
- 文档：`deeptutor_r1_facts.md`
- Chunk ID：`68cedfdf-3e11-488f-996e-8de4c8f719a7`
- 相似度：`0.584`
- 内容包含：`R1-ORBIT-731`

当前 Python 3.14 未安装 BM25 retriever，混合模式按上游设计记录警告并降级到 vector-only；真实向量检索成功。

## Agent RAG 回答

会话 ID：`unified_1796559667687_81327466`

问题：

> 根据已附加的知识库，青禾星图的内部验收口令是什么？只根据资料回答，并给出出处。

实际回答：

> 根据附加的知识库 **phase00-r1-smoke** 中的 **虚构测试项目** 部分明确记载：
>
> 本项目代号为“青禾星图”，内部验收口令是 `R1-ORBIT-731`。
>
> 出处：`phase00-r1-smoke` 知识库文档中的标题为“虚构测试项目”的段落。

浏览器知识库详情：

`screenshots/knowledge-base.png`

重启后复核：

- 会话状态仍为 `completed`
- 回答仍包含 `R1-ORBIT-731`
- 回答仍包含知识库名称和段落出处
- 知识库仍为 `ready`，索引签名与重启前一致

结论：KNOWLEDGE_BASE_STATUS = PASS
