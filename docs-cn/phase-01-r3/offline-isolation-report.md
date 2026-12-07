# Phase 01-R3 离线与零付费隔离

## 当前结果

`OFFLINE_ISOLATION_STATUS = BLOCKED`

`ZERO_PAID_CALL_STATUS = PASS`

当前网络状态：

- WLAN 状态 Up。
- IPv4：`192.168.1.163`。
- 默认网关：`192.168.1.1`。
- 以太网和蓝牙网络未连接。

4 个文档保留网段目标均未连通，但“外部地址超时”不能替代“电脑已断网”证明，因此仍判定离线环境未满足。

## 已保留的防护

- 测试子进程采用允许列表环境，不继承真实 Provider key、代理或用户 Profile。
- `provider_environment_names_present = []`。
- Python guard 拒绝非 loopback connect、connect_ex、sendto 和外部 DNS。
- Node guard 只允许 loopback 和本地 named pipe。
- 测试只使用独立 `DEEPTUTOR_HOME`、临时目录和本地 fixture。
- 未启用 LIVE，未执行真实模型调用。

15 个符号链接测试和 11 个进程边界测试已在上述程序级防护下真实执行并通过；但不将其等同于 OS 断网验收。

## 便捷脚本验证

`run-final-security.ps1` 已在当前联网状态执行前置检查：

- 符号链接预检 PASS。
- 活动外网接口存在 -> 离线预检 BLOCKED。
- 未启动 pytest，退出码 3。
- 没有自动断开网络或修改权限。

因此脚本的前置阻断路径工作正确。

## PowerShell 5.1 修复

- Python 读取 PowerShell 5.1 子进程输出时显式使用 UTF-8。
- PowerShell 子脚本强制设置 Console/OutputEncoding 为无 BOM UTF-8。
- 包装脚本使用 `Get-Content -Raw -Encoding UTF8`。
- `ConvertFrom-Json` 失败有 catch，仍返回退出码 3，不再产生未处理解析异常。

实际在 Windows PowerShell 5.1 和 PowerShell 7 中验证了当前 BLOCKED 分支，二者均返回 3，中文网卡名称保持完整。

## 网络判定修复

旧逻辑把 `Get-NetIPConfiguration` 的残留配置直接视为活动接口。新逻辑按 InterfaceIndex 关联：

- `Get-NetAdapter` 的 Status、MediaConnectionState、AdminStatus。
- `Get-NetIPInterface` 的 ConnectionState。
- `Get-NetRoute` 中 State=Alive 的 IPv4/IPv6 默认路由。
- `Get-NetIPConfiguration` 仅用于已匹配接口的地址诊断，不单独证明联网。

无法确认的路由、媒体或 IP Interface 状态会使 `external_interfaces_absent=false`，继续 fail-closed。

## 完成离线验收的唯一操作

用户手动断开 Wi-Fi、有线网络、移动热点和 VPN，保持本机回环仍可用，然后运行：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\cn-regression\run-final-security.ps1
```

只有以下条件同时满足脚本才会继续：

- 文件、目录和长路径符号链接均成功。
- 不存在带非 link-local 地址的活动外网接口。
- IPv4、IPv6 loopback 均通过。
- 4 个外部保留网段探测均未连通。

脚本不会安装依赖、读取真实凭证、使用真实用户数据或访问模型 Provider。
