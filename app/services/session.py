from typing import Union
from fastapi import Request
from sqlalchemy.orm import Session

from app.models import Device, Merchant, MerchantSession
from app.models.enum import UserSessionStatus
from app.security.stk import SecurityToolkit
from app.services.user import MerchantService
from app.utils import current_millis


class SessionCreationResult:
    """Wrapper for operation results that can be used in boolean context."""

    def __init__(self, success: bool, session: Union[MerchantSession,None], token: Union[str,None],err: Union[str, Exception, None] = None):
        self.success = success
        self.session = session
        self.token = token
        self.err = err

    def __bool__(self):
        return self.success


class SessionVerifyingResult:
    """Wrapper for operation results that can be used in boolean context."""

    def __init__(self, success: bool, session: Union[MerchantSession, None] = None, user: Union[Merchant, None] = None,
                 token: Union[str, None] = None,
                 err: Union[str, Exception, None] = None):
        self.success = success
        self.session = session
        self.user = user
        self.token = token
        self.err = err

    def __bool__(self):
        return self.success


class MerchantSessionService:
    def __init__(self, db: Session, device: Device):
        self.db = db
        self.device = device
        self.stk = SecurityToolkit()


    def create(self, merchant: Merchant)->SessionCreationResult:
        try:
            new_session = MerchantSession(
                device=self.device,
                merchant=merchant,
                last_login=current_millis()
            )
            self.db.add(new_session)
            self.db.commit()
            self.db.refresh(new_session)
            token = self.stk.encrypt(str(new_session.id))

            return SessionCreationResult(success=True, session=new_session, token=token)

        except Exception as e:
            self.db.rollback()
            return SessionCreationResult(False, None,None, e)

    def verify(self,request: Request)->SessionVerifyingResult:
        token = request.cookies.get("DMAT") or request.headers.get("DMAT")

        if token is None:
            return SessionVerifyingResult(success=False, session=None, err="Invalid token")

        session = self.db.query(MerchantSession).filter(MerchantSession.id == self.stk.decrypt(token),
                                                    MerchantSession.status == UserSessionStatus.ACTIVE).first()

        if not session:
            return SessionVerifyingResult(success=False, session=None, err="Invalid token")

        return SessionVerifyingResult(success=True, session=session, token=token)

class SessionManager:
    @staticmethod
    def merchant(db: Session, device: Device):
        return MerchantSessionService(db=db, device=device)


