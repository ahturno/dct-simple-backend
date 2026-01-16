from sqlalchemy.orm import Session, joinedload, join
from app.models import Category, Status, Product, ProductStatus


class ProductBase:
    def __init__(self, db: Session):
        self.db = db

    def _base_query(self):
        return self.db.query(Product)

    def _apply_active(self, query):
        return query.filter(
            Product.status == ProductStatus.ACTIVE
        )

    def _is_deleted(self, query, deleted: bool = False):
        if deleted:
            return query.filter(Product.status == ProductStatus.DELETED)
        return query.filter(
            Product.status != ProductStatus.DELETED
        )
