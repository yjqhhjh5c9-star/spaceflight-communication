# ============================================================
# 航天智能通信 - Makefile
# 适用 Git Bash / Linux。Windows 无 make 时用 PowerShell 等价命令
# （见 AGENTS.md「常用命令」一节）
# ============================================================

.PHONY: help install test test-py lint lab clean experiment

help:
	@echo "可用目标："
	@echo "  install     创建/更新 conda 环境 (conda env create/update -f environment.yml)"
	@echo "  test        运行 Python 测试 (pytest tests/ -v)"
	@echo "  test-py     同 test"
	@echo "  lab         启动 Jupyter Lab (jupyter lab notebooks/)"
	@echo "  lint        ruff 代码检查 (sim/ scripts/ tests/)"
	@echo "  clean       清理缓存 (__pycache__, .pytest_cache 等)"
	@echo "  experiment  运行某个实验 (PROJ=01_leo_downlink make experiment)"

install:
	conda env create -f environment.yml 2>/dev/null || conda env update -f environment.yml
	@echo "环境就绪。激活: conda activate spaceflight"

test: test-py

test-py:
	python -m pytest tests/ -v

lab:
	jupyter lab notebooks/

lint:
	python -m ruff check sim/ scripts/ tests/ || echo "ruff 未安装：pip install ruff"

clean:
	@echo "清理 Python 缓存..."
	find . -type d -name __pycache__ -prune -exec rm -rf {} + 2>/dev/null || true
	@echo "清理 Jupyter 缓存..."
	find . -type d -name .ipynb_checkpoints -prune -exec rm -rf {} + 2>/dev/null || true
	@echo "清理 pytest 缓存..."
	rm -rf .pytest_cache htmlcov .coverage coverage.xml 2>/dev/null || true
	@echo "清理完成。"

experiment:
	@test -n "$(PROJ)" || (echo "用法: PROJ=01_leo_downlink make experiment" && exit 1)
	cd projects/$(PROJ) && python run.py
