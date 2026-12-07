# Handoff

## 本次更新：版本统一为 1.0

- `manifest.json`、`.claude-plugin/plugin.json`、示例 `scaffold.json` 的版本统一改为 `1.0`。
- `scaffold.py` 不再硬编码版本，生成项目时从技能 `manifest.json` 读取版本写入
  `.harness/scaffold.json`，测试改为与 manifest 对比，消除双真相源。
- `verify_repo.py` 的版本格式放宽为两段或三段（`1.0` / `1.0.0` 均合法）。
- 本地旧 tag `v2.0.0` 已删除（从未推送），新 tag `v1.0` 打在版本变更提交上并随 `main` 推送。
- `make check` 全绿（发布校验 1 skill，仓库 9 测试 + 技能 40 测试）。

---

## 本次更新：改造为个人多技能仓库

仓库已由单技能仓库改造为个人多技能仓库，GitHub 仓库同步改名：
`Minority2310/harness-engineering` → **`Minority2310/skills`**（旧 URL 自动重定向）。
本地工作目录同步改名：`studio/study/harness-engineering` → `studio/study/custom-skills`
（`~/.codex/config.toml` 的项目信任条目已迁移到新路径）。

### 结构变化

- 技能专属文件全部下沉到 `skills/minority-harness-engineering/`：
  `install.sh`、`adapters/`、`examples/`、6 个技能测试文件；新增技能自身 `README.md`。
- `install.sh` 的技能源改为脚本所在目录（`SOURCE="$SCRIPT_DIR"`），可随技能包独立分发。
- 发布校验通用化：`scripts/verify_repo.py`（原技能内 `verify_publish.py` 上移），
  遍历 `skills/*/SKILL.md`，校验命名唯一、frontmatter、链接、可移植性、插件清单覆盖所有技能。
- `Makefile` 用 `$(wildcard skills/*)` 遍历：逐技能 lint，逐技能测试 + 仓库测试。
- `lint_portability.py` 跳过 `tests/`（测试夹具允许出现平台名）。
- 根 `README.md` 重写为技能索引 + 三通道安装 + 新增技能五步流程；harness 细节移入技能 README。
- 根 `AGENTS.md` 更新为仓库级规则（自包含、同步插件清单与索引）。
- 全部安装命令引用改为 `Minority2310/skills`；`.claude-plugin/plugin.json` 的
  homepage/repository 同步。git remote 已指向新地址。

### 验证结果

- `make check`：可移植性通过、发布校验通过（1 skill）、仓库 9 测试 + 技能 40 测试全绿。
- `verify_repo.py` 新增负向测试：重名技能、插件未收录技能、非法版本均被拦截；
  正向测试：第二个技能被正确接受（2 skill(s)）。
- 双技能端到端演练（临时副本加入 `demo-second-skill`，未入库）：
  - `make check`：发布校验报 `2 skill(s)`，全部测试通过。
  - `npx skills add . -l`：发现 2 个技能。
  - `claude plugin validate .` 通过；Codex 本地市场 add/install 成功，
    插件缓存内两个技能目录齐全；演练安装与临时副本均已清理。
- 远程验证：`npx skills add Minority2310/skills -l` 克隆新仓库名成功并发现技能
  （远端仍是旧单技能布局，本次改造提交推送后即为多技能结构）。
- 推送前复核：`make check` 全绿（发布校验 1 skill，仓库 9 测试 + 技能 40 测试），
  本次改造已提交并推送到 `origin/main`。

### 新增技能流程（写入根 README）

1. `skills/<name>/SKILL.md`（frontmatter 仅 name + description，name = 目录名）。
2. 技能自包含，正文平台无关。
3. 加入 `.claude-plugin/plugin.json` 的 `skills` 数组。
4. 根 README 索引表登记。
5. `make check` 全绿后提交推送。

---

## 本次更新：技能远程仓库（插件市场）

参考 `mattpocock/skills` 的做法，把本仓库升级为可被通用智能体调用的技能远程仓库：

- 新增 `.claude-plugin/marketplace.json`（市场名 `minority`）与 `.claude-plugin/plugin.json`
  （插件名 `minority-harness-engineering`，版本与技能 `manifest.json` 保持同步，现为 1.0）。
  Claude Code、Codex、GitHub Copilot 共用这份清单。
- `verify_publish.py` 新增 `check_plugin_manifests`：校验插件名、版本一致性、技能路径、
  市场 source 可达性；配套新增 2 个负向测试（版本漂移、source 不可达），共 47 个测试。
- README 增补插件市场安装与发布流程说明。

### 三条调用通道（均已实测）

| 通道 | 命令 | 更新方式 | 验证结果 |
|---|---|---|---|
| skills CLI（任意智能体） | `npx skills add Minority2310/skills@minority-harness-engineering` | `npx skills update` | 远程仓库克隆并发现技能，通过 |
| Codex 插件 | `codex plugin marketplace add Minority2310/skills` + `codex plugin add minority-harness-engineering@minority` | 启动时自动 | 本地源 add/install 通过，SKILL.md 随插件落地；已清理测试安装 |
| Claude Code 插件 | `claude plugin marketplace add Minority2310/skills` + `claude plugin install minority-harness-engineering@minority` | 自动 | `claude plugin validate .` 通过；本地源 add/install 通过；已清理测试安装 |

