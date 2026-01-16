from typing import Optional

from fastapi import APIRouter, Depends, Form, File, UploadFile, HTTPException
from sqlalchemy.orm import Session
from starlette.responses import JSONResponse, Response

from app.database import get_db
from app.dependency.merchant import merchant_dependency
from app.models import MerchantSession
from app.schemas.category import CategoryAddSchema
from app.services.category.AdminCategory import AdminCategory

# ----------------------------
# Main admin router: /admin
# ----------------------------
router = APIRouter(prefix="/category", tags=["Admin Category"])


@router.get("/all")
async def get_admin_category(result: MerchantSession = Depends(merchant_dependency), db: Session = Depends(get_db)):
    category_service = AdminCategory(db=db, merchant=result.merchant)
    categories = category_service.get_by_merchant_id()

    # return JSONResponse(
    #     status_code=200,
    #     content={
    #         "message": "success",
    #         "categories": [
    #             category.as_dict()
    #             for category in categories
    #             if category.parent_id is None
    #         ] if categories else []
    #     }
    # )

    return JSONResponse(
        status_code=200,
        content={
            "message": "success",
            "categories": [category.as_dict() for category in categories] if categories else []
        }
    )


@router.post("/add")
async def add_category(
        parent_id: str | None = Form(None),
        title: str = Form(...),
        description: str = Form(...),
        cover: UploadFile | None = File(None),
        image: UploadFile | None = File(None),
        result: MerchantSession = Depends(merchant_dependency),
        db: Session = Depends(get_db)):
    category_service = AdminCategory(db=db, merchant=result.merchant)

    new_category = category_service.add(parent_id=parent_id)
    category_service.set_title(new_category, title)
    category_service.set_description(new_category, description)
    await category_service.set_cover(category=new_category, cover=cover)
    await category_service.set_image(category=new_category, image=image)

    db.refresh(new_category)

    return JSONResponse(status_code=201, content={"message": "Category added successfully", "category": new_category.as_dict()})


@router.delete("")
async def delete_category(category_id: str, result: MerchantSession = Depends(merchant_dependency), db: Session = Depends(get_db)):
    category_service = AdminCategory(db=db, merchant=result.merchant)
    category_service.delete(category_id)

    return Response(status_code=204)


@router.patch("/category/{category_id}")
async def update_category(
        category_id: str,
        title: str = Form(...),
        description: str = Form(...),
        cover: Optional[UploadFile] = File(None),
        image: Optional[UploadFile] = File(None),
        result: MerchantSession = Depends(merchant_dependency),
        db: Session = Depends(get_db),
):
    category_service = AdminCategory(db=db, merchant=result.merchant)

    category = category_service.get_by_id(category_id)

    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    if category.active_title != title:
        category_service.set_title(category, title)

    if category.active_description != description:
        category_service.set_description(category, description)

    if cover:
        await category_service.set_cover(category, cover)

    if image:
        await category_service.set_image(category, image)

    db.refresh(category)

    return JSONResponse(status_code=200, content={"message": "Category updated successfully", "category": category.as_dict()})
