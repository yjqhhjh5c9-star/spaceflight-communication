#!/usr/bin/env python
"""
实验入口脚本模板

用法:
    cd projects/01_xxx/
    python run.py        # 运行实验
    python run.py --plot # 运行并绘图
"""

import argparse
import sys
from pathlib import Path

# 将项目根目录加入路径
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from sim.utils.load_config import load_config


def main():
    parser = argparse.ArgumentParser(description="实验模板")
    parser.add_argument("--config", default="config.yaml", help="配置文件路径")
    parser.add_argument("--plot", action="store_true", help="生成图表")
    args = parser.parse_args()

    config = load_config(Path(__file__).parent / args.config)
    print(f"实验: {config['simulation']['name']}")
    print(f"配置加载成功，共 {len(config)} 个顶层节")

    # TODO: 在此填入实验逻辑
    # 1. 数据生成或加载
    # 2. 仿真计算
    # 3. 结果保存到 results/


if __name__ == "__main__":
    main()
