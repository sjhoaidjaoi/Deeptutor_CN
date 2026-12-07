# Phase 01-R1 验收报告

**验收建议为 BLOCKED，提交项目负责人复核。**

本阶段已完成零付费隔离、原 90 项失败对照、核心 Windows 修复、前端四项修复及完整回归。完整 Python 套件仍有 57 个失败；其中 1 个学习归档并发锁竞态已在 FULL 后定位并定向修复。其余 56 个失败均可由当前无网络 AppContainer 的符号链接、回环监听、MSYS 命名对象或受限子进程能力直接解释。浏览器仍无法在该容器内启动，因此 UI 和符号链接安全路径不能宣称最终通过。

## 最终结果

| 模式 | 退出码 | 实测 |
| --- | ---: | --- |
| QUICK | 0 | 5/5 步骤通过。 |
| CORE | 1 | `tests/core` 510 通过；持久化恢复 201 通过、3 个 WinError 1314 失败、1 跳过；RAG 17 通过、1 跳过；Node、Vitest、ESLint、架构、i18n 通过；浏览器启动失败。 |
| FULL | 1 | 15,555 collected，15,554 executed，`15,255 passed / 57 failed / 244 skipped / 1 deselected`，31 subtests passed，无 setup/teardown error，无超时。生产构建通过。 |

FULL 后学习归档并发锁的 1 项竞态已改为“先加 Windows 字节锁、再初始化哨兵字节”，扩展路径定向测试通过。因此当前已知剩余失败为 56 项，但未再重复整个 15,555 项套件；验收数字仍保留最后一次 FULL 的真实 57 failed。

## 历史失败

原 89 failed 和 1 error 共 90 项均完成逐项源码对照和宿主证据记录：

| 最终状态 | 数量 |
| --- | ---: |
| FIXED_VERIFIED_OFFLINE | 34 |
| PASSES_UNDER_EXTENDED_TEST_PATH | 27 |
| HISTORICAL_FAILURE_NOT_REPRODUCED | 8 |
| NEW_TEST_PATH_COMPATIBILITY_FIX_VERIFIED | 1 |
| UNRESOLVED，均为可解释的环境阻断 | 20 |

确认由 Phase 01 引入的原失败为 0。分类 A/B/C/D/E/F/G 仍按非互斥属性保留：A 0、B 4、C 82、D 29、E 21、F 6、G 14。逐项证据见 [failure-triage.json](failure-triage.json)。

## FULL 后新增定位

完整回归额外暴露并已修复的 Windows 问题：

| 范围 | 修复 |
| --- | --- |
| 长期记忆快照 | 只读 SQLite URI 独立编码扩展路径，13 个记忆测试通过。 |
| Reading | 目录发布替换增加有限重试，3 个阅读导入/重排测试通过。 |
| 学习归档 | 并发初始化在字节锁内写哨兵，避免空文件竞态。 |
| 子进程清理 | `taskkill` 在受限令牌下失败时，终止直接子进程并核验退出；11 个进程树/插件流用例通过。 |
| CodeBuddy | Windows `.cmd` shim 经单一 COMSPEC shell 启动，并去除不兼容的扩展路径前缀。 |
| Invidious | 私有待确认文件使用 Win32 扩展路径，33 个账户授权测试通过。 |

## 正式状态

| 状态项 | 值 | 依据 |
| --- | --- | --- |
| `OFFLINE_ISOLATION_STATUS` | PASS | 所有回归进程处于无 Internet/LAN capability 的 AppContainer；Python、Node、curl 对 IPv4/IPv6 临时监听均被 OS 拒绝，监听端连接数为 0。 |
| `MODEL_BUDGET_GUARD_STATUS` | PASS | 6 个本地 transport 用例覆盖默认关闭、零额度、并发、重试、后台、无会话归属和分项计数。 |
| `FAILURE_TRIAGE_STATUS` | PASS | 原 90/90 均有 node ID、证据、基线结果和最终状态；剩余项有明确环境根因。 |
| `BACKEND_CORE_STATUS` | BLOCKED | 核心测试通过；CORE 组合仍有 3 个符号链接权限失败。 |
| `BACKEND_FULL_STATUS` | BLOCKED | `15,255 passed / 57 failed / 244 skipped`；57 项均来自受限环境，学习锁 1 项已在 FULL 后修复。 |
| `WINDOWS_COMPATIBILITY_STATUS` | BLOCKED | 长路径、目录替换、批处理 shim 和进程树问题已修复；符号链接、MSYS、回环与部分子进程启动仍受容器限制。 |
| `SQLITE_MIGRATION_STATUS` | PASS | 55 个合成 SQLite store 用例和只读 URI/迁移故障测试通过。 |
| `FRONTEND_NODE_STATUS` | PASS | 1,438 passed / 0 failed。 |
| `FRONTEND_VITEST_STATUS` | PASS | 287 files、1,796 tests 全部通过。 |
| `FRONTEND_LINT_STATUS` | PASS | 0 errors / 59 warnings，警告数与历史一致。 |
| `EMPTY_MESSAGE_REGRESSION_STATUS` | PASS | 27 项 TurnRequest、WebSocket、再生成与合法附件组合通过。 |
| `AGENT_OFFLINE_STATUS` | PASS | 确定性 workspace_list、SDK 流式与离线 Agent 用例通过。 |
| `RAG_OFFLINE_STATUS` | PASS | CORE 17 passed / 1 个原有真实模型选项跳过。 |
| `UI_REGRESSION_STATUS` | BLOCKED | Chrome/Edge 均在 AppContainer 导航前退出；无新截图。 |
| `API_CONTRACT_STATUS` | PASS | 契约、规范路由、OpenAPI 与 WebSocket 协议检查通过。 |
| `SECURITY_STATUS` | BLOCKED | 敏感信息扫描将在最终提交后复验；符号链接安全用例因权限未执行。 |
| `GIT_STATUS` | PASS | Phase 01-R1 代码提交为 `dff6375f`，未 push，历史 Tag/Commit 不改写。 |
| `PHASE_01_R1_STATUS` | BLOCKED | 等待负责人复核环境阻断和延期范围。 |

## 零付费与服务

本阶段没有启用 LIVE，也没有访问真实 Provider 或用户后端。新增调用计数为：

- `LLM_CALLS = 0`
- `EMBEDDING_CALLS = 0`
- `EXTERNAL_RERANK_CALLS = 0`
- `OTHER_PAID_MODEL_CALLS = 0`

证明来自无网络令牌、凭证与代理环境裁剪、IPv4/IPv6 假服务零连接、Python 启动期 socket 防护、子进程继承同一令牌，以及本阶段未调用历史 LIVE 脚本。用量账本不是唯一证据。

原用户后端和 Web 服务未被本轮停止、重启或发请求。最终监听状态只做只读进程/端口检查。Phase 02 未进入，需项目负责人正式验收后另行授权。
