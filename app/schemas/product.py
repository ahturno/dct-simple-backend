from typing import List, Optional
from fastapi import UploadFile
from pydantic import BaseModel, Field, conint
from enum import Enum

from app.models.enum import ProductStatus


class ProductPayload(BaseModel):
    name: str
    description: str
    price: str
    category_id: str  # snake_case is typical in Python
    tags: List[str]
    stock: int
    lsa: Optional[str] = None
    status: ProductStatus
    images: List[str]  # If this is file paths or URLs

    class Config:
        orm_mode = True


# Separate schema for handling file uploads (images)
class ProductImagesSchema(BaseModel):
    images: List[UploadFile] = Field(..., description="List of product image files")
