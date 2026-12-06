# Phase 01 UI 截图回归报告

## 执行

```powershell
cd C:\Users\wangiii\Desktop\DeepTutor-CN\web
& "C:\Users\wangiii\AppData\Local\DeepTutor\tools\node-v22.23.5-win-x64\node.exe" .\scripts\phase01-ui-baseline.mjs
```

最终 CORE 和 FULL 回归中的 UI 步骤返回退出码 `0`。机器可读结果：

`docs-cn/phase-01/ui-baseline.json`

截图目录：

`docs-cn/phase-01/screenshots/`

## 覆盖范围

| 项目 | 结果 |
| --- | --- |
| 浏览器 | Google Chrome `158.0.8127.108` |
| 桌面视口 | `1440x900` |
| 移动 Web 视口 | `390x844` |
| 页面 | 13 个 |
| 页面/视口检查 | 26 个 |
| HTTP 状态 | 26/26 为 `200` |
| 异常空白页面 | 0 |
| 横向溢出 | 0 |
| 阻塞 console error | 0 |
| page error | 0 |
| HTTP 4xx/5xx | 0 |
| 未知失败请求 | 0 |

页面包括首页/Chat、历史会话、工作空间、Providers、Language models、Task models、Embedding models、知识库、Learning、Co-writer/笔记、Calendar、Task Board，以及深浅色首页。

## 交互与视觉检查

- 浅色背景：`rgb(255, 255, 255)`。
- 深色背景：`rgb(26, 25, 24)`。
- 新建知识库弹窗可打开、可用 Escape 关闭。
- 页面主要按钮具有可见尺寸；禁用按钮保留原版预期状态。
- 截图包括 26 张页面/视口基线、2 张深浅色专项、1 张 Web 上传知识库和 1 张真实 RAG 回答。

## ERR_ABORTED 分类

最终仅有 2 条 `net::ERR_ABORTED`：

- `/api/calendar/stream`
- `/api/task-board/events`

二者均为 EventSource，发生在知识库弹窗检查后的页面卸载阶段，属于流连接关闭，不是用户主动取消或未知网络故障。分类结果记录在 `unexpectedFailedRequests: []` 与 `failedRequests`。

## 重复请求说明

`repeatedRequests` 统计跨 26 个独立页面和主题检查的累计 URL 次数，例如静态资源出现 28 次并不代表单页循环 28 次。脚本按独立页面统计累计次数，没有观察到单页异常重试循环。

移动 Web 截图只验证响应式布局，不代表 Android 原生客户端已开发或验收。

UI_BASELINE_STATUS = PASS
