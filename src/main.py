from __future__ import annotations

import os
import sys
from pathlib import Path

import hydra
from loguru import logger
from omegaconf import DictConfig, OmegaConf

from src.connections.gcloud import GCPClient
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
    credentials_path = _resolve_credentials_path(settings.google_credentials_file)
    bucket = settings.bucket_name
    prefix = cfg.storage.list_prefix or ""
    datasets = _extract_datasets(cfg)
    logger.info(
        "Starting application in '{}' environment targeting project '{}' and bucket '{}'.",
        settings.env,
        settings.gcp_project,
        bucket,
    )

    logger.debug("Active configuration:\n{}", OmegaConf.to_yaml(cfg))

    try:
        gcp_client = GCPClient(project_id=settings.gcp_project, credentials_path=credentials_path)
        _warm_up_gcp_client(gcp_client, bucket, prefix, datasets)
        _log_bucket_contents(gcp_client, bucket, prefix)
    except Exception as exc:  # noqa: BLE001 - surface setup issues clearly
        logger.warning("Unable to initialize GCP client: {}", exc)


def _warm_up_gcp_client(
    client: GCPClient, bucket: str, prefix: str, datasets: dict[str, str]
) -> None:
    """Log readiness of the GCP client; keep side effects minimal."""
    logger.info("Initialized GCP client for project '{}'.", client.project_id)
    logger.info("Configured default bucket '{}'.", bucket)
    if prefix:
        logger.info("Using object prefix '{}'.", prefix)
    if datasets:
        for name, path in datasets.items():
            logger.info("Dataset '{}' mapped to path '{}'.", name, path)


def _log_bucket_contents(client: GCPClient, bucket: str, prefix: str) -> None:
    """Fetch and print Cloud Storage object names for the configured bucket."""
    logger.info(
        "Listing contents for bucket '{}'{}:",
        bucket,
        f" with prefix '{prefix}'" if prefix else "",
    )
    objects = client.list_blobs(bucket, prefix=prefix or None)
    if not objects:
        logger.info("Bucket is empty.")
        return

    for name in objects:
        logger.info(" - {}", name)


def _resolve_credentials_path(path_value: str | None) -> str | None:
    """Validate and normalize the credentials path, updating env vars when present."""
    if not path_value:
        return None

    credentials_path = Path(path_value).expanduser()
    if not credentials_path.exists():
        logger.warning("Configured credentials file '{}' not found.", credentials_path)
        return None

    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = str(credentials_path)
    logger.debug("Using GOOGLE_APPLICATION_CREDENTIALS={}", credentials_path)
    return str(credentials_path)


def _extract_datasets(cfg: DictConfig) -> dict[str, str]:
    """Return a plain dict of dataset name -> path definitions from config."""
    if "datasets" not in cfg.storage:
        return {}
    data = OmegaConf.to_container(cfg.storage.datasets, resolve=True)
    return {str(key): str(value) for key, value in data.items()}


if __name__ == "__main__":
    main()
