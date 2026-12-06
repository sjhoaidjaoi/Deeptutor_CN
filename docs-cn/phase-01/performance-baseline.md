# Phase 01 性能与成本基线

## 执行

```powershell
.\.venv\Scripts\python.exe .\scripts\cn-regression\performance_snapshot.py
```

退出码 `0`。机器可读结果：

`docs-cn/phase-01/performance-evidence.json`

测量发生在安全重启后的最终服务实例。API 为 `127.0.0.1:8001`，Web 为 `127.0.0.1:3782`。

## 启动与内存

| 指标 | 单次实测 |
| --- | ---: |
| 优雅停止 | 7.96 s |
| 停止后启动到 ready | 76.02 s |
| 进程树 RSS | 370.6 MB |
| Launcher 状态 | ready |

启动包含 source-production 前端准备，因此是一次偏冷的观察，不与开发热启动混同。样本量不足，不能作为生产容量结论。

## 本地 API

| 接口 | 样本 | 平均 | P95 | 最小 | 最大 |
| --- | ---: | ---: | ---: | ---: | ---: |
| `/health/ready` | 20 | 10.8 ms | 27.4 ms | 2.0 ms | 29.7 ms |
| `/api/settings` | 10 | 24.8 ms | 30.9 ms | 15.7 ms | 31.9 ms |
| `/api/sessions?limit=20` | 10 | 27.9 ms | 33.0 ms | 14.7 ms | 33.9 ms |

## 页面导航

Playwright `DOMContentLoaded` 导航耗时：

| 页面 | ms |
| --- | ---: |
| Home | 28 |
| Chat | 23 |
| Chat history | 27 |
| Workspace | 24 |
| Providers | 25 |
| Language models | 25 |
| Task models | 24 |
| Embedding models | 24 |
| Knowledge base | 26 |
| Learning | 24 |
| Notes | 24 |
| Calendar | 25 |
| Task board | 22 |

该指标不是完整 LCP/TBT/网络传输性能。

## 模型与知识库

显式真实 Agent：

- TTFT 14,596.1 ms。
- 总耗时 16,294.5 ms。
- 15,828 tokens。

Phase 01 RAG：

- 客户端 TTFT 13,569.7 ms。
- 客户端总耗时 16,028.8 ms。
- 12,760 tokens。
- 独立检索 6,397.2 ms。
- 索引使用 `text-embedding-v3`、1024 维、LlamaIndex `version-1`。

没有 Provider 账单，因此不记录伪精确人民币或美元费用。

## 实际调用账本与预算突破

只读查询 `data/user/usage.sqlite3`，Phase 01 观察窗口内记录：

| 项目 | 实际值 |
| --- | ---: |
| LLM 调用 | 36 |
| Prompt tokens | 62,791 |
| Completion tokens | 3,643 |
| Total tokens | 66,434 |
| 空会话归属调用 | 31 |
| 明确 Agent 调用 | 2 |
| 明确 RAG 调用 | 2 |
| 其他具名会话调用 | 1 |

因此“全部语言模型和 Embedding 请求不超过 12 次”的规划上限已经被突破。账本不含 Prompt 原文，空会话归属记录不能用猜测补写来源。该问题登记为 BUG-015，Phase 01 不将成本控制标为通过。

Embedding 请求次数没有独立账本；`/api/knowledge-bases/embedding-usage` 只返回配置使用关系，不返回请求次数，故记为不可统计。

PERFORMANCE_BASELINE_STATUS = PASS（基线已建立，但成本预算约束失败）
