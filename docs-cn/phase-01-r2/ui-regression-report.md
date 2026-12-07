# 浏览器 UI 回归报告

## 覆盖

13 个关键页面：Home、Chat、Chat History、Workspace、Providers、Language Models、Task Models、Embedding Models、Knowledge Base、Learning、Notes、Calendar、Task Board。

组合：

- 1440×900 桌面。
- 390×844 移动。
- 浅色主题。
- 深色主题。

共 52 张实际截图，全部来自独立生产前端和 `127.0.0.1` 测试实例。

## 运行结果

| 检查 | 结果 |
| --- | --- |
| 页面 HTTP 状态 | 52/52 = 200 |
| 页面正文可渲染 | 52/52 |
| 横向溢出 | 0 |
| 浏览器控制台错误 | 0 |
| Page error | 0 |
| HTTP error | 0 |
| 请求失败 | 0 |
| 非预期 WebSocket | 0 |
| ModelSelector 可见与切换 | PASS，切换到 `r2-alt-model` |
| Sidebar 历史会话 | PASS |
| Notebook 代码主题 | PASS，`dracula` 跨 reload 保持 |
| ModelGo 关闭 | PASS |
| ModelGo 关闭持久化 | PASS |
| Chat 历史中的假模型回答 | PASS |

## 截图差异

与 Phase 01 基线可一一比较的 27 张截图生成了绝对差异图，保存在 `screenshots/diff/`。

- RMS 阈值内：12。
- 需人工关注：15。
- 所有 REVIEW 项的变化比例均较低，主要来自动态会话内容、空/有数据差异、问候语和 ModelGo 卡片；没有横向溢出、遮挡关键控件或浏览器错误。

详细数值：[screenshot-comparison.json](screenshot-comparison.json)。

浏览器禁止加载非本实例回环 HTTP/WS；本轮记录到的 blocked external request 和 unexpected WebSocket 均为 0，因为页面没有尝试外部请求。

`UI_REGRESSION_STATUS = PASS`。
