# React 适配

## 版本基线

- Node.js 24+
- pnpm 12+
- Vite+ 1.9.0（本地 devDependency）
- React 19.3、TypeScript 5.9

## 工具链

| 用途 | 命令 |
|---|---|
| 开发 | `vp dev` |
| 构建 | `vp build` |
| 预览 | `vp preview` |
| 格式 | `vp fmt --check` |
| lint | `vp lint --deny-warnings` |
| 类型 | `vp check --no-fmt --no-lint` |
| 测试 | `vp test run` |

`vite.config.ts` 中开启 `lint.options.typeAware` 与 `typeCheck`，并在 `test` 块配置 jsdom 与 setup 文件。

## 版本对齐

`pnpm-workspace.yaml` 必须包含：

```yaml
overrides:
  vite@*: npm:@voidzero-dev/vite-plus-core@8.4.0
  vitest@*: 5.1.2
```

直接依赖中的 `vitest` 固定为 5.1.2，与 Vite+ 内置版本一致。

## 目录约定

```text
src/App.tsx        页面与组件
src/App.test.tsx   组件测试
vite.config.ts     构建、lint、测试配置
```

## 部署

`vp build` 产出 `dist/`，由 `nginx-unprivileged` 静态服务，`/healthz` 返回 200，其余路径回退 `index.html`。

## 常见坑

- 使用全局 `vp` 而不声明本地 `vite-plus`，导致版本漂移。
- 忘记 `vite` 别名，插件加载到第二份 Vite，出现身份检查失败。
- 把测试环境留空，Testing Library 在 Node 环境下报 `document is not defined`。
