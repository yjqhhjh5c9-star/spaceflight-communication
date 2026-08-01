"""
YAML 配置加载器。

用法:
    from sim.utils.load_config import load_config
    config = load_config("experiments/configs/my_experiment.yaml")
    print(config["simulation"]["name"])
"""

from pathlib import Path
from typing import Any

import yaml


def load_config(config_path: str | Path) -> dict[str, Any]:
    """加载 YAML 配置文件并返回解析后的字典。

    Args:
        config_path: 配置文件路径（绝对或相对）

    Returns:
        解析后的配置字典

    Raises:
        FileNotFoundError: 文件不存在
        yaml.YAMLError: YAML 语法错误
        ValueError: Schema 验证失败
    """
    config_path = Path(config_path)
    if not config_path.exists():
        raise FileNotFoundError(f"配置文件不存在: {config_path}")

    with open(config_path, encoding="utf-8") as f:
        config = yaml.safe_load(f)

    if config is None:
        raise ValueError(f"配置文件为空: {config_path}")

    _validate(config, config_path)
    return config


def _validate(config: dict[str, Any], path: Path) -> None:
    """简单 schema 验证。

    只检查唯一硬性必选字段 `simulation.name`，其余节按实验类型选用，
    不阻止扩展。链路预算、信道等节由实验代码按需读取。
    """
    if not isinstance(config, dict):
        raise ValueError(f"配置根节点必须是映射 (dict)，实际是 {type(config).__name__}: {path}")

    sim = config.get("simulation")
    if not isinstance(sim, dict) or not sim.get("name"):
        raise ValueError(f"'simulation' 节必须存在且包含非空 'name' 字段: {path}")
