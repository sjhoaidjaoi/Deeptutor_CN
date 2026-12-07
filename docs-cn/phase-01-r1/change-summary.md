# Phase 01-R1 改动范围

基于 `develop-cn` 上的 `48a8718517638170cfd54a5c685ad0c7c84786c6`，Phase 01-R1 代码提交为 `dff6375f`。阶段报告、测试结果和代码独立归档。原验收 Tag 指向 `921d8be2f9984a933c9aeb67b20c0f9d2188c23d`。

| 文件 | 改动原因 |
| --- | --- |
| `deeptutor/core/turn_request.py` | 将空正文的附件豁免限制为具有可用定位字段的描述。 |
| `deeptutor/services/session/sqlite_store.py` | 序列化旧库迁移，保留源库及失败后重试机会。 |
| `deeptutor/utils/sqlite_paths.py`、`deeptutor/services/workspace/data_migration.py`、`deeptutor/services/memory/snapshot/adapters.py`、`deeptutor/learning/migration.py` | 在只读 SQLite URI 中正确处理路径和 Windows 扩展前缀；学习归档锁在锁内初始化哨兵。 |
| `deeptutor/services/workspace/execution.py` | 在被引用的工作区路径中匹配工具所用的正斜杠逻辑路径。 |
| `deeptutor/reading/store.py` | 固定 EPUB MIME，并对 Windows 目录发布替换做有界重试。 |
| `deeptutor/runtime/process.py` | `taskkill` 受限时终止直接子进程并核验退出，确保清理失败不会被吞掉。 |
| `deeptutor/services/settings/interface_settings.py` | 复用带 replace 重试的原子 JSON 写入，修复并发偏好更新。 |
| `deeptutor/services/singleflight_cache.py` | 修复 Python 3.14 下取消 waiter 后 shielded Future 的未处理异常。 |
| `deeptutor/services/llm/provider_core/codebuddy_provider.py` | 正确启动含空格、`&` 和扩展路径前缀的 Windows `.cmd` shim。 |
| `deeptutor/video_learning/invidious_account_storage.py` | 私有状态文件使用 Win32 扩展路径完成 open/rename/unlink。 |
| `web/components/chat/home/ModelSelector.tsx`、`web/components/sidebar/ModelGoPromoCard.tsx` | 以事件清理及外部存储订阅修复两个 React lint 错误。 |
| `web/next.config.js` | OFFLINE 构建读隔离运行目录中的设置。 |
| `web/scripts/build.mjs`、`web/scripts/phase01-r1-font-responses.cjs` | OFFLINE 构建复用本机原字体缓存，串行文件操作以避开 Windows 目录写入冲突。 |
| `web/tests/code-block-themes.test.ts`、`web/tests/sidebar-lazy-history.spec.tsx` | 适配 CSS 换行及侧栏当前功能契约。 |
| `tests/api/test_unified_ws_protocol.py`、`tests/core/test_turn_request_empty_input.py` | 保护空输入的协议拒绝与原合法附件语义。 |
| `tests/core/test_builtin_tools.py`、`tests/core/test_stream_bus_cross_loop_input.py`、`tests/services/sandbox/test_sandbox.py` | 保留工具命令、跨线程唤醒和沙箱 mount 的平台原生断言。 |
| `tests/cli/test_notebook_cli.py`、`tests/services/memory/test_snapshot_adapters.py`、`tests/services/parsing/test_cache.py`、`tests/services/partners/test_safe_filename.py` | 使用稳定的字节、真实持久化文件名和本机路径构建夹具。 |
| `tests/services/cli_apps/*`、`tests/knowledge/test_manager_concurrent_reads.py`、`tests/services/skill/test_skill_hub.py`、`tests/video_learning/test_invidious_account.py` | 改用平台原生 CLI 目录、Windows ACL/长路径语义和跨平台命令；增强真实失败诊断。 |
| `tests/services/llm/test_codebuddy_provider.py`、`tests/scripts/test_update.py`、`tests/scripts/test_pre_commit_hook.py` | 保护 Windows 批处理 shim；Git 参数去除不兼容扩展前缀；缺少 POSIX `sh` 时明确记录环境跳过。 |
| `tests/services/session/test_sqlite_store.py`、`tests/services/workspace/test_data_migration.py` | 添加合成迁移故障和 WAL 验证，修正 Windows 夹具句柄及路径。 |
| `scripts/cn-regression/run.ps1`、`run_modes.py`、`offline_runtime.py`、`offline/sitecustomize.py` | 统一 OFFLINE 入口、环境裁剪、进程级预检与分步骤证据。 |
| `scripts/cn-regression/compare_phase01.py`、`pytest_phase01_r1.py` | 可复现 Git 源码隔离、导入校验和按 pytest 阶段统计。 |
| `scripts/cn-regression/model_budget.py`、`test_model_budget.py` | 仅在假模型 transport 验证原子预算与隔离。 |
| `web/scripts/phase01-r1-browser-guard.mjs` | 新浏览器上下文使用 fixture 响应并拒绝其他 HTTP/WebSocket。 |
| `docs-cn/phase-01-r1/` | 验收报告、结构化证据、原失败逐项对照和脱敏摘要。 |

最终 FULL 的隔离源码快照包含上述修复。最后一次 FULL 为 15,255 passed / 57 failed / 244 skipped / 1 deselected；其后学习归档并发锁再修复 1 项并定向通过。前端检查复用本机安装依赖，Next 构建输出放入本次运行独占的 `web/dist` 子目录并成功完成。
