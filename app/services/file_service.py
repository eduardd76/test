"""File storage service."""
from __future__ import annotations
import os, shutil
from pathlib import Path
from app.config.settings import get_settings

class FileService:
    def __init__(self):
        self._settings = get_settings().storage

    def save(self, tenant_id: int, filename: str, data: bytes) -> str:
        if self._settings.type == "local":
            path = Path(self._settings.local_path) / str(tenant_id)
            path.mkdir(parents=True, exist_ok=True)
            fp = path / filename
            fp.write_bytes(data)
            return str(fp)
        elif self._settings.type == "minio":
            return self._save_minio(tenant_id, filename, data)
        raise ValueError(f"Unsupported storage type: {self._settings.type}")

    def _save_minio(self, tenant_id: int, filename: str, data: bytes) -> str:
        from minio import Minio
        from io import BytesIO
        client = Minio(self._settings.minio_endpoint,
                       access_key=self._settings.minio_access_key,
                       secret_key=self._settings.minio_secret_key,
                       secure=self._settings.minio_secure)
        object_name = f"{tenant_id}/{filename}"
        client.put_object(self._settings.minio_bucket, object_name, BytesIO(data), len(data))
        return f"minio://{self._settings.minio_bucket}/{object_name}"
