# Go 适配

状态：已提供脚手架，纯标准库实现。

## 版本基线

- Go 1.26 或更高
- go modules
- golangci-lint

## 工具与命令

| 用途 | 工具 | 命令 |
|---|---|---|
| 格式 | gofmt | `gofmt -l .` |
| lint | go vet + gofmt | `go vet ./...`、`gofmt -l .` |
| 类型 | 编译器 | `go build ./...` |
| 构建 | go build | `go build ./cmd/app` |
| 测试 | go test | `go test ./... -race` |
| 密钥扫描 | 仓库脚本 | `go run ./tools/secretscan` |

## 目录约定

```text
cmd/server/main.go
internal/
├── task/
└── api/
tools/secretscan/
```

`internal/` 阻止外部导入；领域包不依赖传输层。

## 配置要点

- `go.mod` 锁定 Go 版本与依赖
- 可选在 CI 增加 golangci-lint；本地以 vet 与 gofmt 为准
- 测试默认开启 `-race`
- 二进制支持 `-healthcheck`，容器内无需额外工具

## 常见坑

- 用 `any` 替代明确类型。
- 错误只返回不包装，丢失上下文。
- 表驱动测试缺少 `t.Run` 子测试名。
