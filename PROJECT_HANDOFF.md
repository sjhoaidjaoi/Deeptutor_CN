# DeepTutor-CN 项目交接说明

> 文档生成时间：2026-12-08（Asia/Shanghai）  
> 用途：让下一个模型或开发者在不读取历史对话的情况下，快速了解项目进度、
> 当前代码状态、已完成工作、验证证据和必须遵守的边界。

## 0. 先读结论

1. 项目目录：`C:\Users\wangiii\Desktop\DeepTutor-CN`
2. 当前分支：`main`
3. 最近功能代码提交：`ad47e8bd553d3617af9c41465fa6a6c2f907fb42`
4. 提交标题：`fix: harden model request budget boundaries`
5. 当前工作树：干净。
6. 上游版本基线：DeepTutor `v1.7.5`
7. Phase 01 已验收基线：
   `debf72ab4362254330e9ab054f9f4aa9bab79c3c`
8. Phase 02.1 初始实现：
   `45d6d180fff1a15db54b1ba7e88f0f922e255c5d`
9. Phase 02.1-R1 定向修复与验收：
   `ad47e8bd553d3617af9c41465fa6a6c2f907fb42`
10. Phase 02.1-R1 当前状态：
    `ACCEPTED_FOR_LOCAL_REVIEW`

如果 `HEAD` 比 `ad47e8bd` 更新，应先检查新提交。正常预期是其后的文档提交；
如果还有其他代码变化，必须阅读差异后再继续。

当前停在 Phase 02.1-R1 本地评审验收阶段。**未经项目负责人明确验收和授权，
不要进入 Phase 02.2。**

## 1. 平台迁移前必须确认

`origin` 指向上游：

```text
https://github.com/HKUDS/DeepTutor.git
```

当前项目已推送到 GitHub 仓库：

```text
https://github.com/sjhoaidjaoi/Deeptutor_CN
```

对应 Git remote：

```text
deeptutor-cn  https://github.com/sjhoaidjaoi/Deeptutor_CN.git
```

本地 `main` 与 `develop-cn` 都已推送，两个远端分支在交接快照中指向同一个
提交。新平台可以直接克隆这个仓库。

注意：

- `origin` 仍然是上游 HKUDS 仓库，不要误把 `origin` 当作当前研发仓库。
- 后续向自己的研发仓库拉取/推送时使用 `deeptutor-cn`。
- 当前 `main` 已包含 Phase 02.1-R1 状态；后续是否继续在 `develop-cn` 或
  `main` 开发，以项目负责人当次指令为准。
- 克隆时默认会取得远端默认分支；如未自动选中，请显式切换：

```bash
git checkout main
```

远端同时存在 `main` 和 `develop-cn`。交接快照中二者内容一致。

评审压缩包：

```text
C:\Users\wangiii\Desktop\DeepTutor-CN\phase-02-1-r1-review.zip
```

最近记录的 SHA-256：

```text
C41131C9FC87C5FDCCD03D1CCBF9C5BD613E5E94A4FE39EE32124DC8EE8EFC62
```

该 ZIP 被 Git 忽略，不属于 GitHub 提交内容；迁移时仍要单独带走。

## 2. 项目是什么

DeepTutor 是 agent-native 智能学习伴侣，核心分两层：

- Level 1 Tools：LLM 按需调用的单步工具。
- Level 2 Capabilities：接管完整 Turn 的多阶段能力。

三个入口：

- CLI：Typer，`deeptutor_cli/main.py`
- WebSocket API：`deeptutor/api/routers/unified_ws.py`
- Python SDK：`deeptutor/app/`

统一调用链：

```text
CLI / WebSocket / SDK
        ↓
TurnApplicationService
        ↓
TurnEngine → ChatOrchestrator
        ↓
CapabilityRegistry + ToolRegistry
```

默认 capability 是 `chat`。所有 capability 最终通过
`emit_capability_result()` 输出统一 envelope，包括响应 payload 和
`UsageTracker.cost_summary`。

项目根 `.env` 被有意忽略；运行设置存放在
`data/user/settings/*.json`。

## 3. 当前研发阶段

### Phase 01

状态：已验收。

验收基线标签：

```text
baseline/phase-01-accepted
debf72ab4362254330e9ab054f9f4aa9bab79c3c
```

不要再重复 Phase 01 的全量安全验收，除非项目负责人明确要求。

### Phase 02.1

初始实现提交：

```text
45d6d180fff1a15db54b1ba7e88f0f922e255c5d
feat: integrate model request budget governance
```

该阶段建立了：

