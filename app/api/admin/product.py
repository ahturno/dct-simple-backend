import json
import os
from typing import List, Optional

from fastapi import APIRouter, Depends, UploadFile, File, Form
from sqlalchemy.orm import Session
from starlette.responses import JSONResponse, Response

from app.database import get_db
from app.dependency.merchant import merchant_dependency
from app.models import MerchantSession
from app.schemas.product import ProductPayload
from app.services.category.AdminCategory import AdminCategory
from app.services.product.AdminProduct import AdminProduct

# ----------------------------
# Main admin router: /admin
# ----------------------------
router = APIRouter(prefix="/product", tags=["Admin Product"])

@router.get("/all")
async def get_admin_category(result:MerchantSession = Depends(merchant_dependency),db:Session = Depends(get_db)):
    product_service = AdminProduct(db=db,merchant=result.merchant)
    products = product_service.get_by_merchant_id()
    return JSONResponse(status_code=200, content={"message":"success", "products": [product.as_dict() for product in products] if products else []})

@router.post("/add")
async def add_product(
    result: "MerchantSession" = Depends(merchant_dependency),
    db: Session = Depends(get_db),
    files: List[UploadFile] = File(...),
    ids: List[str] = Form(...),
    name: str = Form(...),
    shortDescription: str = Form(...),
    description: str = Form(...),
    price: float = Form(...),
    comparePrice: Optional[float] = Form(None),
    buyingPrice: Optional[float] = Form(None),
    categoryId: str = Form(...),
    tags: str = Form(...),  # JSON string
    stock: int = Form(...),
    unit: str = Form(...),
    status: str = Form(...),
    condition: str = Form(...),
    source: str = Form(...),
    brand: str = Form(...),
    slug: str = Form(...),
    variants: str = Form(...),  # JSON string
    deliveryChargeDefault: bool = Form(...),
    customDeliveryCharge: Optional[float] = Form(None),
    activeImage: Optional[str] = Form(None),
):
    # 1️⃣ Parse JSON fields
    tags_list = json.loads(tags)
    variants_list = json.loads(variants)

    # 2️⃣ Handle image files
    image_records = []
    for file, id_ in zip(files, ids):
        # filename = f"{id_}_{file.filename}"
        # image_records.append({"id": id_, "filename": filename})
        if id_ == activeImage:
            print({"id": id_, "filename": file.filename})

    # 3️⃣ Save product to DB (pseudo-code, replace with your ORM)
    new_product = {
        "merchant_id": result.id,
        "name": name,
        "short_description": shortDescription,
        "description": description,
        "price": price,
        "compare_price": comparePrice,
        "buying_price": buyingPrice,
        "category_id": categoryId,
        "tags": tags_list,
        "stock": stock,
        "unit": unit,
        "status": status,
        "condition": condition,
        "source": source,
        "brand": brand,
        "slug": slug,
        "variants": variants_list,
        "delivery_charge_default": deliveryChargeDefault,
        "custom_delivery_charge": customDeliveryCharge,
        "active_image": activeImage,
        "images": image_records,
    }

    # TODO: save `new_product` to your database using `db.add()` / `db.commit()`

    return {"success": True, "product": new_product, "uploaded_images": image_records}

@router.delete("")
async def delete_product(product_id: str, result: MerchantSession = Depends(merchant_dependency), db: Session = Depends(get_db)):
    product_service = AdminProduct(db=db,merchant=result.merchant)
    product_service.delete(product_id)

    return Response(status_code=204)