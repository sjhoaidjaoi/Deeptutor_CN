# Phase 01 后端测试报告

## 环境与隔离

- Python：3.14.2。
- 执行目录：项目根目录。
- `DEEPTUTOR_HOME`：独立 `.pytest_tmp/cn-regression/python-home`。
- 每个 pytest 步骤使用独立 `--basetemp`。
- 所有离线步骤加载 `pytest_offline_guard`，拒绝非回环 socket。
- 不清理或改写当前用户 SQLite、会话和知识库。

## 收集

```powershell
.\.venv\Scripts\python.exe -m pytest -p pytest_offline_guard tests deeptutor/learning/tests --collect-only -q
```

退出码 `0`，收集 `15546` 项。该数量包含 Phase 01 新增测试。

## 定向结果

| 范围 | 结果 | 退出码 |
| --- | --- | --- |
| 空消息契约 | 11 passed | 0 |
| 空白 WebSocket 拒绝 | 4 passed | 0 |
| TurnRequest 模型选择 + 再生成 | 61 passed | 0 |
| 离线 Agent `workspace_list` | 1 passed | 0 |
| `tests/core` | 501 passed / 3 failed | 1 |
| SQLite store | 52 passed / 1 failed | 1 |

### `tests/core` 失败

三个失败均由 Windows 命令形式与测试硬编码 POSIX 断言不一致引起：

- 测试期待 `python3`，实际为 Windows `python`。
- 测试期待 `c++`，实际为 `g++`。
- 测试期待 `/` 路径，实际为 `\`。

没有修改原版执行器或删除测试。

### SQLite 失败

`test_sqlite_store_migrates_legacy_chat_history_db` 断言旧 `data/chat_history.db` 被删除；Windows 上文件仍存在。其他 52 项通过。需负责人确认迁移约定是逻辑迁移还是物理删除。

## 完整套件

FULL 使用实际项目测试集合，排除两个需要显式 opt-in 的付费测试：

- `tests/services/llm/test_llm_live.py`
- `tests/integration/test_prompt_cache.py`

实际执行退出码 `1`，耗时 23 分 37.8 秒：

| 结果 | 数量 |
| --- | ---: |
| PASSED | 15235 |
| FAILED | 89 |
| SKIPPED | 222 |
| ERROR | 1 |
| WARNING | 55 |
| PASSED SUBTESTS | 31 |

完整逐项名单：

`docs-cn/phase-01/full-python-failures.json`

失败集中在 40 个文件。数量最多的文件为：

| 文件 | 失败/错误数 |
| --- | ---: |
| `tests/video_learning/test_invidious_account.py` | 11 |
| `tests/multi_user/test_kb_move.py` | 8 |
| `tests/services/cli_apps/test_installer_recovery.py` | 5 |
| `tests/services/workspace/test_data_migration.py` | 5 |
| `tests/api/test_render_storage.py` | 4 |
| `tests/app/test_lost_ack_resend_reuses_session.py` | 4 |
| `tests/services/cli_apps/test_installer.py` | 4 |
| `tests/services/memory/test_snapshot_adapters.py` | 4 |
| `tests/core/test_builtin_tools.py` | 3 |
| `tests/reading/test_ingestion.py` | 3 |
| `tests/scripts/test_update.py` | 3 |
| `tests/services/sandbox/test_sandbox.py` | 3 |

可直接确认的失败类别包括：

- Windows 无符号链接创建特权：`WinError 1314`。
- Windows 文件替换/访问错误：`WinError 5`。
- POSIX 命令与路径断言。
- 子进程工具链、虚拟环境、Git bare repository、插件/CLI 安装夹具失败。
- 异步重发与恢复测试的超时或取消。
- 其余集成测试需要逐文件复核，不能在 Phase 01 中断言都是上游问题。

没有把 89 个失败概括成“环境问题”后忽略。它们全部保留在逐项索引中，Phase 01 不宣称后端全绿，正式结论提交负责人复核。

## 结论

后端定向核心能力可执行，但完整套件仍有 89 failed + 1 error，且未经授权不修改相应原版源码。完整套件还需负责人复核。

BACKEND_TEST_STATUS = FAIL