- SQLite `BEGIN IMMEDIATE` 原子预算预留。
- OpenAI-compatible 生产调用链接入。
- 原 `usage.sqlite3` 增量扩展。
- Agent、Provider、Embedding 和 Subagent 的基础预算接入。

### Phase 02.1-R1

状态：定向修复完成，已形成独立提交，等待本地评审验收。

本阶段只修复预算控制边界，没有进入 Phase 02.2。

## 4. Phase 02.1-R1 已完成内容

### 4.1 已发送请求不能因终态变化释放预算

权威消费事实已改为：

```sql
sent_at IS NOT NULL
```

不再依赖可变的最终业务 `status`。

已验证：

- 请求未发送且安全取消：释放额度。
- 成功、失败、HTTP 4xx/5xx、超时、流中断、用户取消：只要已发送就保留额度。
- 无 usage 返回：保留额度。
- 重复结算：不重复计数，也不释放已消费额度。
- 进程在发送后异常退出：再次申请预算仍然拒绝。

实现细节：

- `sent_at` 是不可逆发送证据。
- 活动 `reserved` 继续占用容量。
- `rejected` 不计入真实外发请求。

### 4.2 过期预留不能重新发送

`mark_request_sent()` 现在在 `BEGIN IMMEDIATE` 事务中验证：

- 预留存在；
- 状态是 `reserved`；
- `sent_at` 为空；
- 没有超过 TTL；
- 条件更新受影响行数恰好为 1。

失败时抛出：

```text
ModelBudgetReservationError
```

底层网络 transport 不会在授权失败后执行。

已验证：

- 不存在预留拒绝；
- 已取消预留拒绝；
- 过期预留拒绝；
- 重复发送授权拒绝；
- 同一预留并发授权只有一个成功；
- 过期回收与授权竞态中最多一个请求具有 `sent_at`。

### 4.3 HTTPX 代理与 transport 覆盖

实际版本：

```text
httpx 0.28.1
openai 3.65.0
dashscope 2.1.5
```

HTTPX 0.28.1 会从 `_mounts` 选择代理或自定义 transport。`governed_async_client()`
现在同时包装：

- 根 `_transport`
- `_mounts` 中的每个非空 transport

已用本地服务验证：

- 直接 HTTP 请求；
- 显式代理；
- `HTTP_PROXY` 环境变量代理；
- `NO_PROXY`；
- 自定义 mounted transport；
- 缺失调用上下文；
- OpenAI SDK 自动重试；
- 代理连接失败；
- 代理预算耗尽。

这不是禁用代理；用户现有代理和 `trust_env` 能力保留。

### 4.4 运行模式

模式由可信服务端进程环境控制，不能由普通请求参数提升：

| 环境变量 | 值 | 含义 |
|---|---|---|
| `DEEPTUTOR_MODEL_RUNTIME_MODE` | `normal` | 普通用户模式 |
| `DEEPTUTOR_MODEL_RUNTIME_MODE` | `offline_test` | 离线测试 |
| `DEEPTUTOR_MODEL_RUNTIME_MODE` | `live_test` | 显式真实模型测试 |
| `DEEPTUTOR_MODEL_LIVE_TEST_AUTHORIZED` | truthy | LIVE_TEST 显式授权 |
| `DEEPTUTOR_MODEL_TEST_RUN_ID` | opaque ID | 独立测试运行范围 |

NORMAL：

- 生产预算关闭时保持原版功能。
- 预算开启时不要求 LIVE_TEST 授权。

OFFLINE_TEST：

- 只允许本地 loopback 模型目标。
- 不可注入 transport 的外部 SDK/CLI invocation 拒绝。

LIVE_TEST：

- 默认拒绝。
- 必须有服务端显式授权。
- 必须有有限的 `live_max_calls`。
- 即使生产预算 `enabled=false`，也不能绕过 LIVE_TEST 限制。

设置 API 接受旧客户端字段 `test_mode` / `live_enabled`，但写入前删除；
这两个值不会再由普通用户配置持久化。

### 4.5 DashScope Native

当前用户模型配置保持不变：

- LLM：`qwen-plus`
- Embedding：`text-embedding-v3`
- 维度：1024
- Adapter：DashScope Native

已使用 DashScope SDK `2.1.5`：

- `AsyncClient`
- 注入受治理 `httpx.AsyncClient`
- `max_retries=0`
- 文本 Embedding：`client.embeddings.create()`
- 多模态 Embedding：`client.multimodal.embeddings.create()`

当前路径是 per-network-send 预算控制。

已验证：

