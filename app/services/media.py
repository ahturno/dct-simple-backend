import uuid
import io
from fastapi import UploadFile, HTTPException, status
from minio import Minio, S3Error
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from typing import Tuple, Any
from PIL import Image, ImageOps

from app.core.config import settings
from app.models import ImageModel
from app.models.enum import MediaStatus


class ImageService:
    def __init__(self, db: Session):
        self.__db = db
        self.minio_client = Minio(
            endpoint=settings.MINIO_ENDPOINT,
            access_key=settings.MINIO_ACCESS_KEY,
            secret_key=settings.MINIO_SECRET_KEY,
            secure=settings.MINIO_SECURE
        )
        if not self.minio_client.bucket_exists(settings.MINIO_BUCKET):
            self.minio_client.make_bucket(settings.MINIO_BUCKET)

    # ───────────────────────────────
    # WebP Converter
    # ───────────────────────────────
    def __convert_to_webp(
            self,
            image: Image.Image,
            max_file_size_kb: int,
            start_quality: int = 90,
            min_quality: int = 20,
            step: int = 10,
    ) -> tuple[bytes, int]:

        quality = start_quality
        buffer = io.BytesIO()

        image.save(buffer, format="WEBP", quality=quality)

        while buffer.getbuffer().nbytes / 1024 > max_file_size_kb and quality > min_quality:
            quality -= step
            buffer = io.BytesIO()
            image.save(buffer, format="WEBP", quality=quality)

        return buffer.getvalue(), quality

    # ───────────────────────────────
    # Thumbnail Generator
    # ───────────────────────────────
    def __generate_thumbnail(
            self,
            image: Image.Image,
            size: Tuple[int, int],
            quality: int = 80,
    ) -> tuple[bytes, Tuple[int, int]]:

        thumb = image.copy()
        thumb.thumbnail(size)

        buffer = io.BytesIO()
        thumb.save(buffer, format="WEBP", quality=quality)

        return buffer.getvalue(), thumb.size

    # ───────────────────────────────
    # Public API
    # ───────────────────────────────
    async def add(self, image: UploadFile) -> tuple[str, ImageModel]:
        content = await image.read()

        # Size validation
        if len(content) / (1024 * 1024) > settings.MAX_IMAGE_SIZE_MB:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Image exceeds size limit"
            )

        # MIME validation (important)
        if image.content_type not in settings.ALLOWED_IMAGE_MIME_TYPES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid image MIME type"
            )

        # Extension validation
        ext = image.filename.rsplit(".", 1)[-1].lower()
        if ext not in settings.ALLOWED_IMAGE_FORMATS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Image format not allowed"
            )

        # Image validation + EXIF fix
        try:
            pil_image = Image.open(io.BytesIO(content))
            pil_image = ImageOps.exif_transpose(pil_image).convert("RGB")
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid image file"
            )

        width, height = pil_image.size

        # IDs & object keys
        image_id = uuid.uuid4()
        image_hex = image_id.hex

        original_object_key = f"images/original/{image_hex}.{ext}"
        optimized_object_key = f"images/optimized/{image_hex}.webp"
        thumbnail_object_key = f"images/thumbnail/{image_hex}.webp"

        # Convert to WebP
        webp_bytes, final_quality = self.__convert_to_webp(
            image=pil_image,
            max_file_size_kb=settings.MAX_WEBP_SIZE_KB,
        )

        # Thumbnail
        thumb_bytes, thumb_size = self.__generate_thumbnail(
            image=pil_image,
            size=settings.THUMBNAIL_SIZE,
        )

        # Upload to MinIO
        self.minio_client.put_object(
            bucket_name=settings.MINIO_BUCKET,
            object_name=original_object_key,
            data=io.BytesIO(content),
            length=len(content),
            content_type=image.content_type
        )
        self.minio_client.put_object(
            bucket_name=settings.MINIO_BUCKET,
            object_name=optimized_object_key,
            data=io.BytesIO(webp_bytes),
            length=len(webp_bytes),
            content_type="image/webp"
        )
        self.minio_client.put_object(
            bucket_name=settings.MINIO_BUCKET,
            object_name=thumbnail_object_key,
            data=io.BytesIO(thumb_bytes),
            length=len(thumb_bytes),
            content_type="image/webp"
        )

        record = ImageModel(
            id=image_id,
            original_filename=image.filename,
            original_format=ext,
            original_mime_type=image.content_type,
            original_width=pil_image.width,
            original_height=pil_image.height,
            original_file_size_kb=round(len(content) / 1024, 2),
            original_object_key=original_object_key,
            optimized_format="webp",
            optimized_width=pil_image.width,
            optimized_height=pil_image.height,
            optimized_file_size_kb=round(len(webp_bytes) / 1024, 2),
            optimized_quality=final_quality,
            optimized_object_key=optimized_object_key,
            thumbnail_width=thumb_size[0],
            thumbnail_height=thumb_size[1],
            thumbnail_file_size_kb=round(len(thumb_bytes) / 1024, 2),
            thumbnail_object_key=thumbnail_object_key,
        )

        self.__db.add(record)
        self.__db.commit()
        self.__db.refresh(record)

        return image_hex, record

    def get(self, hex_str: str) -> ImageModel:
        image_id = uuid.UUID(hex=hex_str)
        # Query with filter
        record = (
            self.__db.query(ImageModel)
            .filter(
                and_(
                    ImageModel.id == image_id,
                    or_(
                        ImageModel.status == MediaStatus.ACTIVE,
                        ImageModel.status == MediaStatus.DRAFT
                    )
                )
            )
            .first()
        )

        if not record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Image not found"
            )

        if record.status == MediaStatus.DRAFT:
            record.status = MediaStatus.ACTIVE
            self.__db.commit()
            self.__db.refresh(record)

        return record

    def get_image_bytes(self, object_key) -> bytes:
        try:
            response = self.minio_client.get_object(
                bucket_name=settings.MINIO_BUCKET,
                object_name=object_key
            )
            data = response.read()
            response.close()
            response.release_conn()
            return data
        except Exception:
            raise HTTPException(status_code=404, detail="Image not found")

    def delete(self, hex_str: str):
        # Convert hex to UUID
        try:
            image_id = uuid.UUID(hex=hex_str)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid image ID")

        # Fetch DB record
        record = self.__db.query(ImageModel).filter(ImageModel.id == image_id).first()
        if not record:
            raise HTTPException(status_code=404, detail="Image not found")

        # Delete from MinIO
        object_keys = [
            record.original_object_key,
            record.optimized_object_key,
            record.thumbnail_object_key,
        ]

        for key in object_keys:
            try:
                self.minio_client.remove_object(bucket_name=settings.MINIO_BUCKET, object_name=key)
            except S3Error:
                # Ignore if object doesn't exist
                pass

        # Delete DB record
        self.__db.delete(record)
        self.__db.commit()

        return {"detail": "Image deleted successfully"}