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
