# 技术栈选型

> 项目：Todo API
> 阶段：G1
> 状态：已确认

## 硬约束

- 合规与数据驻留：无
- 部署形态：容器
- 团队经验：TypeScript 为主
- 许可限制：仅使用 MIT / Apache-2.0 依赖

## 候选对比

| 维度 | 权重 | TypeScript + Node | Python + FastAPI |
|---|---|---|---|
| 团队熟悉度 | 30% | 5 | 3 |
| 生态成熟度 | 20% | 5 | 5 |
| 类型安全 | 15% | 5 | 4 |
| 部署复杂度 | 15% | 4 | 4 |
| 性能与资源 | 10% | 4 | 4 |
| 许可与维护 | 10% | 5 | 5 |
| **加权总分** | 100% | 4.75 | 4.00 |

## 结论

- 语言：TypeScript
- 运行时版本：Node.js 24
- 框架：Node 内置 http
- 包管理器：pnpm 12
- 测试框架：Vitest
- 项目管理工具：仓库内 docs/

## 版本矩阵

| 组件 | 版本 | 锁定方式 | 升级策略 |
|---|---|---|---|
| Node.js | 24 | `.nvmrc` / CI | 跟随 LTS |
| pnpm | 12 | `pnpm-workspace.yaml` | 每季度评估 |
| TypeScript | 5.9 | `package.json` | 跟随 minor |

## 被否决方案

| 候选 | 否决理由 |
|---|---|
| Python + FastAPI | 团队 TypeScript 经验更长，示例只需一个运行时 |
| Go | 开发速度不如 TypeScript，示例规模不足以体现优势 |

## 确认记录

| 日期 | 确认人 | 结论 |
|---|---|---|
| 2026-12-06 | 项目负责人 | 确认 TypeScript + Node |
