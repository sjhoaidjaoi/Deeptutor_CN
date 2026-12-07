# Phase 01-R3 改动范围

R3 代码提交：`e021d8be`。

R3 验收脚本修复提交：`3083f108`。

## 生产代码

| 文件 | 改动 |
| --- | --- |
| `deeptutor/runtime/process.py` | unknown 状态 fail closed；Job 计数验证；绑定后不再按 PID taskkill；CREATE_SUSPENDED 与恢复；绑定前子孙纳入 Job；非 Windows no-op binding。 |
| `deeptutor/plugins/runtime.py` | 两类 worker 使用 suspended spawn、Job 绑定失败即清理并报错。 |
| `deeptutor/modules/lifecycle.py` | pip 进程使用同一安全绑定边界。 |
| `deeptutor/agents/math_animator/renderer.py` | Manim 进程使用同一安全绑定边界。 |

## 测试与工具

| 文件 | 改动 |
| --- | --- |
| `tests/runtime/test_process_boundary_r3.py` | unknown、PID 复用、绑定失败和 suspended flag 确定性测试。 |
| `tests/services/sandbox/test_sandbox.py` | Windows `Scripts` 与真实 Python argv 适配；保留全部安全断言。 |
| `scripts/cn-regression/r3_preflight.py` | 注册表、真实/长路径链接、loopback、适配器和多目标外部探测。 |
| `scripts/cn-regression/r3_preflight.py` | PowerShell 5.1 UTF-8；按 InterfaceIndex 联合 Adapter/IP Interface/Alive Route/IP Config 判定活动外网路径。 |
| `scripts/cn-regression/r3_security_suite.py` | 15 symlink + 11 process 节点统一执行。 |
| `scripts/cn-regression/r3_build_isolation.py` | 独立构建及生产目录前后哈希。 |
| `scripts/cn-regression/run-final-security.ps1` | 普通 PowerShell 一键离线验收入口。 |
| `scripts/cn-regression/run-final-security.ps1` | 明确 UTF-8 文件读取；JSON 解析失败也安全返回 3。 |
| `tests/scripts/test_r3_network_preflight.py` | 11 个网络状态判定向量及中文编码回归。 |

本轮未修改前端业务代码、数据库、Agent Runtime 结构或用户模型配置。
