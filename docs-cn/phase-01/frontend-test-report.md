# Phase 01 前端测试报告

## 实际命令与结果

工作目录：`C:\Users\wangiii\Desktop\DeepTutor-CN\web`

| 检查 | 命令 | 退出码 | 结果 |
| --- | --- | --- | --- |
| 生成契约 | `npm run contracts:check` | 0 | PASS |
| 架构边界 | `npm run architecture:check` | 0 | 1137 modules / 3744 dependencies，0 violation |
| TypeScript | `npm run typecheck` | 0 | PASS |
| Node 测试 | `npm run test:node` | 1 | 1437/1438 passed |
| Vitest | `npm run test:unit` | 1 | 1795/1796 passed |
| ESLint | `npm run lint` | 1 | 2 errors / 59 warnings |
| i18n | `npm run i18n:check` | 0 | en/zh 4745/4745，使用键 100% |
| 生产构建 | `npm run build` | 0 | 46 个静态页面 |
| 聚合快检 | `npm run check:fast` | 1 | 在 Node 测试失败处停止 |

机器可读结果：`docs-cn/phase-01/frontend-test-results.json`。

## 未通过项

### Node：`a11yDark`

失败测试：

`Notebook uses the Prism palette for every saved theme`

断言要求每个已保存代码主题都有 Notebook CSS 映射；`a11yDark` 缺失。该问题位于原版前端资产/测试路径，Phase 01 未修改相关 UI。

### Vitest：Sidebar lazy history

失败文件：

`web/tests/sidebar-lazy-history.spec.tsx`

测试等待历史行 `Retained session`，当前夹具路径没有渲染该行。此前使用 `menuitem Settings` 的失败是另一个选择器问题；最终本次运行只观察到当前 1 项失败。

### ESLint

`react-hooks/set-state-in-effect`：

- `web/components/chat/home/ModelSelector.tsx:404`
- `web/components/sidebar/ModelGoPromoCard.tsx:30`

另有 59 条 warning，主要为已有 i18n literal、`<img>` 和依赖项提示。没有为消除警告而修改原版 UI。

## 结论

类型、契约、架构、i18n 和生产构建通过；测试与 Lint 仍有真实失败。因此：

FRONTEND_TEST_STATUS = FAIL

这些失败没有被删除、跳过或改写为通过，已登记在 `issue-register.md`，需要项目负责人决定是否在 Phase 01 内授权修复原版前端资产。
