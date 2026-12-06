# Rust 适配

## 版本基线

- Rust 1.95+，edition 2024
- axum 0.8、tokio 1.54、serde 1.0

## 工具与命令

| 用途 | 命令 |
|---|---|
| 格式 | `cargo fmt --check` |
| lint | `cargo clippy --all-targets -- -D warnings` |
| 编译检查 | `cargo check --all-targets` |
| 构建 | `cargo build --release` |
| 测试 | `cargo test` |
| 密钥扫描 | `cargo run --bin secretscan` |

## 目录约定

```text
src/lib.rs        领域逻辑与路由
src/main.rs       监听、健康检查、优雅退出
src/bin/secretscan.rs
tests/api.rs      基于 tower::ServiceExt 的集成测试
```

## 设计要点

- 状态用 `Arc<Mutex<HashMap<..>>>`，读操作加锁后排序，保证输出稳定。
- 路由使用 axum 0.8 的 `/{id}` 语法。
- 二进制支持 `--healthcheck`，容器内无需 curl。
- clippy 警告视为错误，CI 与本地一致。

## 部署

`rust:1.95-slim` 多阶段构建，运行镜像使用 `distroless/cc-debian12:nonroot`，入口为 release 二进制。

## 常见坑

- 忘记 `cargo fmt`，`make check` 第一步就失败。
- 测试里直接启动端口，导致并行冲突；应使用 `oneshot` 调用 Router。
- 把 `--healthcheck` 写成默认行为，容器启动即退出。
