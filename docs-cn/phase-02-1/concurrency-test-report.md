# 并发预算报告

环境：Windows 11、Python 3.14.2、SQLite WAL、隔离本地文件。

`test_actual_agentic_client_concurrency_never_exceeds_budget` 通过生产
`build_openai_client()` 同时发起 100 个请求，预算设为 10。结果：

| 指标 | 结果 |
|---|---:|
| 成功到达本地服务 | 10 |
| 预算拒绝 | 90 |
| 本地服务实际收到 | 10 |
| 预算事件 | 100（含拒绝记录） |

同一测试重复运行通过，未观察到重复预留或超出预算。SQLite
`BEGIN IMMEDIATE` 使该保证覆盖共享同一数据库的多进程；不同数据库或不同
账户范围不共享计数。
