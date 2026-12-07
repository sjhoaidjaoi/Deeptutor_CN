# Phase 01-R3 剩余问题

## 唯一阻塞

**外部网络仍启用。**

当前 WLAN 连接 `192.168.1.163`，默认网关 `192.168.1.1`。虽然 4 个外部保留地址探测均未连通，但不能据此认定电脑已离线。

## 唯一必要人工操作

1. 手动关闭 Wi-Fi、有线网络、移动热点和 VPN。
2. 保持本机 loopback 可用。
3. 运行：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\cn-regression\run-final-security.ps1
```

预期结果：

- `environment-preflight.json` 中 `offline_preflight_status = PASS`。
- `targeted-results.json` 中 26/26 passed。
- 退出码 0。

## 已解决

- Developer Mode 已开启并实际生效。
- 15/15 符号链接安全节点通过。
- PowerShell 5.1 UTF-8 编码链与中文 JSON 解析通过。
- 残留 IP/网关与活动网络接口已区分；11 个网络状态向量通过。
- unknown 状态 fail closed。
- PID 复用不再触发绑定 Job 后的 PID kill。
- CREATE_SUSPENDED 消除绑定前执行竞态。
- 生产构建目录前后哈希一致。
- Windows sandbox 测试的 `bin/Scripts` 与 `true` 平台差异已修正。

没有新增核心功能回归，没有真实付费模型调用，没有进入 Phase 02。
