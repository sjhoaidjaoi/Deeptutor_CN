# DeepTutor Phase 00 启动指南

## 推荐启动方式

在项目根目录双击：

`start-deeptutor.cmd`

该入口会使用项目 `.venv` 和独立 Node.js 22，在前台启动原版启动器，并打开浏览器。

也可以用 PowerShell：

```powershell
cd C:\Users\wangiii\Desktop\DeepTutor-CN
.\scripts\phase00\start.ps1 -OpenBrowser
```

前台启动时，在终端按 `Ctrl+C` 会由上游启动器安全关闭本次启动的后端和前端。

## 后台启动与停止

```powershell
cd C:\Users\wangiii\Desktop\DeepTutor-CN
.\scripts\phase00\start.ps1 -Detach
```

停止：

```powershell
cd C:\Users\wangiii\Desktop\DeepTutor-CN
.\scripts\phase00\stop.ps1
```

停止脚本只调用当前 runtime home 的 `deeptutor stop`，不按端口或进程名误杀其他项目。

## 访问地址

- Web：`http://localhost:3782`
- Backend：`http://127.0.0.1:8001`
- 后端就绪接口：`http://127.0.0.1:8001/health/ready`
- OpenAPI：`http://127.0.0.1:8001/openapi.json`
- 运行日志：`data\user\runtime\launcher.log`

## Runtime Home 与数据

本项目的 `DEEPTUTOR_HOME` 为：

`C:\Users\wangiii\Desktop\DeepTutor-CN`

原版数据位于该目录下的 `data\`。如需备份，先停止服务，再完整复制整个 `data\` 目录和配置的外部 Content Workspace。

本项目未使用 MySQL。不要设置 `DATABASE_URL` 试图重定向 DeepTutor 存储，因为上游不支持该方式。

## 模型配置

当前未配置模型 API Key，因此 Web 和设置页面可用，但真实模型对话尚未验收。

启用真实模型时：

1. 打开 `http://localhost:3782/settings/connections`。
2. 在 **Providers** 中新增模型服务并输入用户授权的凭据。
3. 打开 `http://localhost:3782/settings/llm`。
4. 添加并测试语言模型，选择为默认模型。
5. 执行一次真实聊天测试。

凭据应通过原版设置界面或用户明确指定的安全本地配置输入，不应写入脚本、报告或 Git。

## 浏览器验收脚本

```powershell
cd C:\Users\wangiii\Desktop\DeepTutor-CN\web
& "C:\Users\wangiii\AppData\Local\DeepTutor\tools\node-v22.23.5-win-x64\node.exe" .\scripts\phase00-check.mjs
```

脚本使用本机 Chrome 无头模式访问当前运行实例，不需要登录，检查首页、设置、语言模型、学习与知识库页面，并写入：

- `docs-cn\phase-00\browser-evidence.json`
- `docs-cn\phase-00\screenshots\*.png`

## 常见问题

- 提示 Node.js 版本错误：确认独立 Node.js 22 目录存在，使用 `start.ps1` 而不是直接调用系统 Node.js 24。
- 提示端口占用：启动器会选择可用端口，以实际输出地址为准，不要停止其他项目进程。
- 页面可打开但不能聊天：需要配置真实语言模型 API Key。
- 知识库索引不可用：需要配置 embedding 模型；高级解析器可按需安装。
