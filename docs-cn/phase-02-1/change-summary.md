# Phase 02.1 变更摘要

核心新增：

- `deeptutor/services/llm/request_budget.py`
- `tests/services/llm/test_request_budget.py`
- `scripts/benchmark_model_budget.py`

主要修改：

- 原版设置服务新增 `model_budget.json` 与严格配置校验；
- `openai_http_client.py` 为 OpenAI SDK 注入统一治理传输；
- LLM Provider 重试、Responses 降级、Agentic fallback 重新预留额度；
- Anthropic、Codex、DashScope 与外部 Agent 使用适配边界；
- LLM/Embedding 用量归属扩展原版 `usage.sqlite3`；
- 设置 API 新增 `/settings/model-budget` 的读取与管理员写入；
- 外部 Subagent 注册表在 `consult` 前获得预算额度。

未新增第二套 Provider/Model Catalog，未改动原版页面布局，未迁移数据库。
