"""
YAML → JSON 桥接脚本。

MATLAB 原生支持 JSON (`jsondecode`) 但不支持 YAML。
此脚本作为中间层，由 MATLAB `read_config.m` 调用，
将 YAML 配置文件转为等效 JSON，MATLAB 直接读 JSON。

用法:
    python yaml_bridge.py input.yaml output.json
"""

import json
import sys
from pathlib import Path

import yaml


def main():
    if len(sys.argv) != 3:
        print("用法: python yaml_bridge.py <input.yaml> <output.json>", file=sys.stderr)
        sys.exit(1)

    input_path = Path(sys.argv[1])
    output_path = Path(sys.argv[2])

    if not input_path.exists():
        print(f"错误: 文件不存在 — {input_path}", file=sys.stderr)
        sys.exit(1)

    with open(input_path, encoding="utf-8") as f:
        data = yaml.safe_load(f)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"YAML → JSON: {output_path}")


if __name__ == "__main__":
    main()
