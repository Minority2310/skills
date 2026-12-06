# Handoff

## 交付内容

- `skills/minority-harness-engineering/`：跨智能体技能包，六个阶段、五道门禁、六份阶段参考、七份技术栈说明。
- `skills/minority-harness-engineering/scripts/`：`scaffold.py`（生成骨架）、`validate_scaffold.py`（七栈正负向验证）、`lint_portability.py`（可移植性检查）、`verify_publish.py`（发布校验）。
- `adapters/` + `install.sh`：把技能装入目标项目，并写入 `AGENTS.md`、`GEMINI.md`、`.claude/skills`、`.cursor/rules` 指针；支持 `--dry-run` 与 `--uninstall`。
- `tests/`：44 个单元测试，覆盖七栈生成、安装幂等、卸载、可移植性、发布校验、清单与模板。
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
- Git：本地已提交并打标签 `v2.0.0`。

## 使用方式

```bash
npx skills add Minority2310/harness-engineering@minority-harness-engineering -y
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
- 当前 `gh` token 已失效，远端仓库与 `npx` 远程安装尚未验证。
- `npx skills remove` 不会删除空的 `skills-lock.json`，需要时手动清理。
- 不自动创建云资源、不写入真实密钥、不执行远程部署。

## 建议的下一步

1. 在 GitHub 创建 `Minority2310/harness-engineering` 并推送 `v2.0.0`。
2. 给 `validate_scaffold.py` 增加可选的运行时冒烟测试（启动服务并请求 `/healthz`）。
3. 生成时写入锁文件，使 CI 可直接使用 `--frozen-lockfile` / `--frozen`。
