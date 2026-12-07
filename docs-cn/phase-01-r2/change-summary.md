# Phase 01-R2 改动范围

R2 代码提交：`d842cd2483a76a14f42a9c84c12f0330bab7e3ad`。

## 生产代码

| 文件 | 最小修复 |
| --- | --- |
| `deeptutor/runtime/process.py` | Job Object 绑定；Toolhelp 子孙枚举；taskkill 成功/失败/超时后的真实清理和验证；Job 句柄释放；PID 边界校验。 |
| `deeptutor/plugins/runtime.py` | 两种 worker 启动后立即绑定进程树。 |
| `deeptutor/modules/lifecycle.py` | pip 子进程绑定，正常退出释放 Job。 |
| `deeptutor/agents/math_animator/renderer.py` | Manim 子进程绑定，正常退出释放 Job。 |

## 测试与回归工具

| 范围 | 改动 |
| --- | --- |
| `tests/runtime/test_process_cleanup_r2.py` | 7 个真实进程树与 Job 生命周期测试。 |
| `tests/services/test_acp_backend.py` | ACP fixture 使用实际 Python 解释器，避开 uv venv launcher 持有继承管道。 |
| `scripts/cn-regression/r2_*.py` | 环境预检、42 项残留复验、独立运行时、截图对比。 |
| `scripts/cn-regression/r2_loopback/*` | Python/Node loopback-only guard。 |
| `web/scripts/phase01-r2-ui.mjs` | 52 页面组合、关键交互、请求阻断和截图。 |
| `scripts/cn-regression/pytest_phase01_r1.py`、`run_modes.py` | 收集 collection skips 和 unique final status。 |
| `web/scripts/phase01-r1-font-responses.cjs` | 多候选本地构建字体缓存。 |

## 改动边界

- 没有重构 UI 或 Agent Runtime。
- 没有进入 Phase 02。
- 没有修改真实用户数据、模型配置、历史报告或 Tag。
- 没有 push。
- 生产源码 diff 汇总见 [production-source-diff.json](production-source-diff.json)。
