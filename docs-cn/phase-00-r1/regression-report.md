# Phase 00-R1 Web 回归报告

## 浏览器环境

- Chrome 158.0.8127.108
- Playwright 无头模式
- 视口：1440 × 1000
- 主页面语言：中文界面和真实中文回答

## 页面检查

| 页面 | HTTP | 结果 |
| --- | --- | --- |
| 首页 / Chat | 200 | PASS |
| Providers | 200 | PASS，显示 DashScope 共享连接 |
| Language models | 200 | PASS，显示 qwen-plus 默认模型 |
| Task models | 200 | PASS，显示 qwen-plus 全局任务模型 |
| Embedding models | 200 | PASS，显示 text-embedding-v3 默认模型 |
| 多轮对话 | 200 | PASS，重新加载后消息仍在 |
| Knowledge Center | 200 | PASS，显示 ready、1024d、1 个文档 |

## 主题与交互

- 浅色背景：`rgb(255, 255, 255)`
- 深色背景：`rgb(26, 25, 24)`
- 深浅色主题切换：PASS
- 原版导航与工作区：PASS
- 聊天 Markdown 表格：PASS
- 空输入发送按钮：disabled
- 前端代理通信：PASS

## 浏览器控制台

- console errors：0
- page errors：0
- HTTP 4xx/5xx：0
- 非导航性失败请求：0

连续切页时出现的 `net::ERR_ABORTED` 是旧页面请求被浏览器主动取消，不是服务端失败。

## 凭证安全

- 页面不显示完整 API Key
- 回归截图中没有密码输入框或完整密钥
- 报告与 JSON 证据中统一使用 `***`

## 截图

- `screenshots/home-light.png`
- `screenshots/home-dark.png`
- `screenshots/providers.png`
- `screenshots/language-models.png`
- `screenshots/task-models.png`
- `screenshots/embedding-models.png`
- `screenshots/chat-multiturn.png`
- `screenshots/knowledge-base.png`

结论：WEB_REGRESSION_STATUS = PASS
