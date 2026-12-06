# DeepTutor 上游基线

## 仓库与版本

| 项目 | 实际值 |
| --- | --- |
| 官方仓库 | `https://github.com/HKUDS/DeepTutor.git` |
| 官方版本 | `v1.7.5` |
| 正式发布 | 是；`draft=false`、`prerelease=false` |
| 发布时间 | 2026-12-03 12:37:00 UTC |
| 完整 Commit SHA | `a3bbcc70b34bd19d603df1c702cc40c5936105a7` |
| Tag 指向 | `v1.7.5` |
| 本地研发分支 | `develop-cn` |
| 上游远端 | `origin` → 官方 HTTPS 仓库 |
| 当前 HEAD | `a3bbcc70b34bd19d603df1c702cc40c5936105a7` |
| `main` 提交历史 | 4,734 个提交 |

## Git 克隆方式

为规避当前网络对大型初始 pack 的卡顿，仓库使用以下方式克隆：

```text
git -c http.version=HTTP/1.1 clone --filter=blob:none --no-checkout --single-branch --branch main --progress https://github.com/HKUDS/DeepTutor.git .
git switch -c develop-cn v1.7.5
```

该方式保留了 `main` 的完整提交历史，远端仍为官方仓库；工作树文件按 Git partial clone 机制按需下载。未用 ZIP 覆盖或重新初始化伪造历史。

## 边界与约束

- 未向上游仓库推送任何内容。
- 未创建或切换用户自己的 GitHub Fork。
- 原版业务源码未修改。
- 本阶段仅新增 Windows 启动辅助脚本、浏览器验收脚本和 `docs-cn/phase-00/` 研发记录。
- 原版 `data/`、`.venv/`、`node_modules/`、`.next*/` 与本地运行日志均被忽略。

## 许可证与声明

- 主许可证：Apache License 2.0
- 文件：`LICENSE`
- 第三方声明：`THIRD_PARTY_NOTICES.md`
- 上游版权与第三方声明均保留。
