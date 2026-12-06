PYTHON ?= python3
SKILL := skills/minority-harness-engineering

.DEFAULT_GOAL := help

.PHONY: help check lint publish test e2e e2e-offline

help: ## 列出可用命令
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-14s %s\n", $$1, $$2}'

check: lint publish test ## 仓库自检

lint: ## 检查技能包的可移植性
	$(PYTHON) $(SKILL)/scripts/lint_portability.py

publish: ## 校验技能包可发布
	$(PYTHON) $(SKILL)/scripts/verify_publish.py

test: ## 运行单元测试
	$(PYTHON) -m unittest discover -s tests -v

e2e: ## 生成七套骨架并做正负向验证（需要联网安装依赖）
	$(PYTHON) $(SKILL)/scripts/validate_scaffold.py --stack all --setup --keep

e2e-offline: ## 复用已安装依赖做验证
	$(PYTHON) $(SKILL)/scripts/validate_scaffold.py --stack all --keep --reuse
