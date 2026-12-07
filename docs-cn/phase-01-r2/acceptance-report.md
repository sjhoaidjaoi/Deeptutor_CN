# Phase 01-R2 最终验收报告

**验收建议：BLOCKED。** 可执行的残留后端、最终运行和 UI 回归均已通过；15 个真实符号链接安全断言仍因 Windows 账户没有符号链接创建能力而未执行，且现有能力无法形成“单进程边界同时允许回环并可靠阻断全部外网”的统一环境。按任务要求，不能把该缺口归为已解决。

## 正式状态

| 状态项 | 值 | 依据 |
| --- | --- | --- |
| `TEST_ENVIRONMENT_STATUS` | BLOCKED | 普通用户可回环、运行 Python/Node/Git/Chrome，但 `WinError 1314` 仍阻止创建符号链接；外部 TEST-NET 探测结果在多次尝试间不稳定。 |
| `ZERO_PAID_CALL_STATUS` | PASS | 仅使用 `fixture-r2-model` 和 `127.0.0.1` 假模型；6 次模型请求全部命中本地 fixture，真实付费 Provider 调用为 0。 |
| `RESIDUAL_BACKEND_STATUS` | PASS | 剩余 57 项中，不依赖符号链接权限的 42 项全部通过。 |
| `SYMLINK_SECURITY_STATUS` | BLOCKED | 15/15 在创建真实符号链接时失败，原始安全断言未执行；未跳过、替换或弱化测试。 |
| `PROCESS_CLEANUP_STATUS` | PASS | 真实父子孙树、taskkill 成功/失败/超时、父进程先退出、重复清理和无关进程保护通过；最终受影响后端回归 65 passed。 |
| `SESSION_RECOVERY_STATUS` | PASS | 多进程恢复、独占活动任务、知识库/SQLite 持久化及停止重启验证通过。 |
| `SQLITE_REGRESSION_STATUS` | PASS | 历史 55 个 SQLite 用例保持通过；本轮独立运行库在重启后恢复 2 条消息。 |
| `FRONTEND_REGRESSION_STATUS` | PASS | 4 个关键组件文件、10 个 UI 定向测试通过；生产前端真实构建并运行。 |
| `FINAL_RUNTIME_STATUS` | PASS | 独立后端健康检查、OpenAPI 621 路径、生产前端、本地假模型会话、停止重启和持久化通过。 |
| `UI_REGRESSION_STATUS` | PASS | 13 页面 × 2 视口 × 2 主题共 52 张截图；无 HTTP/控制台/页面/请求失败，无横向溢出；关键交互全部通过。 |
| `TEST_STATISTICS_STATUS` | PASS | 15,555 collected、15,554 唯一执行 node、15,255 passed、57 failed、242 node-level skipped、2 collection skips、1 deselected、0 errors 已完全对齐。 |
| `GIT_STATUS` | PASS | R2 代码提交 `d842cd24`；历史提交和 Tag 保留；未 push。 |
| `PHASE_01_R2_STATUS` | BLOCKED | 剩余阻断是可复现的系统安全能力缺口，需负责人处理。 |

## R2.2 环境结论

历史无网络 AppContainer 会同时阻断 IPv4/IPv6 loopback，无法覆盖 OAuth、MCP、Launcher 和浏览器测试。普通用户进程可完成回环、子进程和 Chrome，但仍不能创建符号链接；本机没有可用 Docker/WSL，Windows Sandbox/Hyper-V 状态无法在非管理员权限下确定。

本轮采用经过脱敏和最小化的双路径验证：

1. 普通用户独立进程验证真实回环、Git/MSYS、子进程和浏览器。
2. Python、Node、浏览器分别拒绝非 loopback 目标；环境仅配置本地 fixture 凭证。

这不是完整的单一 OS 级隔离环境，因此 `TEST_ENVIRONMENT_STATUS` 保持 BLOCKED。详细结果见 [environment-preflight.json](environment-preflight.json) 和 [offline-isolation-report.md](offline-isolation-report.md)。

## 实际执行

| 范围 | 结果 |
| --- | ---: |
| R2 非符号链接残留 | 42/42 passed |
| 符号链接安全组 | 15/15 在 fixture 创建阶段 `WinError 1314` |
| 进程清理最终受影响后端回归 | 65 passed |
| 新增真实进程树场景 | 7 passed |
| ACP EOF + 插件 + 渲染定向 | 59 passed |
| 关键前端 Vitest | 4 files / 10 tests passed |
| UI 页面组合 | 52/52 captured and passed |
| UI 关键交互 | ModelSelector、Sidebar、代码主题、ModelGo 全部通过 |

## 最终运行

- 后端：`/health/ready = 200`。
- OpenAPI：`200`，621 个路径。
- 前端：真实生产 standalone 页面 `200`。
- 会话：WebSocket 真实 turn，事件包含 `session → stage_start → content → result → done`。
- 假模型：6 次本地请求，fixture 凭证全部正确，拒绝数为 0。
- 停止/重启：前后端均退出；重启后独立 SQLite 中的会话仍存在，消息数 2。

## 统计口径

历史 FULL 的唯一执行 node 结果为 `15,255 passed / 57 failed / 242 skipped = 15,554`。另有 2 个模块级 `importorskip` 产生 collection skip，但没有 node ID；pytest 汇总因此显示 244 skipped。加上 1 个显式 deselected LIVE 用例，15,555 collected 与 15,554 executed 完全一致。详细审计见 [test-statistics-audit.json](test-statistics-audit.json)。

## 交付边界

没有进入 Phase 02。没有执行真实外部模型调用、LIVE 测试、真实 Provider 连通验证或 Git push。生产 SQLite、知识库、模型配置和用户凭证未被测试使用或修改。共享生产前端构建目录曾在一次失败的构建尝试中短暂丢失文件，已立即用 Phase 01 的已验收完整构建原位恢复；生产服务未重启，本轮后续构建均使用独立 `.next-r2-*` 目录。
