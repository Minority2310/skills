# G3 确定性检查

目标：把能机器判断的规则全部交给机器，让人和智能体只需要读失败信息。

## 统一入口

一个命令完成全部检查：`make check`。顺序固定：

1. 格式检查
2. lint
3. 类型检查
4. 构建
5. 单元测试
6. 依赖与密钥扫描

要求：

- 本地全量 <60 秒；超出部分拆到 CI 并行。
- 失败信息包含文件、行号、期望值与修复提示。
- 退出码 0 表示全绿，非 0 表示失败；不允许警告当成功。
- 警告预算冻结：当前警告数记录在配置中，只允许减少。

## 工具矩阵

| 阶段 | Node/TS | React/Vue | Next | Python | Go | Rust |
|---|---|---|---|---|---|---|
| 格式 | Prettier | `vp fmt`（Vue 另加 ESLint） | `vp fmt` | ruff format | gofmt | cargo fmt |
| lint | ESLint | Oxlint + ESLint(Vue) | Oxlint | ruff check | go vet | clippy |
| 类型 | tsc --noEmit | vp（React）/ vue-tsc（Vue） | tsc --noEmit | mypy --strict | 编译器 | 编译器 |
| 构建 | tsc | `vp build` | `next build` | compileall | go build | cargo build |
| 测试 | Vitest | `vp test` | `vp test` | pytest | go test -race | cargo test |
| 密钥扫描 | 仓库内脚本 | 仓库内脚本 | 仓库内脚本 | 仓库内脚本 | Go 工具 | Rust 工具 |

具体版本与命令见 `references/stacks/`。

## 分层执行

- pre-commit：格式、lint、类型检查，控制在 15 秒内。
- 提交前或本地：`make check` 全量。
- CI：全量 + 依赖安装校验 + 构建产物检查。
- 发布：CI 全绿是唯一准入条件。

## 证明约束有效

配置完成后必须做负向验证，三类各一次：

1. 注入类型错误 → 类型检查必须失败。
2. 注入 lint 违规 → lint 必须失败。
3. 注入失败测试 → 测试必须失败。

任何一类没被拦住，说明该层是装饰性的，必须修好再进入 G4。

## 产出

`.editorconfig`、各工具配置、`Makefile`、`.githooks/pre-commit`、CI 工作流、`.env.example`、`CODEOWNERS`。

## 完成标准

- 空项目 `make check` 全绿，耗时达标。
- 三类负向验证全部被拦截。
- 命令与输出摘要写入 `docs/harness/evidence.md`。

## 反模式

- 用文档提醒代替 lint 规则。
- CI 太慢，团队习惯性跳过。
- 把历史告警一次性清零，产生巨型 diff。
- 只检查新增文件，却宣称全仓库受控。
