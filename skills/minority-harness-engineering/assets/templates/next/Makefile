SHELL := /bin/sh
.DEFAULT_GOAL := help

.PHONY: help setup check check-fast format lint typecheck test build secrets dev start

help: ## 列出可用命令
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-12s %s\n", $$1, $$2}'

setup: ## 安装依赖
	pnpm install

check: ## 全量检查
	$(MAKE) format
	$(MAKE) lint
	$(MAKE) typecheck
	$(MAKE) test
	$(MAKE) build
	$(MAKE) secrets

check-fast: ## 提交前快速检查
	$(MAKE) format
	$(MAKE) lint
	$(MAKE) typecheck

format: ## 格式检查
	pnpm format

lint: ## lint（TS/TSX 由 Oxlint 负责）
	pnpm lint

typecheck: ## 类型检查
	pnpm typecheck

test: ## 单元测试
	pnpm test

build: ## 生产构建
	NEXT_TELEMETRY_DISABLED=1 pnpm build

secrets: ## 密钥扫描
	pnpm secrets

dev: ## 本地开发
	pnpm dev

start: ## 启动生产构建
	pnpm start
