from sqlalchemy import Column, String, ForeignKey, BigInteger
from sqlalchemy.dialects.postgresql import UUID
import uuid
from sqlalchemy.orm import relationship

from app.database.base import Base
from app.models.enum import UserSessionStatusEnum, UserSessionStatus, IpLogStatus, IpLogStatusEnum
from app.utils import current_millis


class MerchantSession(Base):
    __tablename__ = "merchant_sessions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    merchant_id = Column(String, ForeignKey("merchants.id", ondelete="CASCADE"), nullable=False, index=True)
    device_id = Column(UUID(as_uuid=True), ForeignKey("devices.id", ondelete="CASCADE"), nullable=False, index=True)

    status = Column(
        UserSessionStatusEnum,
        nullable=False,
        default=UserSessionStatus.ACTIVE
    )

    last_login = Column(BigInteger, nullable=False)
    created_at = Column(BigInteger, nullable=False, default=current_millis)
    updated_at = Column(BigInteger, nullable=False, default=current_millis, onupdate=current_millis)

    # relationships
    merchant = relationship("Merchant", back_populates="sessions")
    device = relationship("Device", backref="session")


