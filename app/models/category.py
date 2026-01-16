import uuid
from decimal import Decimal

from sqlalchemy import Column, String, Boolean, BigInteger, ForeignKey, Numeric, Float, Text, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship, backref

from app.database.base import Base
from app.models import StatusEnum, Status
from app.models.enum import CurrencyEnum, Currency, ProductImageType, ProductImageTypeEnum, ProductStatus, ProductStatusEnum
from app.utils import current_millis, d_uid


class Category(Base):
    __tablename__ = "categories"

    id = Column(String, primary_key=True, default=lambda: d_uid("C"), index=True)
    merchant_id = Column(String, ForeignKey("merchants.id", ondelete="CASCADE"), nullable=False)
    parent_id = Column(String, ForeignKey("categories.id", ondelete="CASCADE"), nullable=True)

    status = Column(StatusEnum, nullable=False, default=Status.ACTIVE)
    created_at = Column(BigInteger, nullable=False, default=current_millis)
    updated_at = Column(BigInteger, nullable=False, default=current_millis, onupdate=current_millis)

    # Relationships
    merchant = relationship("Merchant", backref="categories")
    # parent = relationship("Category", remote_side=[id], backref="children")
    children = relationship("Category", backref=backref("parent", remote_side=[id]), cascade="all, delete-orphan")
    titles = relationship("CategoryTitle", backref="category", cascade="all, delete-orphan")
    descriptions = relationship("CategoryDescription", backref="category", cascade="all, delete-orphan")
    covers = relationship("CategoryCover", backref="category", cascade="all, delete-orphan")
    images = relationship("CategoryImage", backref="category", cascade="all, delete-orphan")
    products = relationship("Product", back_populates="category", cascade="all, delete-orphan")

    @property
    def active_title(self):
        return next((t.title for t in self.titles if t.status == Status.ACTIVE), None)

    @property
    def active_description(self):
        return next((d.description for d in self.descriptions if d.status == Status.ACTIVE), None)

    @property
    def nested_children(self):
        """
        Returns all children recursively as nested dicts
        """
        if not self.children:
            return []
        return [child.as_dict() for child in self.children]

    def as_dict(self):
        return {
            "id": self.id,
            "parent_id":self.parent_id,
            "merchant_id": self.merchant_id,
            "title": self.active_title,
            "description": self.active_description,
            "status": self.status,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            # "children": self.nested_children,
        }


class CategoryTitle(Base):
    __tablename__ = "category_titles"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    category_id = Column(String, ForeignKey("categories.id", ondelete="CASCADE"), nullable=False)

    title = Column(String, nullable=False)

    status = Column(StatusEnum, nullable=False, default=Status.ACTIVE)
    created_at = Column(BigInteger, nullable=False, default=current_millis)
    updated_at = Column(BigInteger, nullable=False, default=current_millis)


class CategoryDescription(Base):
    __tablename__ = "category_descriptions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    category_id = Column(String, ForeignKey("categories.id", ondelete="CASCADE"), nullable=False)

    description = Column(String, nullable=False)

    status = Column(StatusEnum, nullable=False, default=Status.ACTIVE)
    created_at = Column(BigInteger, nullable=False, default=current_millis)
    updated_at = Column(BigInteger, nullable=False, default=current_millis)


class CategoryCover(Base):
    __tablename__ = "category_covers"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    category_id = Column(String, ForeignKey("categories.id", ondelete="CASCADE"), nullable=False)

    status = Column(StatusEnum, nullable=False, default=Status.ACTIVE)
    created_at = Column(BigInteger, nullable=False, default=current_millis)
    updated_at = Column(BigInteger, nullable=False, default=current_millis)



class CategoryImage(Base):
    __tablename__ = "category_images"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    category_id = Column(String, ForeignKey("categories.id", ondelete="CASCADE"), nullable=False)

    status = Column(StatusEnum, nullable=False, default=Status.ACTIVE)
    created_at = Column(BigInteger, nullable=False, default=current_millis)
    updated_at = Column(BigInteger, nullable=False, default=current_millis)

