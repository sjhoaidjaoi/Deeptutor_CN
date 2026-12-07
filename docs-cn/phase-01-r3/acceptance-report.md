# Phase 01-R3 最终安全补验报告

**验收建议：BLOCKED。**

Developer Mode 已生效，全部 15 个真实符号链接安全断言通过；进程边界、独立构建和定向回归均通过。唯一未满足的是 OS 级离线条件：当前 Wi-Fi 仍连接并有默认网关。外部 TEST-NET 探测虽均未连通，但按任务要求不能仅凭超时宣称离线，因此 `OFFLINE_ISOLATION_STATUS` 与 `PHASE_01_R3_STATUS` 保持 BLOCKED。

PowerShell 5.1 失败已完成定向修复：JSON 全链路使用明确 UTF-8；网络判定不再独立信任 `Get-NetIPConfiguration`，而是按 InterfaceIndex 联合适配器、IP Interface、活动默认路由与接口状态。11 个确定性网络状态测试通过，PowerShell 5.1 与 7 的 BLOCKED 路径均正确返回退出码 3。

## 正式状态

| 状态项 | 值 | 依据 |
| --- | --- | --- |
| `SYMLINK_PREFLIGHT_STATUS` | PASS | Developer Mode 注册值为 1；普通用户真实文件、目录、长路径文件与目录符号链接均可创建、识别、读取和删除，目标保持完整。 |
| `SYMLINK_SECURITY_STATUS` | PASS | 15/15 原始 node ID 实际执行通过。 |
| `PROCESS_BOUNDARY_STATUS` | PASS | unknown 不再视为 dead；绑定 Job 后不按 PID 回退；CREATE_SUSPENDED 消除绑定竞态；绑定失败 fail closed。 |
| `BUILD_ISOLATION_STATUS` | PASS | 独立 `.next-r3-build-*` 构建成功；生产 `.next-deeptutor` 前后 SHA256、文件数和字节数完全一致。 |
| `OFFLINE_ISOLATION_STATUS` | BLOCKED | WLAN `192.168.1.163`、默认网关 `192.168.1.1` 仍启用。 |
| `ZERO_PAID_CALL_STATUS` | PASS | 无 Provider 环境变量、无 LIVE、无真实外部模型请求。 |
| `TARGETED_REGRESSION_STATUS` | PASS | 安全套件 26/26；受影响后端组合 71/71。 |
| `SECURITY_STATUS` | BLOCKED | 符号链接和进程边界已通过，但统一离线前提尚未满足。 |
| `GIT_STATUS` | PASS | R3 代码提交 `e021d8be`，脚本修复提交 `3083f108`；未 push。 |
| `PHASE_01_R3_STATUS` | BLOCKED | 只剩人工断开外部网络并在普通 PowerShell 运行一条命令。 |

## 符号链接

Developer Mode：

- `AllowDevelopmentWithoutDevLicense = 1`。
- NTFS local-to-local 符号链接评估已启用。
- 普通用户令牌，不是管理员，也不是 AppContainer。

环境预检通过项：

| 检查 | 结果 |
| --- | --- |
| 文件符号链接 | PASS |
| 目录符号链接 | PASS |
| `islink` 识别 | PASS |
| 删除链接后目标保留 | PASS |
| 481 字符长路径文件链接 | PASS |
| 482 字符长路径目录链接 | PASS |

15 个安全节点结果：

`15 passed / 0 failed / 0 skipped`，collected=15，executed=15，missing=0。

第一次真实执行结果为 13 passed / 2 failed，失败已定位为 Windows 测试夹具问题：Bwrap 测试使用了 POSIX `bin`，runner 测试使用了 POSIX `true` 命令。改为 Windows `Scripts` 与真实 Python argv 后，原安全断言全部保留并通过。

## 进程边界

- `unknown` 不再被过滤为 “无幸存者”；无法确认退出时返回明确 RuntimeError。
- 已绑定 Job 的进程树直接终止 Job 并查询 ActiveProcesses=0，不再对 PID 执行 taskkill。
- Popen/asyncio 子进程均在 `CREATE_SUSPENDED` 状态下创建；Job 绑定成功后才恢复执行。
- Job 绑定失败时调用方终止进程并抛出模块对应错误，不继续运行无归属进程。
- PID 复用适配器确认 Job 路径不会进入 PID kill；无关进程保持存活。

## 隔离与零付费

- 4 个文档保留网段 TCP 探测均未连通，但当前仍存在活动 WLAN 和默认网关，因此不把该结果当作离线证明。
- 测试子进程使用允许列表环境；Provider 环境变量名称列表为空。
- Python guard 继续拒绝非 loopback 连接和外部 DNS。
- 未启用 LIVE，未访问真实模型服务。

## 最终人工操作

用户手动断开 Wi-Fi、有线网络、移动热点及 VPN，并保持本机 loopback 可用后，仅运行：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\cn-regression\run-final-security.ps1
```

脚本会先检查真实符号链接和断网状态；不满足条件时以退出码 3 停止，绝不自动断网或修改系统安全设置。满足条件时执行全部 15 个安全节点和 11 个进程边界节点，写入结构化结果及原始 pytest 日志。

## PowerShell 5.1 定向修复

| 验证 | 结果 |
| --- | --- |
| Python JSON 写入 UTF-8 | PASS |
| PowerShell 5.1 `Get-Content -Raw -Encoding UTF8` | PASS |
| 中文网卡名称与中文异常 JSON 往返 | PASS |
| 原命令 BLOCKED 分支 | 退出码 3，无 ConvertFrom-Json 异常 |
| PowerShell 7 BLOCKED 分支 | 退出码 3 |
| 网络判定确定性测试 | 11/11 passed |

修复后的网络判定不会把“已断开 WLAN 的残留 IP/网关配置”单独视为联网；只有确认的活动适配器/连接态 IP Interface、Alive 外部默认路由，或无法确认的状态才会阻止离线验收。

## 未执行项

- 未重复 FULL 15,000 项。
- 未重复 52 张 UI 截图。
- 未调用真实 AI。
- 未进入 Phase 02。
