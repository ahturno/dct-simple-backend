from fastapi import Request, Response, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.models import Device
from app.core.config import settings
from app.database import get_db
from app.services.device.device import DeviceService
from app.services.device.info import DeviceInfo


async def device_dependency(request: Request, db: Session = Depends(get_db)) -> Device:
    device_info = DeviceInfo(dict(request.headers))

    device_service = DeviceService(db)
    result = device_service.verify(device_info)

    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")

    return result.device
