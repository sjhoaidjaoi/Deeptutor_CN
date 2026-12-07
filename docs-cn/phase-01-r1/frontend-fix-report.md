# 前端四项定向修复

| 问题 | 处理与验证 |
| --- | --- |
| BUG-012 Notebook 主题 | `a11yDark` 已有与 Prism 一致的背景和前景映射；测试改为规范化 CRLF 后逐主题精确验证，保留浅色和深色断言。 |
| BUG-013 Sidebar lazy history | 会话可加载；失败根因是过时 Settings 选择器。保留 Retained session、加载、选中、固定、重命名和收纳断言。 |
| BUG-014-A ModelSelector | 所有真实菜单关闭路径清理悬停状态和定时器；默认、保存选择和推理选项行为不变。 |
| BUG-014-B ModelGoPromoCard | 使用 `useSyncExternalStore` 读取持久化关闭状态，保留 SSR 初始隐藏和挂载期关闭。 |

## 最终结果

- Node：1,438 passed / 0 failed。
- Vitest：287 files、1,796 tests 全部通过。
- ESLint：0 errors、59 warnings，警告数与历史一致。
- TypeScript、contracts、architecture、i18n 和生产构建通过。
- 构建生成 46 个静态页面和独立 `server.js`。

## 浏览器限制

Playwright 守卫会在隔离上下文中放行唯一内存 fixture，并拒绝其余 HTTP/WebSocket。Chrome 和 Edge 在 Windows AppContainer 内创建浏览器进程时均缺少所需令牌，导航前退出；因此本轮没有新增 UI 截图，不能把完整 UI 验收标记为通过。
