# 安全回归报告

## 符号链接

按历史 FULL 清单执行全部 15 个 node ID。每个用例都先尝试创建真实符号链接，结果全部为 `OSError: [WinError 1314]`，因此路径越界、符号链接目标删除和工作区迁移排除断言均未执行。

| 安全范围 | 节点数 | 结果 |
| --- | ---: | --- |
| 用户目录越界读取 | 2 | BLOCKED_AT_SYMLINK_CREATION |
| 渲染输出删除目标 | 4 | BLOCKED_AT_SYMLINK_CREATION |
| 前端/插件资源链接 | 1 | BLOCKED_AT_SYMLINK_CREATION |
| 知识库与 RAG 边界 | 4 | BLOCKED_AT_SYMLINK_CREATION |
| Sandbox 路径边界 | 2 | BLOCKED_AT_SYMLINK_CREATION |
| Skills 安装 | 1 | BLOCKED_AT_SYMLINK_CREATION |
| 工作空间导出排除 | 1 | BLOCKED_AT_SYMLINK_CREATION |

原始日志：[logs/symlink-only/residual-python.log](logs/symlink-only/residual-python.log)。结构化结果：[symlink-results.json](symlink-results.json)。

没有把普通文件或 junction 当成符号链接，也没有跳过安全断言。因此 `SYMLINK_SECURITY_STATUS = BLOCKED`。

## 子进程与路径

- 65 个受影响后端测试通过，包括 taskkill 失败回退、真实父子孙进程树、无关进程保护、插件 worker、渲染取消和 ACP EOF。
- 最终运行只使用独立目录、随机 loopback 端口和 fixture 模型。
- 浏览器拒绝非本实例 localhost 请求；本轮没有非预期外部请求。

## 凭证与数据

- 子进程环境使用允许列表，未继承 Provider key、代理变量、用户 Profile 或用户模型配置。
- 假模型只接受 `fixture-r2-model`，实际模型请求 6 次，拒绝认证 0 次。
- 未读取或修改真实用户 SQLite、知识库、笔记和模型配置。

## 结论

可执行安全范围通过；真实符号链接安全断言仍未运行，安全状态必须保持 BLOCKED。
