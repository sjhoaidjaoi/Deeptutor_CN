# 剩余问题与负责人复核

## 产品登记项

| 项目 | 状态 | 说明 |
| --- | --- | --- |
| BUG-002 | DEFERRED | Python 3.14 下 BM25 依赖缺失保持原状态，不改检索算法。 |
| BUG-003 | DEFERRED | qwen-turbo 429，待配额或供应商状态明确。 |
| BUG-004 | DEFERRED | 真实视觉调用留待视觉业务验收。 |
| BUG-006 | CORRECTED | Provider URL 口径已追加独立更正记录。 |
| BUG-007 | HISTORICAL_LIMITATION | 历史流式事件原始证据不可恢复。 |
| BUG-008 | FIXED | 请求取消与恢复后端组合通过；浏览器级复验仍受阻断。 |
| BUG-009 | DEFERRED | 中文界面一致性移至本土化阶段。 |
| BUG-010 | HISTORICALLY_VERIFIED | 真实上传/RAG 证据保留，本轮以离线检索保护。 |

## 当前环境阻断

最后一次 FULL 的真实结果为 57 failed。学习归档并发锁的 1 项已在 FULL 后修复并定向通过，因此已知剩余 56 项：

| 类别 | 数量 | 根因 | 影响 |
| --- | ---: | --- | --- |
| Windows 符号链接权限 | 15 | AppContainer 返回 WinError 1314，未取得 `SeCreateSymbolicLinkPrivilege` | 越界读取/删除防护的原安全断言未执行；不能宣称安全全通过。 |
| 回环测试被 OS 拒绝 | 27 | 无网络 AppContainer 同时阻止 IPv4/IPv6 loopback | OAuth、MCP、Anthropic mock HTTP、video poll、launcher health 等本地假服务测试不能连接。 |
| 受限子进程启动/管道 | 10 | Python/HTTP 子进程返回 `0xC0000142`、未产生 ready 行或 EOF 未被及时传递 | 多进程恢复、隔离模块、launcher import 与 ACP 真实管线未完成动态验证。 |
| Git/MSYS 命名对象 | 3 | Git 的 `sh.exe` 创建 `NtCreateDirectoryObject` 返回 `0xC0000022` | 更新脚本的临时本地 remote 推送夹具无法运行。 |
| ACP stdout EOF | 1 | 子进程关闭 stdout 后，Windows 受限令牌下 EOF 未在超时内到达 | 真实 ACP host 关闭输出后的回收断言未执行。 |

这些失败都在调用真实 Provider 前由 OS 能力拒绝。详细 node ID 见 [full-failure-triage.json](full-failure-triage.json)。

## 建议复验环境

建议由负责人在具备以下能力的独立权限环境中复验，不修改普通用户服务：

1. 开启 Developer Mode 或使用受控签名测试进程，允许创建符号链接。
2. 允许仅回环的本地 ephemeral listener，同时保持 Internet/LAN 出站阻断和测试凭证剥离。
3. 使用独立临时 profile 的 Playwright Chrome/Edge。
4. Git Bash/MSYS 能创建本地命名对象，但无远程写权限。

在没有负责人批准的情况下，不建立失败豁免清单，也不进入 Phase 02。
