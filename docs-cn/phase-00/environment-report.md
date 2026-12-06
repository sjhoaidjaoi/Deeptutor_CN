# Phase 00 环境报告

生成时间：2026-12-06（Asia/Shanghai）

## 项目路径

`C:\Users\wangiii\Desktop\DeepTutor-CN`

## 软硬件环境

| 项目 | 实测结果 |
| --- | --- |
| 操作系统 | Microsoft Windows 11 家庭版 中文版 |
| 内核版本 | 10.0.26300 |
| 系统架构 | 64 位 |
| 设备 | LENOVO 83LT |
| CPU | AMD Ryzen 9 8945HX，16 核 / 32 逻辑处理器 |
| 内存 | 15.30 GB |
| GPU | NVIDIA GeForce RTX 5070 Laptop GPU；AMD Radeon 610M |
| C 盘可用空间 | 56.43 GB（验收时） |
| PowerShell | 7.7.0 |
| Chrome | 158.0.8127.108 |

## 开发工具

| 工具 | 实测版本 / 状态 | 使用方式 |
| --- | --- | --- |
| Git | 2.56.0.windows.2 | 直接复用 |
| Python | 3.14.2 | 直接复用；符合上游 `>=3.11,<3.15` |
| Python Launcher | `C:\Windows\py.exe` | 可用 |
| 项目虚拟环境 | Python 3.14.2 | `C:\Users\wangiii\Desktop\DeepTutor-CN\.venv` |
| Node.js 22 LTS | v22.23.5 | 新增独立运行时，供本项目使用 |
| npm | 10.9.9 | 与 Node.js 22 配套 |
| 原有 Node.js | v24.22.2 | 保留，未修改或卸载 |
| winget | 1.29.380 | 可用 |
| MySQL | Client 8.0.46；MySQL80 服务 Running | 仅只读探测，本阶段不接入 |
| WSL | `wsl.exe` 存在；WSL2 未完成启用/安装 | 非本项目必要依赖 |
| Docker | 未安装 | 非本项目必要依赖 |
| FFmpeg | 未安装 | Manim/视频编码可选功能依赖 |

项目使用位于以下目录的 Node.js 22：

`C:\Users\wangiii\AppData\Local\DeepTutor\tools\node-v22.23.5-win-x64`

该运行时来自 Node.js 官方发布包，并已通过官方 `SHASUMS256.txt` 校验。

## 网络连通性

以下地址在验收时均返回 HTTP 200：

- GitHub
- GitHub API（HKUDS/DeepTutor）
- PyPI
- npm registry
- DeepTutor 官网
- Node.js 官方下载站

Codex 受限沙箱最初阻断了 DNS、回环端口和后台子进程；联网安装与本地服务验收已在用户批准的沙箱外执行环境中完成，不是项目网络配置问题。

## 数据库结论

DeepTutor 官方 `docs-for-dev/DATA_STORAGE.md` 明确说明：本地有效存储为 SQLite、JSON 和普通文件，没有受支持的 MySQL/PostgreSQL 连接配置。项目继续使用原版机制，未创建 MySQL 数据库或数据表，也未修改现有 MySQL 服务。

当前运行数据已经生成在项目根目录的 `data/` 下，包括：

- `data/user/chat_history.db`
- `data/user/.runtime/workspaces.sqlite3`
- `data/user/settings/*.json`
- `data/user/settings/*.yaml`
- `data/user/workspace/`
- `data/knowledge_bases/`（按需使用）

`data/` 已被上游 `.gitignore` 排除，不会进入 Git。
