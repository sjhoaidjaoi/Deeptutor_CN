# 真实模型调用测试

## 连接测试

通过原版 Language models 测试 Runner 使用已保存的 DashScope 凭证发起真实请求：

```text
Resolved model: qwen-plus
Binding: dashscope
Request target: https://dashscope.aliyuncs.com/compatible-mode/v1
Response: OK
Result: LLM test completed successfully.
```

模型上下文窗口没有被 Provider 明确返回，原版检测器记录：

```text
Context capacity unknown; conservative budget 65536 tokens.
```

## 中文对话

会话 ID：`unified_1796559278247_53b6e76e`

用户问题：

> 请用中文解释操作系统中进程与线程的区别，并给出简单例子。

结果：

- HTTP/WebSocket 链路：PASS
- 中文回答：PASS
- Markdown 标题、列表、表格和引用：PASS
- 流式 `content` 事件：153 个
- 完整事件数量：305
- 最终状态：`completed`
- 响应包含进程/线程定义、资源和通信差异、浏览器例子及总结

浏览器渲染证据：`screenshots/chat-multiturn.png`。

## 多轮上下文

在同一会话继续发送：

> 根据上一条回答，解释为什么多线程程序需要考虑线程安全。

结果：

- 会话 ID 保持一致
- 流式 `content` 事件：236 个
- 最终状态：`completed`
- 回答明确引用前一轮的“共享内存”和“隔离性”讨论
- 包含竞态条件、内存可见性、指令重排序、互斥锁、原子操作和不可变对象
- API 重启后读取该会话为 4 条消息：user / assistant / user / assistant

## 轻量模型候选

临时添加 `qwen-turbo` 后，通过原版 `/ws` 发起真实短请求。DashScope 返回：

```text
HTTP 429 The model provider is rate-limiting or out of quota
```

未将失败模型保留在目录中，当前默认模型仍为 `qwen-plus`。

## 结论

- REAL_CHAT_STATUS：PASS
- STREAMING_STATUS：PASS
- MULTI_TURN_STATUS：PASS
