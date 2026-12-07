# Phase 01-R3 交付索引

- [acceptance-report.md](acceptance-report.md)：最终状态与唯一人工操作。
- [evidence.json](evidence.json)：结构化验收摘要。
- [environment-preflight.json](environment-preflight.json)：Developer Mode、符号链接、回环、网络适配器与外部探测。
- [symlink-test-results.json](symlink-test-results.json)：15 个原始安全节点。
- [targeted-results.json](targeted-results.json)：15 symlink + 11 process 的统一 pytest 结果。
- [process-boundary-report.md](process-boundary-report.md)：unknown、PID 复用和绑定竞态。
- [offline-isolation-report.md](offline-isolation-report.md)：当前断网阻塞与一键脚本。
- [build-isolation-report.md](build-isolation-report.md)：生产构建目录保护。
- [remaining-issues.md](remaining-issues.md)：唯一必要人工操作。
- [change-summary.md](change-summary.md)：本轮实际修改。
- [r3-code.diff](r3-code.diff)：R3 完整 Git diff。
- [r2-to-r3-production.diff](r2-to-r3-production.diff)：R2 到 R3 生产源码差异。
- [logs/](logs/)：原始 pytest 与构建日志。
