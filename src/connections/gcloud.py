from __future__ import annotations

from pathlib import Path

from google.cloud import storage
from google.oauth2 import service_account
from loguru import logger


class GCPClient:
    """Wrapper around common GCP clients used by the project."""

    def __init__(self, project_id: str, credentials_path: str | None = None) -> None:
        self.project_id = project_id
        self.credentials_path = Path(credentials_path) if credentials_path else None

        if self.credentials_path and not self.credentials_path.exists():
            logger.warning(
                "GCP credentials file '{}' does not exist; default credentials will be attempted.",
                self.credentials_path,
            )
            self.credentials_path = None

        if self.credentials_path:
            logger.debug(
                "Initializing GCP Storage client for project {} using credentials at {}",
                project_id,
                self.credentials_path,
            )
            credentials = service_account.Credentials.from_service_account_file(
                str(self.credentials_path)
            )
            self.storage = storage.Client(project=project_id, credentials=credentials)
        else:
            logger.debug(
                "Initializing GCP Storage client for project {} using application default credentials",
                project_id,
            )
            self.storage = storage.Client(project=project_id)

    def upload_to_bucket(self, bucket: str, filename: str, data: bytes) -> str:
        """Upload a binary payload to Cloud Storage."""
        bucket_obj = self.storage.bucket(bucket)
        blob = bucket_obj.blob(filename)
        blob.upload_from_string(data)
        uri = f"gs://{bucket}/{filename}"
        logger.info("Uploaded {} to {}", filename, uri)
        return uri

    def list_blobs(self, bucket: str, prefix: str | None = None) -> list[str]:
        """Return the names of all blobs in the given bucket, optionally filtered by prefix."""
        blobs = self.storage.list_blobs(bucket_or_name=bucket, prefix=prefix)
        names = [blob.name for blob in blobs]
        if names:
            logger.info(
                "Found {} object(s) in bucket '{}' with prefix '{}'",
                len(names),
                bucket,
                prefix or "",
            )
        else:
            logger.info(
                "No objects found in bucket '{}' with prefix '{}'",
                bucket,
                prefix or "",
            )
        return names
