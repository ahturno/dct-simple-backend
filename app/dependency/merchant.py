from typing import Union
from fastapi import Request, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.dependency.device import device_dependency
from app.models import Device, MerchantSession
from app.database import get_db
from app.services.session import SessionManager
from app.utils import current_millis


async def merchant_dependency(
    request: Request,
    device: Device = Depends(device_dependency),
    db: Session = Depends(get_db)
) -> MerchantSession:

    session_service = SessionManager.merchant(db=db,device=device)

    session_result = session_service.verify(request)

    if not session_result:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials"
        )

    # Validate device → session belongs to this device
    if session_result.session.device_id != device.id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Device mismatch"
        )
    try:
        session_result.session.last_login = current_millis()
        db.commit()
        db.refresh(session_result.session)
    except Exception as e:
        db.rollback()
        print(e)

    return session_result.session
