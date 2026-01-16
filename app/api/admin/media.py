from typing import Optional

from fastapi import APIRouter, Depends, Form, File, UploadFile, HTTPException
from sqlalchemy.orm import Session
from starlette import status
from starlette.responses import JSONResponse, Response

from app.database import get_db
from app.dependency.merchant import merchant_dependency
from app.models import MerchantSession
from app.schemas.category import CategoryAddSchema
from app.services.category.AdminCategory import AdminCategory
from app.services.media import ImageService

router = APIRouter(prefix="/media", tags=["Admin Media"])


@router.post("/image", status_code=status.HTTP_201_CREATED)
async def add_image(
        image: UploadFile = File(...),
        db: Session = Depends(get_db)
):
    # Initialize the service
    service = ImageService(db)

    # Process & save the image
    image_hex, record = await service.add(image)

    # Return response
    return {"id": record.id, "url": f"https://merchant.deltacubetechnology.com/api/cdn/image/{image_hex}"}
