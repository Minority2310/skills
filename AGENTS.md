# AGENTS.md

## 项目

本仓库是个人跨智能体技能仓库（`Minority2310/skills`）：每个技能自包含于 `skills/<name>/`，
通过 `npx skills` 或插件市场（`.claude-plugin/`）供通用智能体安装调用。技能索引见 `README.md`。

## 检查

- `make check`：逐技能可移植性检查 + 仓库发布校验（`scripts/verify_repo.py`）+ 全部单元测试。
- `make e2e`：harness 技能真实生成七套骨架并做正负向验证，需要联网安装依赖。

## 规则

- `skills/` 下不得出现平台专有名词、平台目录或绝对路径；由 `lint_portability.py` 强制。
- 技能包自包含：参考文档、脚本、适配器、测试都放在各自技能目录内，不依赖仓库根。
- 新增技能须同步 `.claude-plugin/plugin.json` 的 `skills` 数组与根 README 索引表。
- 适配器只做指针，不复制流程正文，避免双真相源。
- 文档统一中文、UTF-8；`manifest.json` 与脚本标识符用英文。
- 不自动创建云资源、不写入真实密钥、不执行远程部署。

## 语言

所有回复使用中文。
