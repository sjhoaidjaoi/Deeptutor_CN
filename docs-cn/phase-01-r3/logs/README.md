# Phase 01-R3 原始日志

| 文件 | 内容 |
| --- | --- |
| `symlink/residual-python.log` | 15 个原始符号链接安全节点。 |
| `final-security.log` | 15 symlink + 11 process 统一安全套件。 |
| `final-security-command.log` | 早期安全套件结构化输出；最终结果以 20:24 的 `targeted-results.json` 和 `final-security.log` 为准。 |
| `process-boundary-and-affected.log` | 71 个受影响模块定向回归。 |
| `build-isolation.log` | 独立生产构建原始输出。 |
| `network-preflight-regression.log` | 11 个确定性网络状态与中文编码测试。 |
| `powershell51-blocked-regression.log` | PowerShell 5.1 修复后的 BLOCKED 原始输出。 |
| `powershell7-blocked-regression.log` | PowerShell 7 修复后的 BLOCKED 原始输出。 |
| `powershell51-failure-observation.txt` | 修复前失败现象与退出位置。 |
| `powershell51-failure-preflight.json` | 修复前失败预检的保留内容。 |

所有测试使用合成目录和本地进程。日志不包含真实 Provider key、用户数据库或私有知识库内容。
