import uuid
from typing import Union

from sqlalchemy import Column, String, Boolean, BigInteger, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database.base import Base
from app.models.enum import (
    EmailStatusEnum,
    StatusEnum,
    EmailVerificationStatusEnum,
    UserRoleEnum,
    EmailStatus,
    Status,
    EmailVerificationStatus, MerchantStatusEnum,MerchantStatus,
)
from app.utils import current_millis, d_uid


class Merchant(Base):
    __tablename__ = "merchants"

    id = Column(String, primary_key=True, unique=True, default=lambda: d_uid("M"), index=True)
    status = Column(MerchantStatusEnum, nullable=False, default=MerchantStatus.ACTIVE)
    created_at = Column(BigInteger, nullable=False, default=current_millis)
    updated_at = Column(BigInteger, nullable=False, default=current_millis, onupdate=current_millis)

    emails = relationship("MerchantEmail", back_populates="merchant", cascade="all, delete-orphan")
    passwords = relationship("MerchantPassword", back_populates="merchant", cascade="all, delete-orphan")
    names = relationship("MerchantName", back_populates="merchant", cascade="all, delete-orphan")
    sessions = relationship(
        "MerchantSession",
        back_populates="merchant",
        cascade="all, delete-orphan"
    )

    @property
    def name(self) -> Union['MerchantName', None]:
        return next((n for n in self.names if n.status == Status.ACTIVE), None)

    @property
    def password(self) -> Union['MerchantPassword', None]:
        return next((p for p in self.passwords if p.status == Status.ACTIVE), None)

    @property
    def full_name(self):
        return f"{self.name.first_name} {self.name.last_name}" if self.name else None

    @property
    def active_email(self):
        return next((e for e in self.emails if e.status == EmailStatus.ACTIVE), None)

    @property
    def email_address(self):
        email = self.active_email
        return email.email if email else None

    def as_dict(self):
        return {
            "id": self.id,
            "email": self.email_address,
            "status": self.status,
            "first_name": self.name.first_name if self.name else None,
            "last_name": self.name.last_name if self.name else None,
            "full_name": self.full_name,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }

class MerchantEmail(Base):
    __tablename__ = "merchant_emails"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    merchant_id = Column(String, ForeignKey("merchants.id", ondelete="CASCADE"), nullable=False, index=True)

    email = Column(String, nullable=False)
    status = Column(EmailStatusEnum, nullable=False, default=EmailStatus.ACTIVE)

    created_at = Column(BigInteger, nullable=False, default=current_millis)
    updated_at = Column(BigInteger, nullable=False, default=current_millis, onupdate=current_millis)

    merchant = relationship("Merchant", back_populates="emails")
    verification_sessions = relationship(
        "MerchantEmailVerificationSession",
        back_populates="email",
        cascade="all, delete-orphan"
    )

class MerchantPassword(Base):
    __tablename__ = "merchant_passwords"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    merchant_id = Column(String, ForeignKey("merchants.id", ondelete="CASCADE"), nullable=False, index=True)

    password_hash = Column(String, nullable=False)
    status = Column(StatusEnum, nullable=False, default=Status.ACTIVE)

    created_at = Column(BigInteger, nullable=False, default=current_millis)
    updated_at = Column(BigInteger, nullable=False, default=current_millis, onupdate=current_millis)

    merchant = relationship("Merchant", back_populates="passwords")

class MerchantName(Base):
    __tablename__ = "merchant_names"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    merchant_id = Column(String, ForeignKey("merchants.id", ondelete="CASCADE"), nullable=False, index=True)

    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)

    status = Column(StatusEnum, nullable=False, default=Status.ACTIVE)

    created_at = Column(BigInteger, nullable=False, default=current_millis)
    updated_at = Column(BigInteger, nullable=False, default=current_millis, onupdate=current_millis)

    merchant = relationship("Merchant", back_populates="names")

class MerchantEmailVerificationSession(Base):
    __tablename__ = "merchant_email_verification_sessions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    email_id = Column(UUID(as_uuid=True), ForeignKey('merchant_emails.id'), nullable=False)

    token = Column(String, nullable=False)
    salt = Column(String, nullable=False)

    status = Column(
        EmailVerificationStatusEnum,
        nullable=False,
        default=EmailVerificationStatus.PENDING
    )

    last_attempt = Column(BigInteger, nullable=False, default=current_millis)

    created_at = Column(BigInteger, nullable=False, default=current_millis)
    updated_at = Column(BigInteger, nullable=False, default=current_millis, onupdate=current_millis)

    email = relationship("MerchantEmail", back_populates="verification_sessions")
