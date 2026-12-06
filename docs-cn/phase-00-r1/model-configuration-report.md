# Phase 00-R1 模型配置报告

## Provider

| 项目 | 实际配置 |
| --- | --- |
| 名称 | DashScope |
| 共享连接 ID | `conn-a9c25dcf-3b03-4a29-94d2-8baca36e6519` |
| LLM Binding | `dashscope` |
| Embedding Binding | `aliyun` |
| LLM Base URL | `https://dashscope.aliyuncs.com/compatible-mode/v1` |
| API 类型 | OpenAI-compatible |
| 凭证 | 复用用户已保存凭证；报告和证据中均为 `***` |

原有 Provider 和相关业务空间 Base URL 未被替换。新增 Embedding Profile 通过 `provider_ref.connection_id` 复用同一 DashScope 连接。

## Language models

| 模型 | 用途 | 默认 | 能力 | 结果 |
| --- | --- | --- | --- | --- |
| `qwen-plus` | 主力聊天、多轮、工具调用、复杂学习任务 | 是 | tools=true、vision=false、JSON=true | PASS |
| `qwen-turbo` | 候选轻量模型 | 否 | tools=true、vision=false、JSON=true | 真实请求 HTTP 429，已移除 |
| `qwen3-vl-plus` | 候选视觉模型 | 否 | tools=true、vision=true、JSON=true | NOT_TESTED；视觉为后续增强项 |

`qwen-plus` 的 Context length 没有从 Provider 自动检测出明确值。原版测试 Runner 使用保守运行预算 65536 tokens，未将其作为已检测的官方上下文上限写入目录。Reasoning effort 保持 Default。

## Task models

当前原版共有以下任务分类：

- `session_title`
- `chat_starters`
- `chat_ask_hint`
- `mastery_goal_name`
- `mastery_ask_hint`
- `reading_ask_hint`
- `reading_vocabulary`
- `reading_translation`
- `reading_guidance`
- `reading_quiz`

配置模式为 `reference`，选择项为已验证的 DashScope `qwen-plus`：

- Profile ID：`llm-profile-c47ec98d-db94-43ac-9b98-9e9755fde4c2`
- Model ID：`llm-model-575199f7-ca53-42b0-8bd4-822eff08cd5f`
- 原版测试响应：`DeepTutor Config Health Check`

由于 `qwen-turbo` 实测被账户限流或额度限制拒绝，没有使用未经验证的更小模型；任务模型安全复用 `qwen-plus`。

## Embedding model

| 项目 | 实际值 |
| --- | --- |
| Provider | DashScope / `aliyun` |
| Model ID | `text-embedding-v3` |
| Dimensions | 1024 |
| Adapter | `dashscope_native` |
| Profile ID | `embedding-profile-dashscope` |
| Model ID（目录） | `embedding-model-text-embedding-v3` |
| 实际请求端点 | `https://dashscope.aliyuncs.com/api/v1/services/embeddings/text-embedding/text-embedding` |

实际两段文本探针返回两个 1024 维向量，维度一致。原版测试 Runner 将 API 实测维度写回模型目录。

注意：Provider 页面最初解析出的通用 Embedding 地址是 multimodal 地址，但 DeepTutor 的 DashScope 原生适配器会根据 `text-embedding-v3` 正确切换到 text-embedding 端点；真实验证请求没有发生重复 `/embeddings` 拼接。

## 配置机制

实际使用 DeepTutor 原版设置 API：

- `GET /api/settings`
- `POST /api/settings/apply/registry`
- `POST /api/settings/apply/service`
- `POST /api/settings/tests/{service}/start`
- `GET /api/settings/tests/{service}/{run_id}/events`

未直接修改配置 JSON 中的密钥，未复制或输出 API Key。

## 已知问题

- `qwen-turbo` 在当前账户返回 HTTP 429，未保留。
- `qwen3-vl-plus` 的视觉能力未做真实图像验收；该能力按需求属于后续增强项。
- 当前 Python 3.14 依赖策略未安装 BM25 retriever，因此 LlamaIndex 配置为 hybrid 时自动降级为 vector-only；真实向量检索与 RAG 回答正常。
