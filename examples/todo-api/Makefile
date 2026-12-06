SHELL := /bin/sh
.DEFAULT_GOAL := help

.PHONY: help setup check check-fast format lint typecheck build test secrets dev clean

help: ## 列出可用命令
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-12s %s\n", $$1, $$2}'

setup: ## 安装依赖
	pnpm install

check: ## 全量检查（格式、lint、类型、构建、测试、密钥）
	pnpm check

check-fast: ## 提交前快速检查
	pnpm check:fast

format: ## 格式检查
	pnpm format

lint: ## lint
	pnpm lint

typecheck: ## 类型检查
	pnpm typecheck

build: ## 构建
	pnpm build

test: ## 单元测试
	pnpm test

secrets: ## 密钥扫描
	pnpm secrets

dev: ## 本地开发
	pnpm dev

clean: ## 清理产物
	rm -rf dist coverage
