from decimal import Decimal
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.services.category import CategoryBase
from app.models import Category, Product, ProductImageType, Merchant, ProductPrice, ProductImage, Status, ProductStatus
from app.services.product import ProductBase


class AdminProduct(ProductBase):
    def __init__(self, db: Session, merchant: Merchant):
        super().__init__(db)
        self._merchant = merchant


    def get_by_id(self, product_id: str | UUID) -> Category:
        query = self._is_deleted(self._base_query())
        return query.filter(Product.id == product_id,Product.merchant_id == self._merchant.id).first()

    def get_by_merchant_id(self) -> list[Product]:
        query = self._is_deleted(self._base_query())
        return query.filter(Product.merchant_id == self._merchant.id).all()

    def add(self, merchant: Merchant, category: Category, title: str, description: str, quantity: int):
        new_product = Product(
            merchant=merchant,
            category=category,
            title=title,
            description=description,
            quantity_in_stock=quantity,
        )
        try:
            self.db.add(new_product)
            self.db.commit()
            self.db.refresh(new_product)
            return new_product
        except Exception as e:
            self.db.rollback()

    def add_price(self, product: Product,buying_price:Decimal,price:Decimal):
        new_price = ProductPrice(
            product=product,
            buying_price=buying_price,
            price=price,
        )
        try:
            self.db.add(new_price)
            self.db.commit()
            self.db.refresh(new_price)
        except Exception as e:
            print(e)
            self.db.rollback()


    def add_image(self, product: Product,type:ProductImageType = ProductImageType.SECONDARY):

        new_image = ProductImage(
            product=product,
            # media=media,
            type=type
        )
        try:
            self.db.add(new_image)
            self.db.commit()
            self.db.refresh(new_image)
        except Exception as e:
            print(e)
            self.db.rollback()

    def delete(self, product_id: str | UUID):
        product = self.get_by_id(product_id)
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")

        product.status = ProductStatus.DELETED
        self.db.commit()
        self.db.refresh(product)
        return product