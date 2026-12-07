# 示例项目

`todo-api/` 由 `minority-harness-engineering` 脚手架生成，并按六阶段补齐了文档。

## 已验证

- `make setup && make check` 全绿（格式、lint、类型、构建、测试、密钥扫描）。
- `docker compose config` 通过。
- 本地启动后 `GET /healthz` 返回 200。
- 注入类型错误、lint 违规、失败测试，三类均被拦截。

## 重新验证

```bash
cd todo-api
make setup
make check
```

`node_modules/` 与 `dist/` 不入库，需要先执行 `make setup`。
