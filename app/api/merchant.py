from pyexpat.errors import messages
from fastapi import APIRouter, Depends, status, Response, Request, HTTPException
from sqlalchemy.orm import Session
from starlette.responses import JSONResponse

from app.database import get_db
from app.dependency.merchant import merchant_dependency
from app.dependency.device import device_dependency
from app.models import Device, MerchantSession
from app.models.enum import UserSessionStatus
from app.schemas.user import UserCreate, UserLogin
from app.services.auth import AuthManager
from app.services.domain import DomainService
from app.services.session import SessionManager
from app.services.user import UserManager

router = APIRouter(prefix="/merchant", tags=["merchant"])


@router.get("/auth")
async def get_merchant(session: MerchantSession = Depends(merchant_dependency)):
    user = session.merchant
    return {
        "message": "Logged in successfully",
        "user": user.as_dict(),
    }


@router.post("/register")
async def merchant_register(obj: UserCreate, device: Device = Depends(device_dependency),
                            db: Session = Depends(get_db)):
    merchant_service = UserManager.merchant(db=db)
    if merchant_service.get(str(obj.email)):
        raise HTTPException(status_code=400, detail="Email already registered")

    user = merchant_service.register()

    merchant_service.set_password(user, obj.password)
    merchant_service.set_email(user, obj.email)
    merchant_service.set_name(user, obj.first_name, obj.last_name)
    db.refresh(user)

    domain_service = DomainService(db=db)
    domain_service.add(f"{str(user.id).lower()}.nuraloom.xyz",user,True)

    sessionService = SessionManager.merchant(db, device)
    session_result = sessionService.create(user)

    if not session_result:
        raise HTTPException(status_code=500, detail="Something went wrong!")

    response = JSONResponse(status_code=200,
                            content={"message": "Register successful", "user": user.as_dict()})
    response.set_cookie(
        key="DMAT",
        value=session_result.token,
        httponly=True,
        secure=False,
        samesite="lax",
        max_age=30 * 24 * 60 * 60
    )
    return response


@router.post("/login")
async def merchant_login(obj: UserLogin, device: Device = Depends(device_dependency), db: Session = Depends(get_db)):
    auth_service = AuthManager.merchant(db=db)
    auth_result = auth_service.authenticate(obj.email_or_username, obj.password)

    if not auth_result:
        raise HTTPException(status_code=404, detail="Incorrect username or password")

    sessionService = SessionManager.merchant(db, device)
    session_result = sessionService.create(auth_result.merchant)

    if not session_result:
        raise HTTPException(status_code=500, detail="Something went wrong!")

    response = JSONResponse(status_code=200,
                            content={"message": "Login successful", "user": auth_result.merchant.as_dict()})
    response.set_cookie(
        key="DMAT",
        value=session_result.token,
        httponly=True,
        secure=False,
        samesite="lax",
        max_age=30 * 24 * 60 * 60 if obj.remember_me else None,
    )

    return response


@router.get("/logout")
async def merchant_logout(session: MerchantSession = Depends(merchant_dependency), db: Session = Depends(get_db)):
    session.status = UserSessionStatus.LOGGED_OUT
    db.commit()

    response = JSONResponse(status_code=200, content={"message": "Logout successful"})
    response.delete_cookie(
        key="DMAT",
        httponly=True,
        secure=False,
        samesite="lax",
    )

    return response
