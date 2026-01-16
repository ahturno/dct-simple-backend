import time
from typing import Optional, List
from uuid import UUID

from pydantic import BaseModel, Field, EmailStr

from app.models.enum import Status


# -------------------------------
# Base Schemas
# -------------------------------
class UserNameBase(BaseModel):
    first_name: str
    middle_name: Optional[str] = None
    last_name: str

    class Config:
        from_attributes = True


class UserPasswordBase(BaseModel):
    password_hash: str

    class Config:
        from_attributes = True


class UserBase(BaseModel):
    email: EmailStr

    class Config:
        from_attributes = True


# -------------------------------
# Create Schemas
# -------------------------------
class UserCreate(UserBase):
    password: str
    first_name: str
    middle_name: Optional[str] = None
    last_name: str


class UserLogin(BaseModel):
    email_or_username: EmailStr | str
    password: str
    remember_me: Optional[bool] = False

