# Next.js 适配

## 版本基线

- Node.js 24+
- pnpm 12+
- Next.js 16.5（App Router）
- React 19.3、TypeScript 5.9
- Vite+ 1.9.0

## 边界

| 环节 | 工具 |
|---|---|
| 依赖安装 | `vp install` 或 `pnpm install` |
| 格式、lint、测试 | `vp fmt` / `vp lint` / `vp test` |
| 开发、构建、启动 | `next dev` / `next build` / `next start` |
| 类型 | `tsc --noEmit` |

Next 使用自己的打包器，**不要**尝试用 `vp dev` 或 `vp build` 替代。

## 配置要点

- `next.config.ts` 设置 `output: 'standalone'`，供容器部署。
- 不引入 `vite.config.ts`；Vite+ 只使用默认的格式与 lint 行为。
- `tsconfig.json` 排除 `**/*.test.ts(x)` 与 `vitest.config.ts`，避免 Next 构建检查测试文件。
- 使用独立的 `vitest.config.ts` 配置 jsdom 与 setup。
- `.oxlintrc.json` 忽略 `.next/**`。

## 目录约定

```text
app/layout.tsx
app/page.tsx
app/task-list.tsx        客户端组件
app/task-list.test.tsx   组件测试
app/healthz/route.ts     健康检查
```

## 部署

多阶段镜像：安装依赖 → `next build` → 复制 `.next/standalone`、`.next/static` 与 `public`，以非 root 用户运行 `node server.js`。

## 常见坑

- 用 `vp build` 构建 Next 项目，得到错误的 Vite 产物。
- 忘记 `standalone`，运行镜像缺少 `server.js`。
- 把测试文件纳入 Next 的 tsconfig，构建时因测试类型失败。