- 文本 Embedding；
- 多模态 Embedding；
- 1024 维参数保持；
- 预算耗尽后 SDK 不发网络；
- SDK 500 不会误记为成功；
- SDK 隐藏重试关闭；
- LLM 与 Embedding 独立计数。

旧 DashScope SDK 回退路径只能做 invocation-level 治理，来源会标记为
`dashscope-native-embedding-invocation`，并且 OFFLINE_TEST 中拒绝。

### 4.6 调用归属与 Token

新增并验证：

- `logical_request_id`
- 实际 attempt `request_id`
- `parent_request_id`
- Provider
- 实际模型
- `service_type`
- retry / fallback
- test run ID

LLM 中触发 Embedding 会形成独立 Embedding 子范围，不会错误归到 LLM。

Token 分栏：

| 来源 | 存储 |
|---|---|
| Provider 真实 Token | `prompt_tokens` 等 |
| 系统估算 Token | `estimated_*_tokens` |
| 未知 Token | NULL |

缺失 usage 不会被写成 0；估算 Token 不会冒充 Provider 真实 Token。

### 4.7 配置与测试批次

拒绝：

- 负数；
- 布尔值冒充整数；
- 小数；
- 非法字符串；
- NaN；
- Infinity；
- 越界值。

设置 API 使用 strict int。未创建 `usage.sqlite3` 时，状态查询仍返回配置的
limit、`used=0` 和正确 remaining。

`test_run_max_calls` 按独立 `test_run_id` 统计；新批次不累计所有历史测试调用。

## 5. 验收状态

| 项目 | 状态 |
|---|---|
| `INTERRUPTED_BUDGET_STATUS` | PASS |
| `EXPIRED_RESERVATION_STATUS` | PASS |
| `PROXY_BUDGET_STATUS` | PASS |
| `MISSING_CONTEXT_STATUS` | PASS |
| `RUNTIME_MODE_STATUS` | PASS |
| `DASHSCOPE_NATIVE_BUDGET_STATUS` | PASS |
| `MULTIPROCESS_BUDGET_STATUS` | PASS |
| `USAGE_ATTRIBUTION_STATUS` | PASS |
| `BUDGET_CONFIG_STATUS` | PASS |
| `REGRESSION_STATUS` | PASS |
| `OFFLINE_ISOLATION_STATUS` | PASS |
| `ZERO_PAID_CALL_STATUS` | PASS |
| `SECURITY_STATUS` | PASS |
| `GIT_STATUS` | PASS |
| `PHASE_02_1_R1_STATUS` | ACCEPTED_FOR_LOCAL_REVIEW |

## 6. 验证证据

最新最终源码批次：

- 预算、DashScope、Metrics、Usage Ledger：`61 passed`
- 设置、Embedding、Agentic、OpenAI-compatible：`277 passed`
- 上述文件集合不重叠，共 `338` 项目标 Python 回归通过
- QUICK 额外 pytest：`29 passed`
- 执行过的不重复 pytest 合计：`367`
- 真实付费模型调用：`0`

QUICK 原入口：

```powershell
.\scripts\cn-regression\run.ps1 -Mode QUICK -StepTimeoutSeconds 60
```

结果：

- `exit_code=0`
- `model_mode=OFFLINE`
- `windows_appcontainer=true`
- `network_disabled=true`
- `pip check`、contracts、typecheck 均通过

关键报告：

- `docs-cn/phase-02-1-r1/acceptance-report.md`
- `docs-cn/phase-02-1-r1/evidence.json`
- `docs-cn/phase-02-1-r1/defect-reproduction-report.md`
- `docs-cn/phase-02-1-r1/budget-state-machine.md`
- `docs-cn/phase-02-1-r1/proxy-coverage-report.md`
- `docs-cn/phase-02-1-r1/runtime-mode-report.md`
- `docs-cn/phase-02-1-r1/dashscope-native-budget-report.md`
- `docs-cn/phase-02-1-r1/usage-attribution-report.md`
- `docs-cn/phase-02-1-r1/concurrency-test-report.md`
- `docs-cn/phase-02-1-r1/regression-report.md`
- `docs-cn/phase-02-1-r1/remaining-issues.md`
- `docs-cn/phase-02-1-r1/change-summary.md`

原始结果：

- `docs-cn/phase-02-1-r1/request-budget-r1-pytest.log`
- `docs-cn/phase-02-1-r1/request-budget-r1-pytest.xml`
- `docs-cn/phase-02-1-r1/related-regression-pytest.log`
- `docs-cn/phase-02-1-r1/related-regression-pytest.xml`
- `docs-cn/phase-02-1-r1/logs/quick/run.json`

