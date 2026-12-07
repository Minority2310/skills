PYTHON ?= python3
SKILLS := $(wildcard skills/*)

.DEFAULT_GOAL := help

.PHONY: help check lint publish test e2e e2e-offline

help: ## 列出可用命令
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-14s %s\n", $$1, $$2}'

check: lint publish test ## 仓库自检

lint: ## 检查每个技能包的可移植性
	@for skill in $(SKILLS); do \
		if [ -f $$skill/scripts/lint_portability.py ]; then \
			echo "== $$skill =="; \
			$(PYTHON) $$skill/scripts/lint_portability.py || exit 1; \
		fi; \
	done

publish: ## 校验所有技能可发布
	$(PYTHON) scripts/verify_repo.py

test: ## 运行单元测试
	$(PYTHON) -m unittest discover -s tests -v
	@for skill in $(SKILLS); do \
		if [ -d $$skill/tests ]; then \
			echo "== $$skill =="; \
			$(PYTHON) -m unittest discover -s $$skill/tests -v || exit 1; \
		fi; \
	done

e2e: ## 生成七套骨架并做正负向验证（需要联网安装依赖）
	$(PYTHON) skills/minority-harness-engineering/scripts/validate_scaffold.py --stack all --setup --keep

e2e-offline: ## 复用已安装依赖做验证
	$(PYTHON) skills/minority-harness-engineering/scripts/validate_scaffold.py --stack all --keep --reuse
