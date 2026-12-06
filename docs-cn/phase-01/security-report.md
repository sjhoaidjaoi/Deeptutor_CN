# Phase 01 安全与 Git 卫生报告

## 扫描

最终工作树扫描：

```powershell
.\scripts\cn-regression\security_scan.ps1
```

退出码 `0`。共检查 75 个变更/未跟踪路径：

- 禁止提交路径：0。
- 潜在密钥路径：0。
- `data/user/chat_history.db`：已由 Git ignore。
- 扫描命中内容从不打印，只输出文件路径。

最终暂存区再次使用：

```powershell
.\scripts\cn-regression\security_scan.ps1 -Staged
```

暂存区共检查 76 个路径，退出码 `0`；禁止路径 0、潜在密钥路径 0、私有数据忽略检查为 true。

## 数据与凭证

- 未提交 `.env`、`data/`、`.venv/`、`node_modules/`、`.pytest_tmp/`、`.next*/` 或用户知识库。
- 未输出 API Key 原文或真实 Authorization Header。
- Provider URL 审计只保留公开接口地址，不含凭证。
- RAG、Agent 和性能证据均未包含 Prompt 正文之外的用户秘密；模型调用账本只汇总数量与 Token。

## Git 操作

- 固定基线 Tag：`baseline/phase-00-accepted`。
- 未 reset、clean、force push 或改写上游历史。
- 未向远端推送。
- Phase 01 使用独立本地提交。

SECURITY_STATUS = PASS
