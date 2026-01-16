import uuid

from sqlalchemy import Column, String, Boolean, BigInteger, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database.base import Base
from app.models.enum import (
    DomainStatusEnum,
    DomainStatus,
    DnsRecordTypeEnum, DnsRecordType, DomainVerificationStatusEnum, DomainVerificationStatus
)
from app.utils import current_millis


class Domain(Base):
    __tablename__ = "domains"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4,unique=True)
    merchant_id = Column(String, ForeignKey("merchants.id", ondelete="CASCADE"), nullable=False, index=True)

    name = Column(String, nullable=False, index=True)

    status = Column(DomainStatusEnum, nullable=False, default=DomainStatus.INACTIVE)
    verification_status = Column(DomainVerificationStatusEnum, nullable=False, default=DomainVerificationStatus.PENDING)

    created_at = Column(BigInteger, nullable=False, default=current_millis)
    updated_at = Column(BigInteger, nullable=False, default=current_millis, onupdate=current_millis)

    records = relationship("DnsRecord", back_populates="domain", cascade="all, delete-orphan")

    @property
    def txt(self):
        return next((r for r in self.records if r.type == DnsRecordType.TXT), None)

    def as_dict(self):
        return {
            "id": str(self.id),
            "name": self.name,
            "status": self.status,
            "verify_status": self.verification_status,
            "records":[record.as_dict() for record in self.records] if self.records else [],
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }


class DnsRecord(Base):
    __tablename__ = "dns_records"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4,unique=True)
    domain_id = Column(UUID(as_uuid=True), ForeignKey("domains.id", ondelete="CASCADE"), nullable=False, index=True)

    type = Column(DnsRecordTypeEnum, nullable=False)
    name = Column(String, nullable=False)
    value = Column(String, nullable=False)

    created_at = Column(BigInteger, nullable=False, default=current_millis)
    updated_at = Column(BigInteger, nullable=False, default=current_millis, onupdate=current_millis)
    domain = relationship("Domain", back_populates="records")

    def as_dict(self):
        return {
            "id": str(self.id),
            "type": self.type,
            "name": self.name,
            "value": self.value,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }
