# Phase 01-R3 最终安全补验报告

**验收建议：PASS，等待项目负责人最终确认。**

2026-12-07 20:24:33，用户手动禁用 WLAN 后使用 Windows PowerShell 5.1 执行最终安全脚本。环境预检确认无活动外部接口、无默认路由、IPv4/IPv6 loopback 正常，所有外部保留地址不可达；随后真实执行 26 个安全测试，全部通过。

PowerShell 5.1 失败已完成定向修复：JSON 全链路使用明确 UTF-8；网络判定不再独立信任 `Get-NetIPConfiguration`，而是按 InterfaceIndex 联合适配器、IP Interface、活动默认路由与接口状态。11 个确定性网络状态测试通过，PowerShell 5.1 与 7 的 BLOCKED 路径均正确返回退出码 3。

## 正式状态

| 状态项 | 值 | 依据 |
| --- | --- | --- |
| `SYMLINK_PREFLIGHT_STATUS` | PASS | Developer Mode 注册值为 1；普通用户真实文件、目录、长路径文件与目录符号链接均可创建、识别、读取和删除，目标保持完整。 |
| `SYMLINK_SECURITY_STATUS` | PASS | 15/15 原始 node ID 实际执行通过。 |
| `PROCESS_BOUNDARY_STATUS` | PASS | unknown 不再视为 dead；绑定 Job 后不按 PID 回退；CREATE_SUSPENDED 消除绑定竞态；绑定失败 fail closed。 |
| `BUILD_ISOLATION_STATUS` | PASS | 独立 `.next-r3-build-*` 构建成功；生产 `.next-deeptutor` 前后 SHA256、文件数和字节数完全一致。 |
| `OFFLINE_ISOLATION_STATUS` | PASS | WLAN 为 Disabled；无不活动外网接口或默认路由；loopback 通过，外部探测全部不可达。 |
| `ZERO_PAID_CALL_STATUS` | PASS | 无 Provider 环境变量、无 LIVE、无真实外部模型请求。 |
| `TARGETED_REGRESSION_STATUS` | PASS | 安全套件 26/26；受影响后端组合 71/71。 |
| `SECURITY_STATUS` | PASS | 离线和凭证边界成立；15 个符号链接 + 11 个进程边界测试全部通过。 |
| `GIT_STATUS` | PASS | R3 代码提交 `e021d8be`，脚本修复提交 `3083f108`；未 push。 |
| `PHASE_01_R3_STATUS` | PASS | 最终断网执行退出码 0，26/26 passed，missing=0。 |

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

- 最终执行时 WLAN 状态为 Disabled，以太网和蓝牙网络均 Disconnected。
- 无活动外部接口、无 IPv4/IPv6 默认路由，`network_state_confirmed=true`、`offline_ready=true`。
- 4 个文档保留网段 TCP 探测均不可达，`provider_contacted=false`。
- 测试子进程使用允许列表环境；Provider 环境变量名称列表为空。
- Python guard 继续拒绝非 loopback 连接和外部 DNS。
- 未启用 LIVE，未访问真实模型服务。

## 最终断网执行

用户于 20:24:33 手动禁用 WLAN 后运行：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\cn-regression\run-final-security.ps1
```

结果：

| 项目 | 结果 |
| --- | --- |
| 环境预检 | PASS |
| 符号链接预检 | PASS |
| 离线预检 | PASS |
| IPv4/IPv6 loopback | PASS/PASS |
| 外部活动接口 | 无 |
| Provider 环境变量名称 | 无 |
| requested | 26 |
| passed | 26 |
| failed/skipped/missing | 0/0/0 |
| 脚本退出码 / PowerShell LASTEXITCODE | 0 / 0 |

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
