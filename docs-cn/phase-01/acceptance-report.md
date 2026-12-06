# Phase 01 验收报告

## 结论

Phase 01 的工程资产、回归入口、UI 基线、Agent/RAG 证据和 BUG-001 定向修复已经完成，但正式验收不能判定为 PASS。

阻断原因：

- 完整 Python 套件为 `15235 passed / 89 failed / 222 skipped / 1 error`。
- 前端 Node 测试为 `1437/1438`，Vitest 为 `1795/1796`，Lint 有 2 个 error。
- Phase 01 实际记录 36 次 LLM 调用、66,434 tokens，超过 12 次规划上限。

这些失败没有通过删除测试、降低标准或伪造结果来消除。完整失败清单见 `full-python-failures.json`，问题状态见 `issue-register.md`。

## 14 项验收状态

| 状态项 | 结果 | 依据 |
| --- | --- | --- |
| SOURCE_BASELINE_STATUS | PASS | 上游、分支、Commit、Tag 和 Phase 00/00-R1 边界已核对 |
| FEATURE_MATRIX_STATUS | PASS | 29 项功能，路径存在性已验证；14 VERIFIED、15 PARTIALLY_VERIFIED |
| UI_BASELINE_STATUS | PASS | 13 页面 × 2 视口，26/26 HTTP 200，0 溢出、0 page error |
| BACKEND_TEST_STATUS | FAIL | 完整套件 89 failed + 1 error |
| FRONTEND_TEST_STATUS | FAIL | Node 1 failed、Vitest 1 failed、Lint 2 errors |
| AGENT_REGRESSION_STATUS | PASS | 离线工具 1 passed；显式 LIVE 真实工具调用成功 |
| RAG_REGRESSION_STATUS | PASS | Web 上传、索引、真实回答、来源和重启持久化通过 |
| EMPTY_MESSAGE_FIX_STATUS | PASS | 11 unit + 4 WS passed；真实 WS 拒绝并保持连接 |
| API_CONTRACT_STATUS | PASS | OpenAPI 621 paths / 747 operations；WS 2.0 契约已登记 |
| PERFORMANCE_BASELINE_STATUS | PASS | 初步基线已生成；成本预算突破已在同一证据中披露 |
| REGRESSION_RUNNER_STATUS | PASS | QUICK 5/5；CORE/FULL 失败均返回非零并写结构化结果 |
| SECURITY_STATUS | PASS | 最终工作树和暂存区敏感信息扫描通过，私有数据被忽略 |
| GIT_STATUS | PASS | Phase 01 独立本地提交完成，未 push |
| PHASE_01_STATUS | BLOCKED | 待项目负责人复核完整测试失败、前端问题和调用预算 |

## 必达项核对

- 原版 UI、Agent Runtime、SQLite/JSON/文件存储和模型配置保留。
- 未引入 MySQL，未创建 MySQL 数据库或表。
- 唯一原版业务源码修改是 `deeptutor/core/turn_request.py`。
- 原版合法附件、结构化笔记和再生成输入保留。
- Web 上传不是 CLI 替代品，截图来自实际页面。
- LIVE 与 OFFLINE 证据分开，未把测试适配器称为真实模型。
- 现有真实模型和知识库配置未被替换。
- 一键回归实际执行，退出码与结果一致。
- 数据重启后仍可读取。

## 负责人复核入口

1. `full-python-failures.json`：全部 89 failed + 1 error 条目。
2. `frontend-test-report.md`：前端真实失败。
3. `issue-register.md`：BUG-002 至 BUG-016。
4. `performance-evidence.json`：调用账本和预算突破。
5. `regression-guide.md`：复核复现命令。

在负责人明确复核并接受上述问题前，不进入 Phase 02。
