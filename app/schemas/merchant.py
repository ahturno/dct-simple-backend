from fastapi import UploadFile, File
from pydantic import BaseModel, EmailStr, HttpUrl, Field
from typing import Optional

from app.model import StoreTypeEnum
from app.model.enum import StoreType


class MerchantFormSchema(BaseModel):
    business_name: str = Field(..., max_length=255, description="Name of the business")
    business_type: StoreType = Field(..., max_length=100, description="Type of business, e.g., E-commerce, Retail")
    description: str = Field(..., max_length=2000, description="Detailed description of the business")
    address: str = Field(..., max_length=500, description="Business address")
    phone: str = Field(..., max_length=20, description="Contact phone number")
    email: EmailStr = Field(..., description="Contact email address")
    website: Optional[str] = Field(None, description="Website URL of the business")
    tax_id: Optional[str] = Field(None, max_length=100, description="Tax identification number")
    year_established: str = Field(..., max_length=4, description="Year the business was established")
    employee_count: str = Field(..., description="Number of employees, e.g., 1-10, 11-50")
    terms_accepted: bool = Field(..., description="Whether the user accepted terms and conditions")
    privacy_policy_accepted: bool = Field(..., description="Whether the user accepted the privacy policy")

    class Config:
        json_schema_extra = {
            "example": {
                "business_name": "DeltaCube Technology",
                "business_type": "E-commerce",
                "description": "At DeltaCube Technology, we craft intelligent digital solutions that help businesses innovate, scale, and thrive in the modern world. From software development to AI-driven automation, we turn ideas into impact.",
                "address": "Rangpur, Bangladesh",
                "phone": "+8801303713387",
                "email": "abirhasan.devloper@gmail.com",
                "website": "https://deltacube.com",
                "tax_id": "TAX123456",
                "year_established": "2025",
                "employee_count": "1-10",
                "terms_accepted": True,
                "privacy_policy_accepted": True,
            }
        }
