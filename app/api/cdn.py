from io import BytesIO

from starlette.responses import StreamingResponse

from app.services.media import ImageService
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

router = APIRouter(prefix="/image", tags=["CDN Image"])

@router.get("/{hex_str}")
async def get_image(hex_str: str, variant: str = None, db: Session = Depends(get_db)):
    # Initialize the service
    service = ImageService(db)
    record = service.get(hex_str)

    # Choose object key based on variant
    if variant == "original":
        object_key = record.original_object_key
    elif variant == "optimized":
        object_key = record.optimized_object_key
    elif variant == "thumbnail":
        object_key = record.thumbnail_object_key
    else:
        object_key = record.optimized_object_key

    # Fetch from MinIO
    image_bytes = service.get_image_bytes(object_key)

    return StreamingResponse(
        BytesIO(image_bytes),
        media_type="image/webp",
        headers={
            "content-length": str(len(image_bytes)),
            "Content-Disposition": f'inline; filename="{record.original_filename}"'
        },
        status_code=status.HTTP_200_OK,
    )