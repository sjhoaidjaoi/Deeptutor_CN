# SQLite 迁移专项

`SQLiteSessionStore._migrate_legacy_db` 的原契约是在默认账户库缺失时，将 `data/chat_history.db` 移到 `data/user/chat_history.db`。历史夹具使用 `with sqlite3.connect(...)` 后连接仍保持句柄，造成 Windows 文件移动失败；夹具已显式关闭连接。

迁移实现仅在目标不存在、源存在且无活跃 WAL/回滚日志时执行。目标锁覆盖移动与初始化，失败时向调用方暴露异常且不创建空目标，保留原文件用于重试。没有增加强制删除或覆盖路径。

| 验证项 | 结果 |
| --- | --- |
| 正常迁移及全部关键字段 | PASS |
| 重复启动幂等 | PASS |
| 注入移动/替换失败后保留源库 | PASS |
| WAL 已提交内容可见、关闭后重试成功 | PASS |
| 重启后读取正常 | PASS |
| 扩展 Windows 路径和 URI 特殊字符 | PASS |
| 工作区与学习归档只读 SQLite | PASS |

SQLite store 定向共 55 passed。FULL 期间长期记忆又暴露出手写 `file:{path}?mode=ro` 的同类路径问题，现已统一改用编码入口，16 个记忆测试通过、4 个平台项跳过。

本阶段没有打开或修改真实用户账户数据库。若历史机器已同时存在旧库和空目标，仍应保留两侧并由负责人决定数据来源；本实现不会自动合并或删除。
