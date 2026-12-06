FROM node:24-slim AS build

WORKDIR /app
RUN npm install -g pnpm@12
COPY package.json pnpm-workspace.yaml ./
RUN pnpm install
COPY . .
RUN pnpm build && pnpm prune --prod

FROM node:24-slim

ENV NODE_ENV=production
ENV PORT=3000
WORKDIR /app
COPY --from=build /app/node_modules ./node_modules
COPY --from=build /app/dist ./dist
COPY --from=build /app/package.json ./
USER node
EXPOSE 3000
CMD ["node", "dist/server.js"]
