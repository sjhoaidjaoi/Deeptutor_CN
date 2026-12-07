# 调用归属、用量与配置边界报告

## 嵌套调用

`model_call_scope()` 在以下情况创建子范围：

- `service_type` 不同；
- Provider 不同；
- 模型不同。

LLM 调用中触发 Embedding 时，Embedding 行使用自己的
`service_type=embedding`、Provider 和模型，并通过
`parent_request_id` 关联外层逻辑请求。

## Fallback

Primary 与不同 Provider/模型的 fallback 分别记录真实 Provider 和模型。
Fallback 行 `fallback=1`。外部 Subagent 通过
`governed_external_call()` 记录实际 backend/model/source。

## 逻辑请求与实际尝试

- `logical_request_id`：一次逻辑调用。
- `request_id`：每次实际 attempt。
- `parent_request_id`：嵌套逻辑调用的父逻辑请求。

同一逻辑调用的重试拥有不同实际 `request_id`，共享
`logical_request_id`，并设置 `retry=1`。

## Token 语义

| 数据来源 | 存储位置 | 状态 |
|---|---|---|
| Provider 真实 Token | `prompt_tokens` 等 | `success`，`usage_source=provider` |
| 系统估算 Token | `estimated_*_tokens` | `usage_estimated`，`usage_source=estimated` |
| 未知 Token | 两套字段均为 NULL | `usage_unknown`，`usage_source=unknown` |

缺失 usage 不会写成 0。后续估算结算不会覆盖已有 Provider 真实 Token。
同一 request 的重复结算不会改变 `sent_at` 或重复增加预算次数。

## 账户范围

`usage.sqlite3` 是原版账户存储范围。当前 `global` 的含义是：

> 当前账户 usage 数据库内的全局范围

它不是跨账户、跨数据库或整个部署实例的全平台限额。本轮未实现分布式跨账户
预算。

## 配置

- 负数、布尔值、小数、非法字符串、NaN、Infinity、越界值均拒绝。
- JSON 整数与十进制环境变量整数保持兼容。
- 空配置表示不限；`0` 表示禁止。
- 未创建 `usage.sqlite3` 时，状态查询仍返回实际配置的 limit、`used=0`
  和正确 remaining。

## 测试范围

独立测试运行 ID 只统计当前批次。同批次的多个子任务共享上限，新批次不会
无限累计历史测试调用。
