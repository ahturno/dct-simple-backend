from ipaddress import ip_address, IPv4Address, IPv6Address
from typing import Union, TypedDict, Optional
from fastapi import HTTPException, Request, Response
from pydantic import EmailStr
from sqlalchemy.orm import Session

from app.models import MerchantSession, Merchant
from app.models.enum import UserSessionStatus
from app.security.stk import SecurityToolkit
from app.services.user import UserManager


class MerchantAuthResult:
    """Wrapper for operation results that can be used in boolean context."""

    def __init__(self, success: bool, merchant: Union[Merchant, None], err: Union[str, Exception, None] = None):
        self.success = success
        self.merchant = merchant
        self.err = err

    def __bool__(self):
        return self.success


class MerchantSessionResult:
    """Wrapper for operation results that can be used in boolean context."""

    def __init__(self, success: bool, session: Union[MerchantSession, None] = None, merchant: Union[Merchant, None] = None,
                 token: Union[str, None] = None,
                 err: Union[str, Exception, None] = None):
        self.success = success
        self.session = session
        self.merchant = merchant
        self.token = token
        self.err = err

    def __bool__(self):
        return self.success

class MerchantAuthService:
    def __init__(self, db: Session):
        self.db = db
        self.user_service = UserManager.merchant(db)
        self.stk = SecurityToolkit()

    def verify_password(self, password: str, hashed_password: str) -> bool:
        return self.stk.verify_hash(password, hashed_password)

    def authenticate(self, username_or_email: str | EmailStr, password: str) -> MerchantAuthResult:
        result = self.user_service.get(username_or_email)

        if not result:
            return MerchantAuthResult(success=False, merchant=None, err="User not found")
        user = result.merchant
        if not self.verify_password(password, user.password.password_hash):
            return MerchantAuthResult(success=False, merchant=None, err="Incorrect password")

        return MerchantAuthResult(success=True, merchant=user, err=None)

    def verify_session(self, request: Request) -> MerchantSessionResult:
        token = request.cookies.get("access_token") or request.headers.get("access_token")

        if token is None:
            return MerchantSessionResult(success=False, session=None, err="Invalid token")

        session = self.db.query(MerchantSession).filter(MerchantSession.id == self.stk.decrypt(token),
                                                    MerchantSession.status == UserSessionStatus.ACTIVE).first()

        if not session:
            return MerchantSessionResult(success=False, session=None, err="Invalid token")

        return MerchantSessionResult(success=True, session=session, merchant=session.user, token=token, err=None)


class AuthManager:
    @staticmethod
    def merchant(db: Session):
        return MerchantAuthService(db=db)
