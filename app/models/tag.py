from sqlalchemy import Column, String, Boolean, BigInteger, ForeignKey, Numeric, Float, Text, Integer
from sqlalchemy.dialects.postgresql import UUID
import uuid
from app.utils import current_millis

from app.database.base import Base


class Tag(Base):
    __tablename__ = "tags"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False, unique=True)
    created_at = Column(BigInteger, default=current_millis)
    updated_at = Column(BigInteger, default=current_millis, onupdate=current_millis)
