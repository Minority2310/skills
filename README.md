# Harness Engineering

一套与运行环境无关的新项目引导流程，外加可运行的脚手架。

## 结构

```text
skills/minority-harness-engineering/  技能正文：六个阶段、五道门禁、参考文档、模板
adapters/                            各智能体的指针文件
install.sh                           把技能安装到目标项目并写入指针
tests/                               单元测试
```

## 安装

```bash
npx skills add Minority2310/harness-engineering@minority-harness-engineering -y
```

只安装到指定智能体：

```bash
npx skills add Minority2310/harness-engineering@minority-harness-engineering -a codex claude-code cursor -y
```

其他常用命令：

```bash
npx skills use Minority2310/harness-engineering@minority-harness-engineering
npx skills update
npx skills remove minority-harness-engineering
```

离线或锁定版本时使用仓库内安装脚本：

```bash
sh install.sh --project /path/to/project --agents all
```

通过 `npx skills` 安装后，目标项目会得到 `.agents/skills/minority-harness-engineering/`
与 `skills-lock.json`；指定 Claude Code 时还会创建 `.claude/skills/minority-harness-engineering` 链接。

通过离线脚本安装后，目标项目会得到：

- `.harness/skills/minority-harness-engineering/`：完整技能包
- `AGENTS.md` / `GEMINI.md`：追加的引导块
- `.claude/skills/minority-harness-engineering/SKILL.md`、`.cursor/rules/minority-harness-engineering.mdc`：指针

卸载：

```bash
sh install.sh --project /path/to/project --uninstall
```

显式触发：支持 `$` 前缀的环境输入 `$minority-harness-engineering`；支持斜杠命令的环境输入
`/minority-harness-engineering`；其他智能体用自然语言要求使用该流程即可。

## 生成项目骨架

```bash
python3 skills/minority-harness-engineering/scripts/scaffold.py \
  --stack node-ts \
  --name "My App" \
  --dir ./my-app
```

支持 7 个技术栈：

| 栈 | 说明 |
|---|---|
| `node-ts` | Node 24 + TypeScript 后端服务 |
| `python` | Python 3.12 + uv + ruff + mypy + pytest |
| `go` | Go 1.26 标准库 HTTP 服务 |
| `rust` | Rust 1.95 + Axum + Tokio |
| `react` | React 19 + Vite+ 单页应用 |
| `vue` | Vue 3.5 + Vite+，SFC 由 ESLint 与 vue-tsc 补齐 |
| `next` | Next.js 16 App Router，Vite+ 负责依赖与静态检查 |

生成后进入目录执行 `make setup && make check`。

## 前端工具链

- React：开发、构建、测试、格式、lint、类型全部走 `vp`。
- Vue：`vp` 负责开发、构建、测试与格式；SFC 的 lint 与类型由 ESLint、vue-tsc 补齐。
- Next：`vp` 负责依赖、格式、lint、测试；开发、构建、启动仍由 `next` 负责。

三者对外都只暴露 `make check`。

## 验证

```bash
make check     # 可移植性 + 发布校验 + 单元测试
make e2e       # 真实安装依赖，验证正向与三类负向注入
```

## 流程摘要

| 阶段 | 产出 | 门禁 |
|---|---|---|
| G0 需求画像 | `docs/00-intake.md` | 用户确认 |
| G1 技术栈 | `docs/01-stack.md`、ADR | 用户确认 |
| G2 架构与 API | `docs/02-architecture.md`、`docs/03-api.md` | 契约冻结 |
| G3 确定性检查 | `make check`、CI | 全绿且能拦截注入错误 |
| G4 分级验证 | `docs/04-verification.md` | 矩阵全绿 |
| G5 部署 | `docs/05-deployment.md`、Dockerfile、compose | 部署与回滚演练 |

## 边界

- 仅适用于从零开始的新项目。
- 不自动创建云资源、不写入真实密钥、不执行远程部署。
