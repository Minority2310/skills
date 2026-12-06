# Vue 适配

## 版本基线

- Node.js 24+
- pnpm 12+
- Vite+ 1.9.0
- Vue 3.5、TypeScript 5.9、vue-tsc 3.4

## 工具链分工

| 环节 | 工具 | 原因 |
|---|---|---|
| 开发、构建、预览、测试、格式 | `vp` | Vite+ 原生支持 |
| `.ts` lint | `vp lint` | Oxlint 覆盖 |
| `.vue` lint | ESLint + eslint-plugin-vue | Oxlint 不解析 SFC 脚本块 |
| `.vue` 类型 | `vue-tsc --noEmit` | Vite+ 类型检查不覆盖 SFC |

`make check` 把四者串起来，对外仍是一个命令。

## ESLint 配置

只对 `**/*.vue` 启用，TS 文件交给 Oxlint，避免双重告警：

```js
import pluginVue from 'eslint-plugin-vue';
import tseslint from 'typescript-eslint';
```

`parserOptions.parser` 指向 `tseslint.parser`，并声明 `extraFileExtensions: ['.vue']`。

## 目录约定

```text
src/App.vue        单文件组件
src/App.test.ts    Testing Library 测试
vite.config.ts     构建与测试配置
eslint.config.js   SFC 规则
```

## 部署

与 React 相同：`dist/` 交给 nginx，SPA fallback，`/healthz` 静态返回 200。

## 常见坑

- 以为 `vp check` 会检查 SFC 类型，结果类型错误漏过。
- TypeScript 升到 6.x，typescript-eslint 不支持。
- ESLint 同时检查 `.ts`，与 Oxlint 规则冲突。
