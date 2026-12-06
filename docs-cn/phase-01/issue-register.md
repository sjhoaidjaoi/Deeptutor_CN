# Phase 01 问题登记

状态仅使用 `OPEN`、`FIXED`、`DEFERRED`、`NOT_REPRODUCED`、`NEEDS_INVESTIGATION`。

| ID | 严重度 | 状态 | 问题 | 证据与影响 | 后续处理 |
| --- | --- | --- | --- | --- | --- |
| BUG-001 | High | FIXED | 底层 WebSocket 接受无正文、无附件的新消息 | 真实 WS 复现；新增 `TurnRequest` 校验后拒绝，合法附件/笔记/再生成保留 | 见 `bug-001-fix-report.md` |
| BUG-002 | Medium | DEFERRED | Python 3.14 下 BM25 retriever 不可用，检索降级为 vector-only | 真实 RAG 正常，`llama-index-retrievers-bm25` 不在当前依赖集合 | 独立评估兼容版本；不修改检索核心 |
| BUG-003 | Medium | DEFERRED | `qwen-turbo` 真实请求返回 HTTP 429 | Phase 00-R1 已移除候选；当前 qwen-plus 正常 | 等账户配额或供应商状态明确后重测 |
| BUG-004 | Medium | DEFERRED | 视觉模型未完成真实图像验收 | `qwen3-vl-plus` 未保留为已验证配置 | 在视觉业务阶段做真实多模态验收 |
| BUG-005 | High | OPEN | 完整 Python 套件未全绿 | 15546 项已收集；实际 15235 passed、89 failed、222 skipped、1 error；逐项索引在 `full-python-failures.json` | 项目负责人逐项复核上游/Windows/工具链失败 |
| BUG-006 | Low | OPEN | Phase 00-R1 报告称保留业务空间专属 URL，但证据记录通用 DashScope URL | 实际保存的 LLM URL 为 `https://dashscope.aliyuncs.com/compatible-mode/v1`；Embedding 实际使用 text-embedding 原生端点 | 只修正文档口径；未经授权不修改当前可用配置 |
| BUG-007 | Low | DEFERRED | 历史流式内容事件曾出现 155 与 153 差异 | 原始事件已不可恢复；当前持久化仅保留 result/done | 在新会话中重新建立事件计数口径，不伪造历史 |
| BUG-008 | Low | FIXED | Phase 00-R1 出现 `ERR_ABORTED` | 最终仅 calendar/task-board EventSource 在页面卸载时关闭；未知失败为 0 | 已纳入 UI 回归分类 |
| BUG-009 | Medium | DEFERRED | 中文界面与 Agent 回答语言不完全统一 | 真实中文回答和英文 UI 标识并存 | 本土化阶段统一默认语言与文案 |
| BUG-010 | High | FIXED | Web 上传与 RAG 回答界面尚未完整验收 | Web 真实上传、索引、回答、来源和截图证据均已建立 | 继续保留回归脚本 |
| BUG-011 | Medium | OPEN | `tests/core` 有 3 个 POSIX 命令硬编码断言在 Windows 失败 | `python3`、`c++`、`/` 路径与实际 Windows `python`、`g++`、反斜杠不符 | 由负责人决定是否授权修测试，不删除失败测试 |
| BUG-012 | Medium | OPEN | Node 测试中 `a11yDark` 缺少 Notebook CSS 映射 | 1437/1438 通过，唯一失败明确指向主题资产 | 授权后补兼容主题或修正测试定义 |
| BUG-013 | Medium | OPEN | Vitest sidebar lazy history 等待不存在的 `Retained session` 行 | 1795/1796 通过 | 复核夹具和当前侧栏行为后最小修复 |
| BUG-014 | Low | OPEN | ESLint 有 2 个 `set-state-in-effect` error | `ModelSelector.tsx` 与 `ModelGoPromoCard.tsx` | 单独评审 React 19 行为，避免大范围 UI 重构 |
| BUG-015 | High | OPEN | 实际用量账本记录 36 次 LLM 调用、66,434 tokens，超过 12 次规划上限 | 31 次为空会话归属，不能把每次调用武断归因到单一路径；早期完整套件意外活动、CORE 页面检查和后台调用均已包含 | Python 离线回归已加 socket 防护和占位凭证；UI/后台任务的全局预算仍需负责人决策 |
| BUG-016 | Medium | OPEN | SQLite legacy migration 测试断言旧 DB 文件已删除，但 Windows 上仍存在 | 52 passed、1 failed；未影响当前用户数据库 | 确认迁移语义是逻辑迁移还是文件删除，再决定测试/实现修复 |

## 未掩盖项

- 没有为追求全绿而删除、改写或跳过失败测试。
- 前端失败测试位于未修改的原版组件/测试路径。
- 完整套件观测到的意外模型活动无法还原精确次数，相关成本声明已删除。
