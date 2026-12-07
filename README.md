# Skills

个人跨智能体技能仓库：每个技能自包含于 `skills/<name>/`，任何具备读文件与执行命令能力的智能体都可以使用。

## 技能索引

| 技能 | 说明 |
|---|---|
| [minority-harness-engineering](skills/minority-harness-engineering/README.md) | 新项目引导：六个阶段、五道门禁，附七栈可运行脚手架 |

## 结构

```text
skills/<name>/       自包含技能包：SKILL.md 入口 + 参考文档 + 脚本 + 自己的测试
scripts/             仓库级发布校验（遍历所有技能）
tests/               仓库级测试
.claude-plugin/      插件市场清单（Claude Code / Codex / Copilot 共用）
```

## 安装

三条通道，按智能体选择其一（`npx skills` 与插件市场二选一，同时装会得到两份技能）：

```bash
# 任意智能体（skills CLI，手动 npx skills update 更新）
npx skills add Minority2310/skills@minority-harness-engineering -y
npx skills add Minority2310/skills@minority-harness-engineering -a codex claude-code cursor -y

# Claude Code 插件（自动更新）
claude plugin marketplace add Minority2310/skills
claude plugin install minority-harness-engineering@minority

# Codex 插件（启动时自动更新）
codex plugin marketplace add Minority2310/skills
codex plugin add minority-harness-engineering@minority
```

其他常用命令：`npx skills use Minority2310/skills@minority-harness-engineering`（一次性）、
`npx skills update`、`npx skills remove minority-harness-engineering`。
离线安装脚本随技能包提供，见各技能 README。

## 新增技能

1. 创建 `skills/<name>/SKILL.md`，frontmatter 仅 `name` + `description`，`name` 与目录名一致。
2. 技能包自包含：参考文档、脚本、测试都放在技能目录内，正文不出现平台专有名词与绝对路径。
3. 把路径加入 `.claude-plugin/plugin.json` 的 `skills` 数组。
4. 在本 README 的技能索引表中登记。
5. `make check` 全绿后提交；`scripts/verify_repo.py` 会校验命名、链接、可移植性与插件清单一致性。

## 验证

```bash
make check     # 逐技能可移植性 + 仓库发布校验 + 全部单元测试
make e2e       # harness 七栈骨架正负向验证（需要联网安装依赖）
```

## 发布

推送 `main` 即发布：`npx skills` 拉取默认分支，插件通道按 `.claude-plugin/plugin.json`
的 `version` 判断更新。升级插件版本时更新该文件并打 tag；技能自身的版本记录在各自的
`manifest.json`（如有）。
