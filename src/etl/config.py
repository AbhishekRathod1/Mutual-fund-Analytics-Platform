from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass(frozen=True)
class PipelinePaths:
    raw_dir: Path
    processed_dir: Path
    db_path: Path
    config_path: Path


def load_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as file:
        return yaml.safe_load(file) or {}


def default_paths(
    raw_dir: str | Path = "data/raw",
    processed_dir: str | Path = "data/processed",
    db_path: str | Path = "db/bluestock_mf.db",
    config_path: str | Path = "config/sources.yaml",
) -> PipelinePaths:
    return PipelinePaths(
        raw_dir=Path(raw_dir),
        processed_dir=Path(processed_dir),
        db_path=Path(db_path),
        config_path=Path(config_path),
    )
