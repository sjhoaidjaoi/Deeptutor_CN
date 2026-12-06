# Phase 00 安装报告

## 实际安装流程

### 1. Python 虚拟环境

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip setuptools wheel
.\.venv\Scripts\python.exe -m pip install --timeout 120 --retries 5 -r requirements\full.txt
.\.venv\Scripts\python.exe -m pip install --no-deps -e .
.\.venv\Scripts\python.exe scripts\install_extras.py dev
```

结果：

- 虚拟环境解释器：Python 3.14.2
- 完整运行依赖：安装成功
- 可编辑源码安装：`deeptutor 1.7.5`
- Editable location：`C:\Users\wangiii\Desktop\DeepTutor-CN`
- Python 包数量：安装完整运行依赖后为 197；追加官方 `dev` 依赖组后为 212
- `python -m pip check`：`No broken requirements found.`

关键依赖实测版本：

- FastAPI 0.165.2
- Uvicorn 0.55.0
- aiosqlite 0.22.1
- llama-index 0.14.26
- faiss-cpu 1.16.1
- PyMuPDF 2.2

### 2. Node.js 22 LTS

依据上游 README 和 `docs-for-dev/DEVELOPMENT.md`，项目 Web 使用 Node.js 22 LTS。

```text
Node.js v22.23.5
npm 10.9.9
SHA-256: 4a191082e9706866830379d577d2cc8a50c776fcd9436a8d061b063ed0d9a0e3
```

安装目录：

`C:\Users\wangiii\AppData\Local\DeepTutor\tools\node-v22.23.5-win-x64`

未替换原有 Node.js 24。

### 3. Web 前端依赖

```powershell
cd web
npm ci --legacy-peer-deps
```

结果：

- 新增 993 个包
- 实际解析依赖数：765 个目录
- 未修改 `package-lock.json`
- 未升级 Next.js、React 或业务依赖
- npm 只报告上游依赖树中的弃用警告，没有安装失败

关键版本：

- Next.js 16.4.5
- React 19.2.3
- React DOM 19.2.3
- TypeScript 5.9.3

### 4. 前端验证

在 Node.js 22 下执行：

```powershell
npm run typecheck
npm run build
```

结果：

- TypeScript 检查通过
- Next.js 生产构建通过
- 46 个静态页面生成成功
- 启动器专用 `.next-deeptutor` 生产构建通过

## 可选组件状态

以下组件没有安装，不影响原版 Web 启动和基础知识库页面：

- Docling 解析器
- LiteParse 解析器
- MarkItDown 解析器
- Manim / LaTeX / FFmpeg

基座 `parsing`、`knowledge`、PyMuPDF 与 LlamaIndex 已安装并可用。后续需要高级解析或数学动画时，可按上游模块方式补充。

## 安装过程中解决的问题

1. GitHub 初始大数据包传输卡顿：改用保留完整提交历史的 `blob:none` partial clone。
2. 系统 Node.js 为 24，而官方源码流程要求 Node.js 22 LTS：新增隔离的官方 Node.js 22，未改动系统 PATH。
3. Codex 沙箱无法让分离服务在后续工具调用中保持监听：本地启动与回环 HTTP 验收改在用户批准的应用执行环境中完成。
4. 首次启动器构建未完成独立 `.next-deeptutor` 输出：使用 DeepTutor 自带生产构建函数重新构建并写入官方构建标记；随后启动器正常复用。
