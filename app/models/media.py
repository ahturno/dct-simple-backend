import uuid
from sqlalchemy import (
    Column,
    String,
    Boolean,
    BigInteger,
    Float,
    Index,
    CheckConstraint,
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from app.database.base import Base
from app.models.enum import MediaStatusEnum, MediaStatus
from app.utils import current_millis


class Image(Base):
    __tablename__ = "images"

    # ───────────────────────────────
    # Primary Key
    # ───────────────────────────────
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # ───────────────────────────────
    # Original Image
    # ───────────────────────────────
    original_filename = Column(String, nullable=False)
    original_format = Column(String, nullable=False)  # jpg, png, webp
    original_mime_type = Column(String, nullable=False)

    original_width = Column(BigInteger, nullable=False)
    original_height = Column(BigInteger, nullable=False)
    original_file_size_kb = Column(Float, nullable=False)

    original_object_key = Column(String, nullable=False, unique=True)

    # ───────────────────────────────
    # Optimized Image
    # ───────────────────────────────
    optimized_format = Column(String, nullable=False)  # webp / avif
    optimized_width = Column(BigInteger, nullable=False)
    optimized_height = Column(BigInteger, nullable=False)
    optimized_file_size_kb = Column(Float, nullable=False)
    optimized_quality = Column(BigInteger, nullable=False)

    optimized_object_key = Column(String, nullable=False, unique=True)

    # ───────────────────────────────
    # Thumbnail (Optional)
    # ───────────────────────────────
    thumbnail_object_key = Column(String, nullable=True)
    thumbnail_width = Column(BigInteger, nullable=True)
    thumbnail_height = Column(BigInteger, nullable=True)
    thumbnail_file_size_kb = Column(Float, nullable=True)

    # ───────────────────────────────
    # Extra Metadata (EXIF, color, etc)
    # ───────────────────────────────
    image_metadata = Column(JSONB, nullable=True)

    # ───────────────────────────────
    # Status & Lifecycle
    # ───────────────────────────────
    status = Column(
        MediaStatusEnum,
        nullable=False,
        default=MediaStatus.DRAFT,
    )

    # ───────────────────────────────
    # Timestamps
    # ───────────────────────────────
    created_at = Column(BigInteger, nullable=False, default=current_millis)
    updated_at = Column(
        BigInteger,
        nullable=False,
        default=current_millis,
        onupdate=current_millis,
    )
