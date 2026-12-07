# Windows 子进程清理安全补验

## 复现的真实缺陷

原实现有三个可复现问题：

1. `taskkill /PID <pid> /T /F` 返回 0 时没有验证子孙进程是否真实退出。
2. 父进程先退出、`taskkill` 返回 128 时直接认定树已消失，但保活的子孙进程仍存在。
3. `taskkill` 非零或超时时只终止直接子进程，不能保证整棵树退出。

另外，超大 PID 可触发 `OverflowError`。

## 最小修复

- 新增 Windows Job Object 绑定，设置 `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE`。
- 插件 worker、模块 pip 子进程、Manim renderer 在启动后立即绑定。
- 清理时优先终止 Job，再执行 `taskkill /T /F`。
- 使用 Toolhelp 快照保留杀前、杀后子孙 PID，并逐级从叶到根清理幸存进程。
- 每次清理等待并验证目标进程和已知子孙为 `dead`，不以工具退出码作为成功依据。
- 正常退出后调用 `release_process_tree` 释放已死亡进程的 Job 句柄。
- 只处理目标 root PID 及其已记录子孙，不扫描或清理无关用户进程。

## 验证

新增 7 个真实合成进程树测试：

| 场景 | 结果 |
| --- | --- |
| taskkill 成功 | PASS |
| taskkill 失败回退 | PASS |
| taskkill 超时回退 | PASS |
| 父进程先退出、子孙仍存活 | PASS |
| 重复清理 | PASS |
| 无效/死亡 PID 不影响无关进程 | PASS |
| 已完成 Job 句柄释放且不终止其他进程 | PASS |

受影响后端组合最终为 **65 passed**，包含原渲染取消、插件 worker、恢复边界和 ACP。

## 边界

Job 绑定失败时仍保留 PID 快照与 taskkill 回退；但父进程已退出且未提前绑定的历史调用无法仅凭 PID 重建子孙归属。当前三个会调用 `kill_process_tree` 的产品路径均已绑定，因此不存在该已知漏口。`PROCESS_CLEANUP_STATUS = PASS`。
