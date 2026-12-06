---
name: minority-harness-engineering
description: Guide a new software project from requirements through stack selection, architecture and API design, deterministic checks, tiered verification, and deployment. Use only when starting a greenfield project; do not use for existing codebases, forks, or incremental feature work.
---

# 新项目引导

本文件是唯一入口，只依赖两件事：读取文件、执行命令。任何具备这两种能力的智能体都可以使用。

## 适用范围

- 仅用于**从零开始**的新项目。
- 不用于存量项目改造、上游二开、单点功能开发。遇到这些场景，直接说明本流程不适用并停止。

## 调用方式

- 项目安装：在目标项目根目录运行
  `npx skills add Minority2310/harness-engineering@minority-harness-engineering -y`。
- 指定或全局安装：追加 `-a` 选择智能体，追加 `-g` 安装到用户目录。
- 一次性使用：`npx skills use Minority2310/harness-engineering@minority-harness-engineering`。
- 离线或锁定版本：在本仓库运行 `sh install.sh --project <目标目录> --agents all`。
- 更新与移除：`npx skills update`、`npx skills remove minority-harness-engineering`。

## 开始动作

加载本技能后，第一步只做一件事：读取 `references/01-intake.md`，按其中的问题清单收集需求。
在 G0 得到用户答复前，不选技术栈、不创建工程、不写业务代码。G0 完成后按路由表逐阶段推进。

## 六阶段与五道门禁

按顺序推进，不得跳步。G0、G1、G2 是硬门禁：必须停下向用户提问或确认，得到答复后才继续。

| 阶段 | 产出 | 门禁 |
|---|---|---|
| G0 需求画像 | `docs/00-intake.md` | 用户确认需求与约束 |
| G1 技术栈 | `docs/01-stack.md`、`docs/adr/0001-stack.md` | 用户确认选型 |
| G2 架构与 API | `docs/02-architecture.md`、`docs/03-api.md` | API 契约冻结并通过校验 |
| G3 确定性检查 | `Makefile`、lint/类型/测试/CI 配置 | 空项目 `make check` 全绿，注入错误能被拦截 |
| G4 分级验证 | `docs/04-verification.md` | 验证矩阵每行有实现且通过 |
| G5 部署 | `docs/05-deployment.md`、Dockerfile、compose、流水线 | 本地一键启动、预发部署、回滚各演练一次 |

## 路由

- 刚接到新项目：读 `references/01-intake.md`。
- 需要选语言、框架、包管理器：读 `references/02-stack-selection.md`，再读对应的 `references/stacks/*.md`。
- 需要定模块边界或 API 契约：读 `references/03-architecture-api.md`。
- 需要配置检查与 CI：读 `references/04-deterministic-checks.md`。
- 需要决定测试与验证层级：读 `references/05-verification.md`。
- 需要开发或生产部署方案：读 `references/06-deployment.md`。
- 需要生成骨架：运行
  `python3 scripts/scaffold.py --stack <node-ts|python|go|rust|react|vue|next> --name <项目名> --dir <目录>`，
  然后按阶段补齐文档。脚手架只覆盖 G3 与 G5 的一部分，不替代 G0–G2 的判断。
- 需要校验脚手架：运行 `python3 scripts/validate_scaffold.py --stack all`。

## 前端工具链边界

前端统一用 Vite+，但并非所有环节都由它承担：

- React：开发、构建、测试、格式、lint、类型全部走 `vp`。
- Vue：`vp` 负责开发、构建、测试、格式与 TS lint；SFC 的 lint 与类型分别由 ESLint 和 `vue-tsc` 补齐。
- Next：`vp` 负责依赖、格式、lint 与测试；开发、构建、启动仍用 `next`，类型用 `tsc`。

对外只暴露 `make check`，不要因为底层工具不同而给调用方增加分支。

## 硬性规则

1. G0 没答完，不讨论技术栈；G1 没确认，不创建工程；G2 契约没冻结，不写业务代码。
2. 每个阶段把执行过的命令和关键输出写入 `docs/harness/evidence.md`。口头"已完成"不算证据。
3. 用户跳过的门禁写入 `docs/harness/decisions.md`，标注已接受风险与影响。
4. 发现前置假设错误时退回上一阶段，不在后面打补丁。
5. 选型与架构给一到两个候选和明确理由，不做无边界的方案罗列。
6. 不自动创建云资源、不写入真实密钥、不执行远程部署；只生成配置和人工步骤。
7. 分级验证：普通 CRUD 不强上形式化方法；并发、资金、权限类不变量不允许只做人工确认。

## 显式触发

支持 `$` 前缀的环境输入 `$minority-harness-engineering`；支持斜杠命令的环境输入
`/minority-harness-engineering`；其余环境用自然语言说明"用 minority-harness-engineering 流程创建项目"。

## 完成定义

一个阶段只有在产出文件存在、校验命令通过、证据已记录时才结束。整体完成的标准是：`make check` 全绿、验证矩阵全绿、部署与回滚各演练一次。
