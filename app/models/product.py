import uuid
from decimal import Decimal

from sqlalchemy import Column, String, Boolean, BigInteger, ForeignKey, Numeric, Float, Text, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database.base import Base
from app.models import StatusEnum, Status
from app.models.enum import CurrencyEnum, Currency, ProductImageType, ProductImageTypeEnum, ProductStatus, ProductStatusEnum
from app.utils import current_millis, d_uid


class Product(Base):
    __tablename__ = "products"

    id = Column(String, primary_key=True, unique=True, default=lambda: d_uid("P"), index=True)
    merchant_id = Column(String, ForeignKey("merchants.id"), nullable=False)
    category_id = Column(String, ForeignKey("categories.id", ondelete="CASCADE"), nullable=False)

    title = Column(String, nullable=False)
    description = Column(String, nullable=False)

    quantity_in_stock = Column(Integer, nullable=False, default=0)

    slug = Column(String, nullable=True)

    status = Column(ProductStatusEnum, nullable=False, default=ProductStatus.DRAFT)

    created_at = Column(BigInteger, nullable=False, default=current_millis)
    updated_at = Column(BigInteger, nullable=False, default=current_millis, onupdate=current_millis)

    merchant = relationship("Merchant", backref="products")
    tags = relationship("ProductTag", back_populates="product")
    category = relationship("Category", back_populates="products")
    prices = relationship("ProductPrice", backref="product", cascade="all, delete-orphan")
    product_images = relationship("ProductImage", backref="product", cascade="all, delete-orphan")
    ratings = relationship("ProductRating", backref="product", cascade="all, delete-orphan")

    @property
    def image_urls(self) -> list[str]:
        return [str(image.media_id) for image in self.product_images] if self.product_images else []

    @property
    def active_price(self) -> float | None:
        price = next((e.price for e in self.prices if e.status == Status.ACTIVE), None)
        return float(price) if price is not None else None

    def as_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "category": self.category.as_dict() if self.category else None,
            "images": self.image_urls,
            "price": self.active_price,
            "stock": self.quantity_in_stock,
            "slug": self.slug,
            "status": self.status,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }


class ProductPrice(Base):
    __tablename__ = "product_prices"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    product_id = Column(String, ForeignKey("products.id", ondelete="CASCADE"), nullable=False)

    buying_price = Column(Numeric(10, 2), nullable=False)
    price = Column(Numeric(10, 2), nullable=False)
    currency = Column(CurrencyEnum, nullable=False, default=Currency.BDT)

    status = Column(StatusEnum, nullable=False, default=Status.ACTIVE)

    created_at = Column(BigInteger, nullable=False, default=current_millis)
    updated_at = Column(BigInteger, nullable=False, default=current_millis, onupdate=current_millis)


class ProductImage(Base):
    __tablename__ = "product_images"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    product_id = Column(String, ForeignKey("products.id", ondelete="CASCADE"), nullable=False)

    type = Column(ProductImageTypeEnum, nullable=False, default=ProductImageType.SECONDARY)
    status = Column(StatusEnum, nullable=False, default=Status.ACTIVE)

    created_at = Column(BigInteger, nullable=False, default=current_millis)
    updated_at = Column(BigInteger, nullable=False, default=current_millis, onupdate=current_millis)


class ProductTag(Base):
    __tablename__ = "product_tags"
    product_id = Column(String, ForeignKey("products.id"), primary_key=True)
    tag_id = Column(UUID(as_uuid=True), ForeignKey("tags.id"), primary_key=True)

    product = relationship("Product", back_populates="tags")
    tag = relationship("Tag")


class ProductRating(Base):
    __tablename__ = "product_ratings"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    product_id = Column(String, ForeignKey("products.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(String, nullable=True)  # Optional, if you track users

    rating = Column(Float, nullable=False)  # e.g., 4.5
    review = Column(Text, nullable=True)  # optional text review

    status = Column(StatusEnum, nullable=False, default=Status.ACTIVE)

    created_at = Column(BigInteger, nullable=False, default=current_millis)
    updated_at = Column(BigInteger, nullable=False, default=current_millis, onupdate=current_millis)
