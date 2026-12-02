from __future__ import annotations

from datetime import datetime, timezone
from typing import BinaryIO

from flask import current_app


class StorageConfigurationError(RuntimeError):
    pass


class MinioStorageService:
    def _client(self):
        endpoint = current_app.config.get('MINIO_ENDPOINT')
        access_key = current_app.config.get('MINIO_ACCESS_KEY')
        secret_key = current_app.config.get('MINIO_SECRET_KEY')
        if not endpoint or not access_key or not secret_key:
            raise StorageConfigurationError(
                'MinIO no está configurado. Revisa MINIO_ENDPOINT, '
                'MINIO_ACCESS_KEY y MINIO_SECRET_KEY.'
            )

        try:
            from minio import Minio
        except Exception as exc:
            raise StorageConfigurationError(
                'La librería de MinIO no está instalada en el entorno backend.'
            ) from exc

        return Minio(
            endpoint,
            access_key=access_key,
            secret_key=secret_key,
            secure=bool(current_app.config.get('MINIO_SECURE', False)),
            region=current_app.config.get('MINIO_REGION'),
        )

    def _bucket_name(self) -> str:
        return (
            current_app.config.get('MINIO_BUCKET_NAME')
            or 'lavalleja-filma-uploads'
        )

    def _public_base_url(self) -> str:
        configured = (
            current_app.config.get('MINIO_PUBLIC_URL') or ''
        ).rstrip('/')
        if configured:
            return configured

        endpoint = (
            current_app.config.get('MINIO_ENDPOINT') or ''
        ).strip().rstrip('/')
        if not endpoint:
            raise StorageConfigurationError(
                'No se pudo resolver la URL pública de MinIO.'
            )

        protocol = (
            'https' if current_app.config.get('MINIO_SECURE') else 'http'
        )
        return f"{protocol}://{endpoint}/{self._bucket_name()}"

    def ensure_bucket(self) -> str:
        client = self._client()
        bucket_name = self._bucket_name()
        if not client.bucket_exists(bucket_name):
            client.make_bucket(bucket_name)
        return bucket_name

    def upload_file(
        self,
        file_stream: BinaryIO,
        *,
        object_name: str,
        content_type: str,
        size: int | None = None,
    ) -> dict:
        client = self._client()
        bucket_name = self.ensure_bucket()

        if size is None or size < 0:
            current_position = (
                file_stream.tell() if file_stream.seekable() else None
            )
            if file_stream.seekable():
                file_stream.seek(0, 2)
                size = file_stream.tell()
                file_stream.seek(current_position or 0)
            else:
                raise StorageConfigurationError(
                    'No se pudo determinar el tamaño del archivo para MinIO.'
                )

        client.put_object(
            bucket_name,
            object_name,
            file_stream,
            length=size,
            content_type=content_type,
        )

        now = datetime.now(timezone.utc).isoformat()
        return {
            'bucket': bucket_name,
            'object_name': object_name,
            'content_type': content_type,
            'size': size,
            'url': f"{self._public_base_url()}/{object_name}",
            'uploaded_at': now,
        }


storage_service = MinioStorageService()