其他智能体（Cursor、Gemini、通用）走 `npx skills add ... -a <agent>` 或离线 `install.sh`，
无需插件清单。仓库布局约定：每个技能一个 `skills/<name>/SKILL.md` 目录，frontmatter 仅
`name` + `description`；`skills/` 内保持平台无关（`lint_portability.py` 强制）。

### 发布注意

- `.claude-plugin/` 已随本次多技能改造提交推送，插件通道可远程使用。
- 版本统一为 1.0 后，tag `v1.0` 已随 `main` 推送到远端（旧本地 tag `v2.0.0` 已删除）。
- 升版本需同步 `manifest.json` 与 `.claude-plugin/plugin.json`，`make check` 会拦截漂移。
- `npx skills` 与插件市场二选一，同时装会得到两份技能。
- skills.sh 徽章/索引是提交到其站点后的可选展示，不影响安装。

---

## 交付内容

- `skills/minority-harness-engineering/`：跨智能体技能包，六个阶段、五道门禁、六份阶段参考、七份技术栈说明。
- `skills/minority-harness-engineering/scripts/`：`scaffold.py`（生成骨架）、`validate_scaffold.py`（七栈正负向验证）、`lint_portability.py`（可移植性检查）；发布校验上移为仓库级 `scripts/verify_repo.py`。
- `skills/minority-harness-engineering/adapters/` + `install.sh`：把技能装入目标项目，并写入 `AGENTS.md`、`GEMINI.md`、`.claude/skills`、`.cursor/rules` 指针；支持 `--dry-run` 与 `--uninstall`。
- 测试：仓库级 `tests/` 9 个 + 技能级 `skills/minority-harness-engineering/tests/` 40 个单元测试，覆盖七栈生成、安装幂等、卸载、可移植性、发布校验、清单与模板。
- `examples/todo-api/`：按六阶段补齐文档的自举示例。
- `LICENSE`、`.github/workflows/ci.yml`：MIT 许可证与 push/PR 自动检查。

## 验证结果

- `make check`：可移植性检查、发布校验通过，44 个测试全部通过。
- 全栈 e2e（`--stack all --setup`）：7 个栈全部通过正向检查。
  - Node 4.8s、Python 4.9s、Go 12.9s、Rust 20.2s、React 6.2s、Vue 6.4s、Next 9.1s。
- 负向验证：每个栈的类型/格式、lint、测试注入均被拦截；Vue 额外验证 SFC 类型错误被 vue-tsc 拦截。
- 运行期：Go、Rust、Next 启动后 `/healthz` 返回 200；五个新栈的 compose 配置校验通过。
- React / Vue 的容器级健康检查未执行：本机 Docker daemon 未运行；`/healthz` 由 nginx 配置提供，已通过 `docker compose config`。
- 安装：四个适配器生成正确，重复安装字节一致，卸载后目录恢复，且保留用户原有 `AGENTS.md` 内容。
- `npx skills add . -l`：只发现 `minority-harness-engineering` 一个技能。
- `npx skills add <repo> --skill minority-harness-engineering -a codex claude-code cursor`：
  在临时项目生成 `.agents/skills/minority-harness-engineering`、Claude Code 链接与 `skills-lock.json`。
- `npx skills update`：本地源未发现可更新项，锁文件不变。
- `npx skills remove`：技能目录被移除，CLI 保留空的 `skills-lock.json` 与 `.agents/skills/` 目录。
- 冷启动：独立模型仅读取 `SKILL.md`，正确复述六阶段与三道硬门禁，并拒绝跳过契约冻结。
- Git：本地已提交并打标签（初版为 `v2.0.0`，后统一为 `v1.0`）。

## 使用方式

```bash
npx skills add Minority2310/skills@minority-harness-engineering -y
sh install.sh --project /path/to/project --agents all
python3 skills/minority-harness-engineering/scripts/scaffold.py --stack node-ts --name "My App" --dir ./my-app
```

生成项目后执行 `make setup && make check`。`--stack` 可选
`node-ts|python|go|rust|react|vue|next`。

## 已知限制

- 技能脚本兼容 Python 3.9+；生成的 Python 项目要求 3.12+。
- 前端依赖 pnpm 12；`vite-plus` 固定 1.9.0，`vite` 别名与 `vitest` 版本必须同步升级。
- Vue 的 SFC lint 与类型由 ESLint、vue-tsc 承担，Vite+ 不覆盖。
- Next 构建会重写 `tsconfig.json`，因此该文件不参与 Oxfmt 检查。
- `make e2e` 需要联网安装依赖；之后可用 `make e2e-offline` 复用系统临时目录中的夹具。
- 运行期健康检查需要绑定端口，沙箱内会被拒绝，需在普通环境执行。
- GitHub 发布需要先完成 `gh auth login`；仓库创建与 tag 推送不在自动流程内。
- `npx skills remove` 不会删除空的 `skills-lock.json`，需要时手动清理。
- 不自动创建云资源、不写入真实密钥、不执行远程部署。

## 建议的下一步

1. 给 `validate_scaffold.py` 增加可选的运行时冒烟测试（启动服务并请求 `/healthz`）。
2. 生成时写入锁文件，使 CI 可直接使用 `--frozen-lockfile` / `--frozen`。
3. 下次升版本时同步 `manifest.json` 与 `.claude-plugin/plugin.json`，并把新 tag 推送到远端。
