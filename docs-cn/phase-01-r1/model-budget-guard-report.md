# 零付费测试隔离与模型预算

所有执行均为 OFFLINE。`run.ps1` 只接受 QUICK、CORE、FULL，回归不恢复用户生产环境。历史 Phase 01 的真实调用和成本超限记录保留，后者包含 36 次 LLM、66,434 tokens、31 次空会话归属，Embedding 真实请求次数没有独立计数。[历史成本证据](../phase-01/performance-evidence.json)

| 防护 | 实际证据 |
| --- | --- |
| 凭证、状态和代理 | 子进程环境采用允许列表。剥离 Provider key、代理变量、Node/Python 启动注入及用户 profile。每轮隔离 HOME、APPDATA、临时目录、设置和 SQLite。父进程伪凭证和配置文件未变化。 |
| Windows 网络边界 | 校验 AppContainer 令牌和无 Internet/LAN capability。对两个临时回环地址启动假服务，使用 `python -S`、Node 原生 TCP 和系统 curl 测试。IPv4、IPv6 都报拒绝，假服务接受连接数为 0。预检失败时后续命令不会启动。 |
| Python 启动期及后代 | sitecustomize 在业务导入前拒绝 IP connect、connect_ex 和 sendto。`-S` 与非 Python 子进程仍受进程令牌约束。Windows asyncio 自唤醒用同进程命名管道，保留异步操作覆盖。 |
| Node、Vitest、构建 | 专用 Node 22.23.5 和 npm 10.9.9，测试在相同边界内。Next 构建从隔离 Home 取设置，API 指向 `.invalid` fixture origin，使用独立 dist 目录。 |
| 浏览器 | Playwright 新建隔离上下文，拦截所有请求，禁用 Service Worker，对 WebSocket fail closed。预期只放行内存 fixture。Chrome、Edge 均在尝试脚本的导航前退出，浏览器导航行为仍未动态验证。 |
| 后端与后台任务 | 隔离 FastAPI lifespan 启动、readiness 与正常关闭已验证。标题、首页建议、Composer/学习提示、任务恢复、重试和索引会继承同一凭证环境及 OS 网络边界。假的 SQLite 和模型预算进入本轮专用目录。 |
| 最终回归 | QUICK、CORE 和 FULL 的网络预检均再次得到 IPv4/IPv6 `10013`/`EACCES`/`curl 7`，假监听连接数为 0。FULL 的 57 个失败全部来自 OS 能力阻断，没有一次真实 Provider 请求。 |

`RequestBudget` 使用 SQLite `BEGIN IMMEDIATE` 在每次 transport send 前原子占额。分项为 LLM、Embedding、Rerank、Other。记录时间、分项、触发来源、可空会话和阻止/预占结果。测试覆盖默认关闭、0 额度、24 次并发竞争 4 个额度、后台请求、失败返回与重试、Embedding 独立额度、凭证剥离、拒绝非 fixture 目标。Transport 只接受 `httpx.MockTransport` 和 `fixture-` 凭证。六项测试通过；未来 LIVE 需要实现真实传输入口及统一接入审计，本轮没有实际 LIVE 网络入口。

本阶段新增真实调用为 `LLM_CALLS=0`、`EMBEDDING_CALLS=0`、`EXTERNAL_RERANK_CALLS=0`、`OTHER_PAID_MODEL_CALLS=0`。结论来自无网络令牌、原生子进程预检、假服务零连接、启动环境隔离及本轮没有访问真实 Provider 或用户后端。这里的零是本轮 Codex 回归范围，用户独立运行服务产生的请求不归入这一范围。[Microsoft AppContainer 网络隔离说明](https://learn.microsoft.com/en-us/windows/win32/secauthz/appcontainer-isolation)

SDK 作用域回归单独执行时记录了 3 次本地被拦截后进入退避的模型尝试，随后用例通过。该路径证明预算以外的业务后台重试同样受进程与 socket 防护约束，模拟预算日志与这些真实外发为零的尝试分别保存。

`scripts/cn-regression/run.ps1` 的 OFFLINE 入口要求预先存在无网络的 Windows AppContainer，裸 Windows 会在预检时失败。每次结果写入新建的 `.pytest_tmp/r1-*`。历史 Phase 01 报告里的 LIVE、浏览器基线和 Web 上传脚本属于当时的取证入口，本轮调度器没有调用这些历史脚本。

最终 `QUICK` 退出码为 0；`CORE` 和 `FULL` 因上述环境能力及浏览器启动失败保持退出码 1。该状态下没有启用 LIVE，也没有把本地 fake transport 标记为真实模型验收。
