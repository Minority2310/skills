SHELL := /bin/sh
.DEFAULT_GOAL := help

GO ?= go

.PHONY: help setup check check-fast format lint typecheck build test secrets dev

help: ## 列出可用命令
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-12s %s\n", $$1, $$2}'

setup: ## 下载依赖
	$(GO) mod download

check: ## 全量检查
	$(MAKE) format
	$(MAKE) lint
	$(MAKE) build
	$(MAKE) test
	$(MAKE) secrets

check-fast: ## 提交前快速检查
	$(MAKE) format
	$(MAKE) lint
	$(MAKE) test

format: ## 格式检查
	@out="$$(gofmt -l .)"; if [ -n "$$out" ]; then echo "$$out"; exit 1; fi

lint: ## go vet
	$(GO) vet ./...

typecheck: ## 编译检查
	$(GO) build ./...

build: ## 编译
	$(GO) build ./...

test: ## 竞态测试
	$(GO) test ./... -race

secrets: ## 密钥扫描
	$(GO) run ./tools/secretscan

dev: ## 本地运行
	$(GO) run ./cmd/server
