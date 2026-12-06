# Phase 01 上游与研发基线

## 固定基线

| 项目 | 实际值 |
| --- | --- |
| 项目路径 | `C:\Users\wangiii\Desktop\DeepTutor-CN` |
| 上游仓库 | `https://github.com/HKUDS/DeepTutor.git` |
| 上游版本 | `v1.7.5` |
| 上游 Commit | `a3bbcc70b34bd19d603df1c702cc40c5936105a7` |
| Phase 00 Commit | `e4d5cc45423afe27a94505634d84b85d7149f724` |
| Phase 00-R1 Commit | `921d8be2f9984a933c9aeb67b20c0f9d2188c23d` |
| 研发分支 | `develop-cn` |
| 通过版本 Tag | `baseline/phase-00-accepted` |
| Tag 指向 | `921d8be2f9984a933c9aeb67b20c0f9d2188c23d` |

Phase 00 和 Phase 00-R1 均直接位于上游提交之后，没有改写上游提交历史。Tag 在创建前已确认不存在，创建后已验证指向 Phase 00-R1。

## Phase 00 与 00-R1 差异

Phase 00 提交新增 18 个文件、1078 行；Phase 00-R1 新增 19 个文件、997 行。两批差异均为：

- `docs-cn/phase-00*` 验收与证据。
- `scripts/phase00/*` Windows 启停辅助脚本。
- `start-deeptutor.cmd`。
- `web/scripts/phase00*.mjs` 浏览器检查脚本。

Phase 00 与 00-R1 未修改 `deeptutor/` 下的原版业务源码。`LICENSE` 未被两批提交修改，Apache-2.0 与上游版权声明保留。

该仓库使用无 blob 的 partial clone。当前对旧上游对象的差异命令可能触发远端 lazy fetch；这不会改变已固定的 Commit SHA、Tag 和两次提交自身的文件统计。Phase 01 当前工作树差异以 `git diff --name-status` 和最终提交为准。

## Phase 01 源码影响边界

唯一修改的原版业务源码是：

`deeptutor/core/turn_request.py`

修改用途仅为 BUG-001 的统一 `TurnRequest` 合法性校验。其余 Phase 01 改动属于测试、回归工具、独立研发文档和浏览器检查脚本。

## 存储与许可证

- 数据继续使用原版 SQLite、JSON、本地文件和知识库目录。
- 未配置 MySQL，未创建 MySQL 数据库或表。
- 未迁移或替换用户会话及知识库数据。
- 主许可证：Apache License 2.0。
- 第三方声明：`THIRD_PARTY_NOTICES.md`。
- 未向 `origin` 推送 Phase 01 提交。
