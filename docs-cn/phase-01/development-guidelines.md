# Phase 01 二次开发扩展规范

## 总原则

- 复用原版组件、服务、路由和 Agent Runtime。
- 先定位现有入口，再增加薄层实现。
- 不引入第二套 Agent 框架、数据库或存储抽象。
- 不改变原版页面布局、导航层级和主题变量。
- 业务功能必须产生可复现证据，不以“页面能打开”代替业务闭环。

成果来源按以下标签记录：`UPSTREAM`、`THIRD_PARTY`、`MODIFIED`、`ORIGINAL`。

## 页面与入口

- Next.js 页面位于 `web/app/`，按现有 `(workspace)`、`(utility)`、`(settings)` 路由组扩展。
- 可复用功能组件优先放在 `web/features/`，通用组件放在 `web/components/`。
- 新入口必须沿用现有侧边栏分类、权限、工作空间查询参数和移动响应式行为。
- 新增页面后必须加入 Playwright 导航、console/page error、HTTP 错误、溢出和关键交互检查。

## Tools

- 工具协议见 `deeptutor/core/tool_protocol.py`。
- 注册表见 `deeptutor/runtime/registry/tool_registry.py`。
- 内置包装和组合规则见 `deeptutor/tools/builtin/` 与 `deeptutor/agents/_shared/tool_composition.py`。
- 新工具应声明严格参数、最小权限、稳定错误信息，并使用隔离工作空间完成离线测试。
- 能复用 `workspace_list` 等只读工具时，不新增等价工具。

## Capabilities 与 Agent 模式

- 能力协议见 `deeptutor/core/capability_protocol.py`。
- 现有实现以 `deeptutor/agents/*/capability.py` 和 `deeptutor/capabilities/` 为准。
- 注册与发现使用 `deeptutor/runtime/registry/capability_registry.py`。
- 优先复用共享 chat loop；只有阶段确实不同且需要独立编排时才新增 capability。
- 新增能力必须定义 manifest、输入上下文、流事件、终态和回退行为。

## Skills 与 MCP

- Skills 使用 `deeptutor/skills/`、`/api/skills` 和现有空间页面。
- MCP 配置使用 `deeptutor/api/routers/mcp_settings.py`、`space_mcp.py` 和 `web/app/(utility)/space/mcp`。
- 外部 MCP 或 Skill 仓库必须经用户授权，记录服务地址、权限范围和失败回退；不得借此绕过本地权限。

## 数据与存储

- 统一路径由 `deeptutor/services/path_service.py` 管理。
- 会话继续使用 SQLite；运行设置继续使用 `data/user/settings/*.json`。
- 知识库继续使用原版 `data/knowledge_bases/<name>/version-N`。
- 生成文件继续使用工作空间文件系统。
- 新增业务数据时先复用现有服务；不得为单个页面另建平行数据库。
- 只有真实需求分析和性能测试证明现方案不足时，才提交数据库替换提案。

## 多语言

- 前端文案位于 `web/locales/<locale>/app.json` 与 `common.json`。
- 后端能力提示按现有 `capabilities/prompts/{en,zh}` 结构扩展。
- 提交前运行 `npm run i18n:check`，避免硬编码可见文案。
- 中文界面与 Agent 输出语言统一问题登记为 BUG-009，应在本土化阶段解决。

## 测试与记录

每个功能修改至少记录：

| 字段 | 要求 |
| --- | --- |
| 需求 | 对应阶段和用户价值 |
| 原版能力 | 复用的真实源码/接口 |
| 原版不足 | 可复现缺口 |
| 修改内容 | 最小变更说明 |
| 涉及文件 | 明确来源分类 |
| 测试结果 | 命令、退出码、数量 |
| 影响范围 | UI、API、Agent、存储 |
| 回退方式 | 可安全撤销的路径 |

默认执行：

```powershell
.\scripts\cn-regression\run.ps1 -Mode QUICK
.\scripts\cn-regression\run.ps1 -Mode CORE
```

正式阶段验收再执行 `FULL`。真实模型只能通过显式 `LIVE` 运行。
