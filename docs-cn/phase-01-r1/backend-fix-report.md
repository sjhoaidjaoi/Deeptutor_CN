# 后端定向修复

## 核心修复

| 范围 | 实施与证据 |
| --- | --- |
| 旧版 SQLite 会话库 | 迁移锁覆盖旧库移动和新库初始化；共享冲突、WAL/回滚日志存在或移动失败时保留源库，不创建空目标。 |
| 只读 SQLite URI | `readonly_uri()` 独立编码路径；工作区、学习归档和长期记忆快照均使用该入口，扩展路径中的 `?`、`%` 不再被解析为 URI 控制字符。 |
| 长期记忆 | 快照连接改用编码后的只读 URI；16 项连接生命周期、探针和跨工作区聚合测试通过，其中 4 个非 Windows 专属项跳过。 |
| Reading 目录发布 | staging/backup/material 替换使用有限退避重试；EPUB 重排和两个 Web 导入测试共 3 项通过。 |
| 学习归档并发 | Windows 进程锁先锁定首字节，再在锁内初始化哨兵；3 个进程并发初始化定向测试通过。 |
| 工作区与工具输出 | 已知工作区路径统一输出为相对 POSIX 逻辑路径，文件迁移与工具执行断言保留。 |
| 子进程树清理 | `taskkill /T /F` 在受限令牌失败时，终止直接子进程并轮询确认退出；只有确认死亡才算清理成功。11 个插件、worker、renderer 用例通过。 |
| CodeBuddy Windows shim | `.cmd/.bat` 通过一次 COMSPEC shell 启动，正确引用空格和 `&`；扩展路径前缀在交给 cmd 前规范化。 |
| Invidious 私有状态 | 长哈希文件名使用 Win32 扩展路径进行 open/rename/unlink；33 个账户授权和单次回调测试通过。 |
| 界面设置并发 | `interface.json` 改为复用带 Windows replace 重试的原子 JSON 写入；12 线程并发更新测试通过。 |
| SingleFlight 取消 | 用受控等待 Future 替换 Python 3.14 下会残留 shielded Future 异常的 `asyncio.shield`；取消、退出清理和重试测试通过。 |
| EPUB MIME | 接口统一返回 `application/epub+zip`。 |
| BUG-001 | 空白正文仅在有可用附件定位字段、结构化笔记生成或再生成时通过校验。 |

## 回归

- CORE 核心：510 passed。
- 持久化、取消恢复和沙箱组合：201 passed、3 个 WinError 1314 符号链接失败、1 skipped。
- SQLite store 与工具定向：81 passed，其中 SQLite 55 项。
- 本轮新增定向组合：CLI 安装/恢复 70 passed；Invidious 33 passed；长期记忆 16 passed、4 skipped；Reading 3 passed；进程清理 11 passed；CodeBuddy 2 passed；学习并发锁 1 passed。
- FULL：15,255 passed、57 failed、244 skipped、1 deselected；无 error 和超时。FULL 后修复的学习并发锁使已知剩余失败降至 56。

## 限制

当前 AppContainer 不授予符号链接创建权限，不允许回环连接，且部分 Python/HTTP 子进程在启动阶段退出。测试没有为“通过”而关闭安全检查、放宽路径边界或删除断言。完整 node ID 和证据见 [full-failure-triage.json](full-failure-triage.json) 与 [failure-triage.json](failure-triage.json)。
