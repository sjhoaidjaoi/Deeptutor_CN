# Phase 01-R2 剩余问题

## 必须由负责人处理

| 项目 | 状态 | 说明 |
| --- | --- | --- |
| Windows 符号链接能力 | BLOCKED | Developer Mode 关闭；普通用户仍得到 `WinError 1314`。15 个真实安全用例在 fixture 创建阶段失败。 |
| 统一测试网络边界 | BLOCKED | 当前没有现成 VM/容器可同时允许 loopback、浏览器和原生子进程并可靠阻断全部外网；外部探测结果不稳定。 |

最小处理建议：

1. 在受控 Windows 环境开启 Developer Mode，保持普通用户权限运行 [symlink-only 复验](symlink-results.json) 对应清单。
2. 或在已有无外网 Windows VM 内提供 loopback、Git/MSYS、符号链接和浏览器能力。
3. 不授予全盘/无约束网络权限，不关闭 Defender，不使用真实 Provider key。

## 已处理

| 项目 | 状态 |
| --- | --- |
| taskkill 成功但子孙存活 | FIXED |
| 父进程先退出、子孙仍存活 | FIXED（启动时绑定 Job） |
| taskkill 失败/超时回退 | FIXED |
| 超大 PID `OverflowError` | FIXED |
| ACP uv venv launcher 假 EOF | TEST_FIXTURE_CORRECTED |
| offline 字体缓存被构建清理后不可用 | BUILD_TOOLING_FIXED |
| FULL 统计口径差异 | AUDITED_AND_TOOLING_UPDATED |
| ModelGo 遮挡 ModelSelector | UI_TEST_ORDER_CORRECTED |
| Node guard 默认 localhost 误判 | TEST_TOOLING_FIXED |

## 不延期的项目

没有未知原因的核心后端、会话恢复、SQLite 或新引入 UI 回归。唯一未执行的安全范围是符号链接组，按任务要求不得延期为 PASS。
