# Phase 00-R1 与 Phase 01 对照

基线为 `921d8be2f9984a933c9aeb67b20c0f9d2188c23d`，原 Phase 01 为 `48a8718517638170cfd54a5c685ad0c7c84786c6`。`baseline/phase-00-accepted` 解引用为该基线提交。两份源码分别由 `git archive` 导出到测试临时目录，统一使用 Python 3.14.2、现有依赖、Windows AppContainer 与隔离运行目录。pytest 在 session start 断言 `deeptutor.__file__` 精确匹配预定源码。Git 导出避开了本地 editable 安装与当前分支切换。

| 定向执行条件 | 基线 | 原 Phase 01 | 修复后 |
| --- | ---: | ---: | ---: |
| 普通 Win32 临时路径 | 10 passed / 80 failed | 9 passed / 81 failed | 定向验证个别修复 |
| 扩展长度临时路径 | 35 passed / 55 failed | 35 passed / 55 failed | 一次 90 项运行 54 passed / 36 failed，随后 EPUB 定向 1 passed |

两版均实际收集并执行历史清单的全部 90 个 node ID，缺少项为 0。每行记录原始异常摘要、setup/call/teardown、两个路径条件、修复后状态、功能影响和下一步。归因标签可重叠，基线复现状态独立。`B` 只用于已定位到既有产品代码行为的项目，Windows 环境及测试问题另计。[逐项矩阵](failure-triage.json)

综合后续定向修复，34 个历史条目已离线验证修复，27 个在扩展长度测试目录中通过，8 个历史异常未能复现，1 个属于新增测试路径兼容修复，20 个仍未解决但均已完成环境根因定位。后 20 项分别为 15 个符号链接权限、4 个 POSIX/Git 工具链能力和 1 个 ACP 管道时序限制。确认由 Phase 01 引入的问题仍为 0。原 90 项按非互斥标签统计为 A 0、B 4、C 82、D 29、E 21、F 6、G 14。

普通路径中只在 Phase 01 失败的 `test_media_without_speech_stays_playable_instead_of_failing`，失败表现为后台仍处于 `media-pending`。两版相关实现和测试相同。扩展路径下基线、Phase 01、修复后三次均通过。暂未确认任何 Phase 01 新增问题。历史 FULL 中此项异常为另一种表现，保留在矩阵中。

Windows `LongPathsEnabled=0`。两版扩展路径使用 `\\?\` 前缀，未修改机器设置。原版重发 4 项、知识库迁移 8 项在 Phase 01 相同源码的扩展路径定向运行中通过。扩展路径还触发了未正确编码 SQLite 只读路径的真实兼容缺陷。普通超长路径实际部署行为仍需专门验证。

历史独立收集命令报 15,546 项。历史 FULL 原始汇总为 15,235 通过、89 失败、222 跳过、1 error、55 warnings 和 31 个通过的 subtests。前三项合计已为 15,546，额外的 setup error 不能从另一条收集命令中直接反推唯一用例数。历史命令排除了两个显式付费文件，保留两种口径。新报告独立记录收集、实际有执行报告的 node ID、每阶段与 subtest。[历史失败索引](../phase-01/full-python-failures.json)
