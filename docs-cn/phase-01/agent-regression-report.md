# Phase 01 Agent 回归报告

## 离线模式

测试文件：

`tests/phase01/test_agent_offline.py`

执行：

```powershell
.\.venv\Scripts\python.exe -m pytest -p pytest_offline_guard tests/phase01/test_agent_offline.py -q
```

结果：`1 passed`，退出码 `0`。

该测试使用隔离临时工作空间，真实执行原版只读工具 `workspace_list`，验证：

- 工具可被创建和调用。
- 工具访问的是隔离本地文件系统。
- 返回内容包含确定性测试文件。
- 未调用外部模型或网络。

现有原版测试还覆盖 Agent 回合创建、参数校验、流事件、工具调用/结果、取消、失败和会话持久化。Phase 01 没有重构 Agent Runtime。

## LIVE 模式

显式真实调用证据：

`docs-cn/phase-01/live-agent-evidence.json`

会话：`unified_1796562393625_b0279315`

终态：`done`

模型：`qwen-plus`

观察结果：

- 产生真实 `tool_call`：`workspace_list`。
- 产生真实 `tool_result`，返回工作空间中的 `outputs`。
- 最终回答使用了工具结果，没有凭记忆生成目录内容。
- 客户端 TTFT：14,596.1 ms。
- 客户端总耗时：16,294.5 ms。
- 2 次模型调用，15,828 tokens。

这是 Phase 01 唯一显式 LIVE Agent 测试，后续未重复执行，以避免额外费用。

## 模式边界

- OFFLINE 证明协议、本地工具执行和事件状态，不证明真实模型。
- LIVE 证明当前 DashScope `qwen-plus` 能产生工具调用并使用结果。
- 未对搜索、写入、图像、视频等高成本工具执行 LIVE 回归。

AGENT_REGRESSION_STATUS = PASS
