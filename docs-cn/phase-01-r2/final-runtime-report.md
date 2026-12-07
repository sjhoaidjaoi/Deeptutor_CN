# 最终版本实际运行验证

## 版本与启动方式

- 源码：当前 `develop-cn`，R2 代码提交 `d842cd24`。
- Python：`.venv` / Python 3.14.2。
- Node：固定 Node 22.23.5。
- 前端：独立 `.next-r2-r2-runtime-5a6ocufi` 生产构建。
- 后端/前端/假模型：随机 loopback 端口（本轮后端 `58323`、前端 `49339`、假模型 `49340`）。
- 数据：独立 `DEEPTUTOR_HOME` 和 SQLite。

## 结果

| 验证项 | 结果 |
| --- | --- |
| 后端真实启动 | PASS |
| `/health/ready` | 200 |
| OpenAPI | 200，621 路径 |
| 生产 Web 前端真实启动 | PASS |
| 前后端代理通信 | PASS |
| WebSocket 正常会话 | PASS |
| 本地假模型 | 6 次 fixture 请求 |
| 历史会话读取 | PASS |
| 模型切换 | PASS |
| 知识库页面 | PASS |
| 笔记页面 | PASS |
| 日历和任务面板 | PASS |
| 原版工作空间 | PASS |
| 前后端停止 | PASS |
| 前后端重启 | PASS |
| SQLite 持久化 | PASS，241,664 bytes，消息 2 |

停止和重启均只操作本测试实例 PID。未停止、重启或请求当前 8001 生产服务。

结构化结果：[final-runtime-report.json](final-runtime-report.json)。原始前端/后端测试运行日志见 [logs/runtime-frontend.log](logs/runtime-frontend.log) 和 [logs/runtime-backend.log](logs/runtime-backend.log)。

## 构建事故与恢复

一次早期启动器构建尝试写入了生产正在使用的共享 `.next-deeptutor`，导致该目录临时缺少 `BUILD_ID/static`。发现后立即从 Phase 01 已验收的 `web/dist/r1-full-4ykb481h` 完整目录原位恢复，未重启生产服务、未修改其数据。后续测试全部改用独立 `.next-r2-*` 目录。
