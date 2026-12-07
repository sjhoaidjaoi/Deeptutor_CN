# BUG-006 Provider URL 更正记录

历史报告中关于「业务空间专用 URL」的表述更正为「DashScope 通用 OpenAI 兼容连接」。已有只读审计记录的 LLM 地址为 `https://dashscope.aliyuncs.com/compatible-mode/v1`，模型为 `qwen-plus`。

实际 Embedding 证据记录 DashScope 原生文本向量地址 `https://dashscope.aliyuncs.com/api/v1/services/embeddings/text-embedding/text-embedding`，`text-embedding-v3`，维度 1024。供应商目录记录的多模态模型入口与此实际请求路径不同。

更正仅基于已归档审计。此处没有重新请求服务端点，也没有对工作连接提交变更。[原 Provider URL 审计](../phase-01/provider-url-audit.json)
