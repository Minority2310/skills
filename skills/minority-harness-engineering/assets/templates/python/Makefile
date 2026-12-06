SHELL := /bin/sh
.DEFAULT_GOAL := help

.PHONY: help setup check check-fast format lint typecheck build test secrets dev clean

help: ## 列出可用命令
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-12s %s\n", $$1, $$2}'

setup: ## 安装依赖并创建虚拟环境
	uv sync --all-groups

check: ## 全量检查（格式、lint、类型、构建、测试、密钥）
	$(MAKE) format
	$(MAKE) lint
	$(MAKE) typecheck
	$(MAKE) build
	$(MAKE) test
	$(MAKE) secrets

check-fast: ## 提交前快速检查
	$(MAKE) format
	$(MAKE) lint
	$(MAKE) typecheck

format: ## 格式检查
	uv run ruff format --check .

lint: ## lint
	uv run ruff check .

typecheck: ## 类型检查
	uv run mypy

build: ## 字节码编译
	uv run python -m compileall -q src

test: ## 单元测试
	uv run pytest

secrets: ## 密钥扫描
	uv run python scripts/check_secrets.py

dev: ## 本地开发
	uv run python -m {{package_name}}.server

clean: ## 清理产物
	rm -rf dist .pytest_cache .mypy_cache .ruff_cache
