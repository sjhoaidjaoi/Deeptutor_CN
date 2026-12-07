# Phase 01-R3 进程清理边界报告

## 问题 A：unknown 状态

原实现只把 `liveness == alive` 放入 survivors。若权限不足导致 `unknown`，清理可能直接返回成功。

修复：

- 所有 `state != dead` 的目标都进入幸存集合，包括 `unknown`。
- 根进程 `unknown` 同样进入清理。
- 终止后若状态仍不是确认的 `dead`，抛出 RuntimeError。

确定性测试：`test_unknown_liveness_never_returns_cleanup_success`，PASS。

## 问题 B：PID 复用

已绑定 Job 时，清理完全由 Job 句柄负责：

- 调用 `TerminateJobObject`。
- 轮询 `JobObjectBasicAccountingInformation.ActiveProcesses` 至 0。
- 不再对该 root PID 执行 `taskkill`。

因此即使 PID 被系统复用，也不会把同一 PID 的新进程作为旧受管进程终止。

确定性测试：

- `test_job_path_never_falls_back_to_reused_pid_kill`。
- 测试把 liveness 适配为 alive、将 PID 终止器设为失败，并令 taskkill 禁止执行；Job 路径仍成功且无关进程存活。

## 问题 C：绑定时机与失败边界

生产调用点改为：

1. 使用 `CREATE_SUSPENDED` 创建子进程。
2. 创建并设置 `KILL_ON_JOB_CLOSE` Job。
3. 将 root 及绑定前已出现的所有可见子孙加入 Job。
4. `NtResumeProcess` 恢复 root。
5. 绑定或恢复失败时终止进程并抛出明确错误。

覆盖调用点：

- 插件 NDJSON worker。
- 插件 buffered worker。
- pip/module lifecycle。
- Manim renderer。

非 Windows 平台 `bind_process_tree()` 返回 True，表示无需 Windows Job，避免影响原 POSIX 路径。

## 验证

| 范围 | 结果 |
| --- | ---: |
| R3 安全套件：15 symlink + 11 process | 26 passed |
| 进程、插件、渲染、ACP、sandbox 受影响组合 | 71 passed |
| 新增 R3 边界测试 | 4 passed |

原始日志：[logs/final-security.log](logs/final-security.log)、[logs/process-boundary-and-affected.log](logs/process-boundary-and-affected.log)。

`PROCESS_BOUNDARY_STATUS = PASS`。
