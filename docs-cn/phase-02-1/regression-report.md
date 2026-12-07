# 回归报告

本轮采用增量回归，没有重复执行 15,000+ 项完整 Python 套件。

| 范围 | 结果 |
|---|---:|
| 新增预算测试 | 6 passed |
| Usage Ledger / Metrics / OpenAI HTTP / Agentic Client / Embedding | 274 passed |
| 设置、预算配置、fallback 关联 | 151 passed |
| Agent Runtime、Agentic Client、Subagent | 141 passed |
| 完整 `tests/services/llm` | 1224 passed |

2026-12-07 的 QUICK 入口在普通 Windows 进程中按设计拒绝启动：
`OFFLINE requires an AppContainer process token`。本轮未修改文件安全、
进程管理或沙箱边界，因此没有放宽该检查，也没有把该次运行写成通过。

未修改前端业务源码，未重新生成 52 张 UI 截图，未修改生产构建目录。
