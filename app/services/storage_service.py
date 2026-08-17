"""S3-compatible object storage for raw baseline and batch uploads."""

from io import BytesIO
from pathlib import Path
from typing import BinaryIO

import boto3
from botocore.exceptions import BotoCoreError, ClientError

from app.core.config import settings


class ObjectStorageError(RuntimeError):
    """Raised when object storage cannot complete an operation."""


class ObjectNotFoundError(ObjectStorageError):
    """Raised when an expected object key does not exist."""


def _safe_extension(filename: str | None) -> str:
    return Path(filename or "").suffix.lower()


def build_baseline_object_key(owner_id: int, baseline_id: int, filename: str | None) -> str:
    return f"baselines/{owner_id}/{baseline_id}/source{_safe_extension(filename)}"


def build_batch_object_key(owner_id: int, batch_id: int, filename: str | None) -> str:
    return f"batches/{owner_id}/{batch_id}/source{_safe_extension(filename)}"


def _is_missing_object(error: ClientError) -> bool:
    return error.response.get("Error", {}).get("Code") in {"404", "NoSuchKey", "NotFound"}


class S3ObjectStorage:
    def __init__(self, client, bucket: str):
        self.client = client
        self.bucket = bucket

    def upload_fileobj(self, key: str, fileobj: BinaryIO) -> None:
        try:
            fileobj.seek(0)
            self.client.upload_fileobj(fileobj, self.bucket, key)
        except (BotoCoreError, ClientError, OSError) as exc:
            raise ObjectStorageError("Unable to store uploaded dataset.") from exc

    def download_bytes(self, key: str) -> bytes:
        buffer = BytesIO()
        try:
            self.client.download_fileobj(self.bucket, key, buffer)
        except ClientError as exc:
            if _is_missing_object(exc):
                raise ObjectNotFoundError("Stored dataset object was not found.") from exc
            raise ObjectStorageError("Unable to retrieve stored dataset.") from exc
        except (BotoCoreError, OSError) as exc:
            raise ObjectStorageError("Unable to retrieve stored dataset.") from exc
        return buffer.getvalue()

    def delete_object(self, key: str) -> None:
        try:
            self.client.delete_object(Bucket=self.bucket, Key=key)
        except (BotoCoreError, ClientError, OSError) as exc:
            raise ObjectStorageError("Unable to delete stored dataset.") from exc

    def exists(self, key: str) -> bool:
        try:
            self.client.head_object(Bucket=self.bucket, Key=key)
            return True
        except ClientError as exc:
            if _is_missing_object(exc):
                return False
            raise ObjectStorageError("Unable to check stored dataset.") from exc
        except (BotoCoreError, OSError) as exc:
            raise ObjectStorageError("Unable to check stored dataset.") from exc


def get_object_storage() -> S3ObjectStorage:
    missing = [
        name for name, value in {
            "S3_ENDPOINT_URL": settings.S3_ENDPOINT_URL,
            "S3_ACCESS_KEY": settings.S3_ACCESS_KEY,
            "S3_SECRET_KEY": settings.S3_SECRET_KEY,
            "S3_BUCKET": settings.S3_BUCKET,
        }.items() if not value
    ]
    if missing:
        raise ObjectStorageError(
            "Object storage is not configured. Set " + ", ".join(missing) + "."
        )

    client = boto3.client(
        "s3",
        endpoint_url=settings.S3_ENDPOINT_URL,
        aws_access_key_id=settings.S3_ACCESS_KEY,
        aws_secret_access_key=settings.S3_SECRET_KEY,
        region_name=settings.S3_REGION,
        use_ssl=settings.S3_SECURE,
    )
    return S3ObjectStorage(client, settings.S3_BUCKET)
