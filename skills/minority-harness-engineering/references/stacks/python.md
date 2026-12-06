# Python 适配

## 版本基线

- Python 3.12 或更高
- uv 作为包管理器与虚拟环境管理
- ruff、mypy、pytest

## 工具与命令

| 用途 | 工具 | 命令 |
|---|---|---|
| 格式 | ruff format | `uv run ruff format --check .` |
| lint | ruff check | `uv run ruff check .` |
| 类型 | mypy | `uv run mypy` |
| 构建 | compileall | `uv run python -m compileall -q src` |
| 测试 | pytest | `uv run pytest` |
| 密钥扫描 | 仓库脚本 | `uv run python scripts/check_secrets.py` |

`make check` 串起以上全部。首次运行前执行 `make setup`（`uv sync`）。

## 目录约定

```text
src/<package>/
├── __init__.py
├── core.py          # 领域逻辑，无 IO
└── server.py        # HTTP 入口
tests/
└── test_core.py
```

使用 src 布局，避免测试时误导入仓库根目录。

## 配置要点

- `requires-python = ">=3.12"`
- ruff：`line-length = 100`，`select = ["E","F","I","UP","B","SIM","RUF"]`
- mypy：`strict = true`，`files = ["src"]`
- 依赖分组：运行时依赖在 `[project]`，开发工具在 `[dependency-groups]`
- 提交 `uv.lock`，CI 使用 `uv sync --frozen`

## CI

```yaml
- uses: astral-sh/setup-uv@v5
- run: uv sync --all-groups
- run: make check
```

## 常见坑

- 不用虚拟环境，污染系统 Python。
- mypy 只检查部分目录，实际等于没开。
- ruff 与格式化工具冲突，产生来回改动。
- 测试依赖仓库根目录的隐式导入路径。
