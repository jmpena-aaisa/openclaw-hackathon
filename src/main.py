from __future__ import annotations

import sys

import hydra
from loguru import logger
from omegaconf import DictConfig, OmegaConf

from src.settings import get_settings


def configure_logger() -> None:
    """Configure loguru formatting for consistent CLI output."""
    logger.remove()
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level}</level> | {message}",
    )


@hydra.main(config_path="config", config_name="default", version_base=None)
def main(cfg: DictConfig) -> None:
    configure_logger()

    settings = get_settings()
    datasets = _extract_datasets(cfg)
    logger.info(
        "Starting '{}' in '{}' environment.",
        settings.app_name,
        settings.env,
    )
    logger.debug("Active configuration:\n{}", OmegaConf.to_yaml(cfg))
    _log_dataset_mappings(datasets)


def _log_dataset_mappings(datasets: dict[str, str]) -> None:
    """Print dataset aliases configured through Hydra."""
    if not datasets:
        logger.info("No datasets configured under `storage.datasets`.")
        return
    for name, path in datasets.items():
        logger.info("Dataset '{}' mapped to '{}'.", name, path)


def _extract_datasets(cfg: DictConfig) -> dict[str, str]:
    """Return a plain dict of dataset name -> path definitions from config."""
    if "datasets" not in cfg.storage:
        return {}
    raw = OmegaConf.to_container(cfg.storage.datasets, resolve=True)
    if not isinstance(raw, dict):
        return {}
    return {str(key): str(value) for key, value in raw.items()}


if __name__ == "__main__":
    main()
