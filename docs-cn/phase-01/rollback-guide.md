# Phase 01 回退指南

## 可恢复基线

Phase 00 与 Phase 00-R1 的本地 Tag：

`baseline/phase-00-accepted`

指向：

`921d8be2f9984a933c9aeb67b20c0f9d2188c23d`

不要对当前工作树使用 `git reset --hard`、`git clean` 或强制推送。

## 代码回退

推荐在独立分支执行可审计回退：

```powershell
cd C:\Users\wangiii\Desktop\DeepTutor-CN
git switch -c rollback/phase-01-review baseline/phase-00-accepted
```

如需保留后续提交历史，使用 `git revert <phase-01-commit>`，不要改写公共历史。

Phase 01 的唯一原版业务源码改动是：

`deeptutor/core/turn_request.py`

只回退 BUG-001 时，可对 `_require_meaningful_new_turn_input` 做反向补丁；测试文件和回归工具可单独保留。

## 数据回退

代码回退不等于数据回退。`data/` 包含用户会话、设置和知识库：

- `data/user/chat_history.db`
- `data/user/.runtime/`
- `data/user/settings/`
- `data/knowledge_bases/`

回退前先停止 DeepTutor，并完整备份 `data/`。不要用旧备份覆盖新数据，除非项目负责人明确要求并已确认数据丢失范围。

## 服务操作

```powershell
.\scripts\phase00\stop.ps1
.\scripts\phase00\start.ps1 -Detach
```

停止脚本仅操作当前 runtime home，不按端口或进程名结束其他项目。

回退后至少运行 QUICK，并检查：

- `/health/ready` 为 `200`。
- 历史会话仍可读取。
- `phase00-r1-smoke` 与 `phase01-web-upload` 知识库仍为 `ready`。
- 默认 `qwen-plus` 和 `text-embedding-v3` 配置未变化。
