SHELL := /bin/sh
.DEFAULT_GOAL := help

CARGO ?= cargo

.PHONY: help setup check check-fast format lint typecheck build test secrets dev

help: ## 列出可用命令
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-12s %s\n", $$1, $$2}'

setup: ## 拉取依赖
	$(CARGO) fetch

check: ## 全量检查
	$(MAKE) format
	$(MAKE) lint
	$(MAKE) test
	$(MAKE) build
	$(MAKE) secrets

check-fast: ## 提交前快速检查
	$(MAKE) format
	$(MAKE) lint
	$(MAKE) test

format: ## 格式检查
	$(CARGO) fmt --check

lint: ## clippy（含格式）
	$(CARGO) fmt --check
	$(CARGO) clippy --all-targets -- -D warnings

typecheck: ## 编译检查
	$(CARGO) check --all-targets

build: ## release 构建
	$(CARGO) build --release

test: ## 测试
	$(CARGO) test

secrets: ## 密钥扫描
	$(CARGO) run --quiet --bin secretscan

dev: ## 本地运行
	$(CARGO) run
