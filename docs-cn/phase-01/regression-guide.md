# Phase 01 一键回归指南

## 入口

```powershell
cd C:\Users\wangiii\Desktop\DeepTutor-CN

# 日常快速检查
.\scripts\cn-regression\run.ps1 -Mode QUICK

# 阶段常规验收
.\scripts\cn-regression\run.ps1 -Mode CORE -StepTimeoutSeconds 900

# 正式完整回归
.\scripts\cn-regression\run.ps1 -Mode FULL -StepTimeoutSeconds 1800

# 显式真实模型回归
$env:DEEPTUTOR_RUN_LIVE = "1"
.\scripts\cn-regression\run.ps1 -Mode LIVE -StepTimeoutSeconds 240

# 提交前敏感信息扫描
.\scripts\cn-regression\security_scan.ps1
.\scripts\cn-regression\security_scan.ps1 -Staged
```

双击/CMD 的 CORE 入口：

`C:\Users\wangiii\Desktop\DeepTutor-CN\run-core-regression.cmd`

## 模式范围

| 模式 | 范围 | 真实模型 |
| --- | --- | --- |
| `QUICK` | 依赖一致性、空消息测试、规范路由、契约生成检查、TypeScript | 禁止 |
| `CORE` | QUICK + `tests/core` + 离线 Agent + 前端快检 + Web 上传/索引 + UI 截图 | 禁止 |
| `FULL` | QUICK + 15546 项收集/完整离线可用测试 + 前端快检 + 生产构建 + UI | 禁止 |
| `LIVE` | 最小 `workspace_list` 真实模型调用 | 必须显式开关 |

## 离线安全边界

CORE/FULL 的 Python 步骤加载：

`scripts/cn-regression/pytest_offline_guard.py`

该插件拒绝非回环 socket 连接，并使用无真实权限的占位 Provider 环境变量。真实配置由项目原版 `data/user/settings` 管理；LIVE 模式恢复原进程环境后再运行。

## 退出码与结果

- 全部步骤成功：退出码 `0`。
- 任一步骤失败：退出码 `1`。
- 超时步骤：记录 `exit_code=124`、`timed_out=true`，整体退出码 `1`。
- 结构化结果：`docs-cn/phase-01/test-runs/<mode>.json`。
- 控制台尾部日志：`.pytest_tmp/cn-regression/*.stdout.log`。

结果中的 pytest 字段包括 `pytest_collected`、`pytest_passed`、`pytest_failed`、`pytest_skipped`、`pytest_xfailed`、`pytest_xpassed`、`pytest_errors`。Node 与 Vitest 计数单独记录。

## 数据保护

- 测试使用 `DEEPTUTOR_HOME=.pytest_tmp/cn-regression/python-home`。
- pytest 使用独立 `--basetemp`。
- 不清理现有用户数据库、知识库或工作空间。
- Web 上传脚本失败时也不会删除既有 `phase01-web-upload` 知识库。
- 不根据端口或进程名结束其他项目。
- 安全扫描只输出可疑文件路径，不打印命中内容。

## 最终验证结果

最终状态下：

- QUICK：退出码 `0`，5/5 步骤通过。
- CORE：退出码 `1`，10 步中 2 步失败；失败为 Python 平台断言和前端既有测试，详见 `backend-test-report.md` 与 `frontend-test-report.md`。
- FULL：实际结果以 `docs-cn/phase-01/test-runs/full.json` 为准；任何失败或超时都必须保持非零退出码。
