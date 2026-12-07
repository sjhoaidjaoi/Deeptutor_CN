# Phase 01-R3 生产构建目录保护

## 验证方法

对生产 `web/.next-deeptutor` 做完整内容哈希：

- 相对路径。
- 每个文件内容。
- 文件总数与总字节数。

随后使用独立 `DEEPTUTOR_NEXT_DIST_DIR=.next-r3-build-*` 执行完整生产构建。构建成功后再次计算生产目录哈希。

## 结果

| 项目 | 构建前 | 构建后 |
| --- | --- | --- |
| SHA256 | `59ad6f46dfe90810cb85541419728b59abc8e84bef40d281a211de889c578722` | 完全相同 |
| 文件数 | 5,983 | 5,983 |
| 字节数 | 1,699,692,472 | 1,699,692,472 |

独立构建：

- `BUILD_ID`：存在。
- `standalone/server.js`：存在。
- `static/`：存在。
- 退出码：0。
- 用时：117.401 秒。

测试只删除自己创建的 `.next-r3-build-*`，删除前验证了目标位于 `web/` 且目录名带专属前缀。

`BUILD_ISOLATION_STATUS = PASS`。

结构化结果：[build-isolation-results.json](build-isolation-results.json)。
