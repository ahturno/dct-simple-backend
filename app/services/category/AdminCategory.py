from uuid import UUID
from fastapi import HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.schemas.category import CategoryAddSchema
from app.services.category import CategoryBase
from app.models import Category, Merchant, Status, CategoryCover, CategoryImage, CategoryTitle, CategoryDescription
from app.services.media import ImageService


class AdminCategory(CategoryBase):
    def __init__(self, merchant: Merchant, db: Session):
        super().__init__(db)
        self._merchant = merchant

    def get_by_id(self, category_id: str | UUID) -> Category:
        query = self._is_deleted(self._base_query())
        return query.filter(Category.id == category_id, Category.merchant_id == self._merchant.id).first()

    def get_by_merchant_id(self) -> list[Category]:
        query = self._is_deleted(self._base_query())
        return query.filter(Category.merchant_id == self._merchant.id).all()

    def set_title(self, category: Category, title=str):
        try:
            for existing_name in category.titles:
                if existing_name.status == Status.ACTIVE:
                    existing_name.status = Status.CHANGED

            new_title = CategoryTitle(
                category=category,
                title=title
            )

            self.db.add(new_title)
            self.db.commit()

        except Exception as e:
            self.db.rollback()

    def set_description(self, category: Category, description=str):
        try:
            for existing in category.descriptions:
                if existing.status == Status.ACTIVE:
                    existing.status = Status.CHANGED

            new_description = CategoryDescription(
                category=category,
                description=description
            )

            self.db.add(new_description)
            self.db.commit()

        except Exception as e:
            self.db.rollback()

    def add(self, parent_id: str | None = None) -> Category:
        new_category = Category(merchant=self._merchant,parent_id=parent_id)
        self.db.add(new_category)
        self.db.commit()
        self.db.refresh(new_category)
        return new_category

    async def set_cover(self, category: Category, cover: UploadFile):
        for existing in category.covers:
            if existing.status == Status.ACTIVE:
                existing.status = Status.CHANGED

        # media_service = MediaService(self.db)
        # media = await media_service.add(cover)
        #
        # new_cover = CategoryCover(
        #     category=category,
        #     media=media
        # )
        # self.db.add(new_cover)
        # self.db.commit()

    async def set_image(self, category: Category, image: UploadFile):
        for existing in category.images:
            if existing.status == Status.ACTIVE:
                existing.status = Status.CHANGED

        # media_service = MediaService(self.db)
        # media = await media_service.add(image)
        #
        # new_image = CategoryImage(
        #     category=category,
        #     media=media
        # )
        # self.db.add(new_image)
        # self.db.commit()

    def delete(self, category_id: str | UUID):
        category = self.get_by_id(category_id)
        if not category:
            raise HTTPException(status_code=404, detail="Category not found")

        category.status = Status.DELETED
        self.db.commit()
        self.db.refresh(category)
        return category
