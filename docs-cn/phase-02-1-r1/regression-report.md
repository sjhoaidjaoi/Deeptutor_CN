# Phase 02.1-R1 回归报告

## 当前源码最终批次

| 批次 | 结果 | 证据 |
|---|---:|---|
| 预算/DashScope/Metrics/Ledger 专项 | 61 passed | `request-budget-r1-pytest.log` |
| 设置、Embedding、Agentic、OpenAI-compatible | 277 passed | `related-regression-pytest.log` |
| QUICK pytest 步骤 | 29 passed（27 + 2） | `logs/quick/` |
| QUICK `pip check` | PASS | `logs/quick/pip-check.log` |
| QUICK contracts | PASS | `logs/quick/contracts.log` |
| QUICK typecheck | PASS | `logs/quick/typecheck.log` |

最终 61 与 277 的文件集合不重叠，目标 Python 回归共 338 项通过。QUICK
额外 pytest 为 29 项，因此本轮所执行的不重复 pytest 合计 367 项。

## QUICK 原入口

实际执行：

```powershell
.\scripts\cn-regression\run.ps1 -Mode QUICK -StepTimeoutSeconds 60
```

结果：`exit_code=0`，`model_mode=OFFLINE`。

隔离边界真实状态：

- `windows_appcontainer=true`
- `network_capabilities=[]`
- `network_disabled=true`
- `127.0.0.1` 与 `::1` 探针均被拒绝
- `connections_received=0`

保留了 AppContainer 前置检查，没有删除或放宽安全检查。QUICK 原始入口本轮
为 PASS，不是 BLOCKED。

## 未执行

- 未重复 15,000+ 项完整 Python 套件。
- 未重复 Phase 01 全量安全验收。
- 未修改 UI 源码，因此未重新生成全量 UI 截图。
- 未执行真实付费模型调用。

## 说明

QUICK 使用源码快照与 AppContainer 离线边界；专项测试在本地回环网络隔离环境
中执行。二者用途不同，均记录原始结果，没有用一种结果替代另一种。
