# Phase 00 验收报告

## 状态汇总

| 状态项 | 结果 | 说明 |
| --- | --- | --- |
| ENVIRONMENT_STATUS | PASS | Git、Python、Node.js 22、npm、完整运行与开发依赖均已验证 |
| SOURCE_BASELINE_STATUS | PASS | 官方 `v1.7.5`，完整 SHA 已固定，研发分支正确 |
| BACKEND_STATUS | PASS | 后端真实启动，健康与 OpenAPI 接口返回 200 |
| WEB_STATUS | PASS | 原版 Web 生产构建、页面、导航、主题和代理通信通过 |
| MODEL_STATUS | BLOCKED | 未提供用户授权的有效模型 API Key |
| MYSQL_STATUS | NOT_APPLICABLE | 补充要求取消 MySQL 接入；原版 SQLite/JSON/文件存储已保留 |
| GIT_STATUS | PASS | 位于 `develop-cn`，上游关联保留；阶段文件本地提交 |
| ACCEPTANCE_STATUS | PASS | 基础工程 Phase 00 完成；完整 AI 调用验收仍待模型配置 |

## 已通过

1. Windows 环境、硬件、工具、网络与端口完成真实检测。
2. 官方 DeepTutor 仓库已克隆到当前项目根目录。
3. 最新正式版本 `v1.7.5` 与完整 Commit `a3bbcc70b34bd19d603df1c702cc40c5936105a7` 已固定。
4. 已从该提交创建 `develop-cn` 分支，未修改上游业务源码。
5. Python 3.14.2 虚拟环境创建成功，完整依赖、开发依赖和 editable 安装成功。
6. `pip check` 无冲突。
7. 官方 Node.js 22.23.5 LTS 已隔离安装，Web 依赖通过 `npm ci --legacy-peer-deps` 安装。
8. TypeScript 类型检查、Next.js 生产构建和启动器专用构建均通过。
9. 后端 `http://127.0.0.1:8001` 启动并就绪。
10. Web `http://localhost:3782` 启动并可访问。
11. 首页、设置、语言模型配置、学习、知识库页面通过真实无头浏览器检查。
12. 浅色/深色主题通过截图和计算样式验证。
13. 前端 `/api/settings/ui` 经代理到后端返回 200。
14. SQLite/JSON/本地文件原版存储机制已实际生成，未接入 MySQL。
15. Windows 便捷启动和安全停止脚本已验证，后台启动后端口可达，停止后端口释放。
16. 真实截图、浏览器证据、环境与安装记录已经落盘。

## 未通过或未验证

1. 未配置模型 API Key，因此真实模型请求、流式输出、模型错误处理和 AI 会话保存为 BLOCKED。
2. 高级 Docling、LiteParse、MarkItDown 和 Manim/FFmpeg 可选能力未安装。
3. `deeptutor doctor --format json`、`doctor runtime --format json` 在本次 Windows/沙箱环境未在合理时间内返回，已停止；真实 HTTP 健康检查与页面运行正常，因此不阻塞基础工程结论。
4. 完整 Python 测试套件未执行；仅完成了路由与 SQLite 默认路径的定向测试，部分跨进程测试在受限执行环境未返回。

## 终止边界

本阶段只完成环境、上游基线、运行和验收记录，没有进入 Phase 01，也没有开发新的中国大学生业务功能。
