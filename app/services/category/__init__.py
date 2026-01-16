from sqlalchemy.orm import Session, joinedload, join
from app.models import Category, Status


class CategoryBase:
    def __init__(self, db: Session):
        self.db = db

    def _base_query(self):
        return self.db.query(Category)

    def _apply_active(self, query):
        return query.filter(
            Category.status == Status.ACTIVE
        )

    def _is_deleted(self, query, deleted: bool = False):
        if deleted:
            return query.filter(Category.status == Status.DELETED)
        return query.filter(
            Category.status != Status.DELETED
        )
