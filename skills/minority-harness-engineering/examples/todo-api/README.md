# Todo API

由 minority-harness-engineering 生成。

## 快速开始

```bash
make setup
make check
make dev
```

服务默认监听 `http://localhost:3000`，健康检查为 `/healthz`。

## 检查

`make check` 依次执行格式、lint、类型、构建、测试与密钥扫描。提交前可运行 `make check-fast`。

## 结构

```text
src/core.ts    领域逻辑
src/server.ts  HTTP 入口
docs/          六阶段文档
```