## 7. 核心源码位置

| 文件 | 作用 |
|---|---|
| `deeptutor/services/llm/request_budget.py` | 预算状态机、发送授权、模式、HTTPX 治理 |
| `deeptutor/services/llm/metrics.py` | 调用归属与 TurnUsage |
| `deeptutor/services/llm/usage_ledger.py` | 原 `usage.sqlite3` 账本扩展 |
| `deeptutor/services/embedding/adapters/dashscope_native.py` | DashScope Native 文本/多模态 |
| `deeptutor/services/config/runtime_settings.py` | 预算配置规范化 |
| `deeptutor/services/config/test_runner.py` | 独立测试运行 ID |
| `deeptutor/api/routers/settings.py` | 预算设置 API |
| `tests/services/llm/test_request_budget.py` | 原预算测试 + 两个缺陷复现 |
| `tests/services/llm/test_request_budget_r1.py` | R1 专项测试 |
| `tests/services/embedding/test_dashscope_native_budget.py` | DashScope Native 专项测试 |

## 8. 已知限制

1. 本轮没有真实供应商付费调用，未验证真实费用账单。
2. 外部 CLI/Agent SDK 内部发送不可逐条观察，只能做 invocation-level 预算。
3. Anthropic 等不可注入 transport 的 SDK 仍是 invocation/stream 级边界。
4. HTTPX 代理覆盖依赖 `0.28.x` 私有结构；测试已锁定当前行为，升级 HTTPX
   必须重新验证。
5. `global` 预算指当前账户 `usage.sqlite3` 内的 global，不是整个部署实例或
   跨账户分布式总额。
6. 仅是模型请求次数预算，不是 Token 或金额硬上限。
7. 图片、视频、TTS、STT 等服务未纳入本轮预算范围。
8. 未实现跨设备、跨数据库预算协调。

不要把这些限制宣称为已经支持。

## 9. 下一阶段工作方式

### 开始前

1. 阅读 `AGENTS.md` 和本文件。
2. 执行：

```powershell
git status --short --branch
git log -5 --oneline --decorate
```

3. 确认 HEAD 是否为 `ad47e8bd`，或仅在其后有一个新增
   `PROJECT_HANDOFF.md` 的文档提交；如有其他新提交，先读差异。
4. 阅读：

```text
docs-cn/phase-02-1-r1/acceptance-report.md
docs-cn/phase-02-1-r1/evidence.json
docs-cn/phase-02-1-r1/remaining-issues.md
```

### 如果继续 Phase 02.1-R1

- 只修项目负责人指出的问题。
- 先复现，再修复，最后回归。
- 不降低测试隔离要求。
- 不伪造 BLOCKED/PASS。
- 不重复 15,000+ 项完整测试。

### 如果开始 Phase 02.2

**必须先得到项目负责人明确授权。** 当前文档不能视为 Phase 02.2 授权。

### Windows/沙箱提示

当前 R1 验证中，普通沙箱内回环 TCP 会挂起；需要本地 HTTP/SSE/代理测试时，
使用了经批准的项目外执行环境和工作区内 `--basetemp`。新平台应优先使用
项目已有离线/隔离机制，不要伪造本地网络结果。

## 10. 不可破坏的约束

- 不读取、不输出真实 API Key。
- 不调用真实付费模型，除非项目负责人明确授权 LIVE_TEST。
- 不修改用户 DashScope 模型和 Embedding 配置。
- 不破坏用户数据库、会话和知识库。
- 不迁移现有数据库。
- 不重构 Agent Runtime。
- 不删除原版功能。
- 不改变 UI 整体布局。
- 不升级 DeepTutor 上游版本，除非项目负责人另行要求。
- 不重复执行 Phase 01 全量安全验收。
- 不把外部 SDK invocation 伪称为精确网络请求硬上限。
- 不进入 Phase 02.2，除非已获明确验收授权。

## 11. 当前推荐下一步

当前最合理的下一步不是继续写代码，而是：

1. 在新平台从 GitHub 克隆项目：

```bash
git clone https://github.com/sjhoaidjaoi/Deeptutor_CN.git
cd Deeptutor_CN
git checkout main
git log -5 --oneline --decorate
```

2. 核对 `git log` 中包含 `ad47e8bd`，并确认其后的交接文档提交。
3. 从旧环境单独带走 `phase-02-1-r1-review.zip`；它没有随 Git 上传。
4. 由项目负责人完成 Phase 02.1-R1 验收确认。
5. 收到明确授权后再定义 Phase 02.2 范围。
