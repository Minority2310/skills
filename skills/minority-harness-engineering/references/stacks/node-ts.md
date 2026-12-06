# Node / TypeScript 适配

## 版本基线

- Node.js 24 LTS 或更高
- pnpm 12 或更高
- TypeScript 5.9 或更高

## 工具与命令

| 用途 | 工具 | 命令 |
|---|---|---|
| 格式 | Prettier | `pnpm format` |
| lint | ESLint + typescript-eslint | `pnpm lint` |
| 类型 | tsc | `pnpm typecheck` |
| 构建 | tsc | `pnpm build` |
| 测试 | Vitest | `pnpm test` |
| 密钥扫描 | 仓库脚本 | `pnpm secrets` |

`pnpm check` 串起以上全部，`make check` 只是别名。

## 目录约定

```text
src/
├── core.ts          # 领域逻辑，无 IO
├── core.test.ts
└── server.ts        # HTTP 入口，只做解析与转发
```

领域逻辑与传输层分离；测试与实现同目录，文件名 `*.test.ts`。

## tsconfig 要点

- `strict: true`、`noUncheckedIndexedAccess: true`、`exactOptionalPropertyTypes: true`
- `module` 与 `moduleResolution` 使用 `NodeNext`
- `verbatimModuleSyntax: true`
- 源码内相对导入写 `.ts` 扩展名，配合 `allowImportingTsExtensions` 与 `rewriteRelativeImportExtensions`，保证原生运行与构建都可用
- 测试文件从构建中排除

## ESLint

- 使用 flat config（`eslint.config.js`）
- 继承 `@eslint/js` recommended 与 `typescript-eslint` recommended
- 开启 `consistent-type-imports`，`no-unused-vars` 允许 `_` 前缀
- `--max-warnings 0`，不允许警告通过

## CI

```yaml
- uses: pnpm/action-setup@v4
  with: { version: 12 }
- uses: actions/setup-node@v4
  with: { node-version: 24, cache: pnpm }
- run: pnpm install
- run: make check
```

首次安装后提交 `pnpm-lock.yaml`，之后 CI 改为 `--frozen-lockfile`。

## 常见坑

- ESM 下相对导入漏写扩展名，构建通过但运行失败。
- 把 `tsc --noEmit` 当成构建，导致产物从未被验证。
- ESLint 未配置 TS 解析器，`.ts` 文件被静默跳过。
- Vitest 默认包含 `node_modules` 下的测试，需显式排除。
