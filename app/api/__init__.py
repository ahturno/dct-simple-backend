from fastapi import FastAPI, Request
from sqlalchemy.orm import Session
from starlette.middleware.base import BaseHTTPMiddleware

from ..database import SessionLocal
from ..services.device import DeviceService
from ..worker.domain_verification import DomainVerificationWorker

from .admin import admin_router

from .merchant import router as merchant_router
from .domain import router as domain_router
from .theme import router as theme_router
from .cdn import router as cdn_router

app = FastAPI(root_path="/api")

class DeviceDetectionMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Create a DB session manually
        db: Session = SessionLocal()
        try:
            service = DeviceService(db)
            device_info = service.parse_and_log(request)
            request.state.device = device_info
        finally:
            db.close()  # Always close the session

        response = await call_next(request)
        return response


app.add_middleware(DeviceDetectionMiddleware)

app.include_router(router=admin_router, prefix="/admin")

app.include_router(router=merchant_router)
app.include_router(router=domain_router)
app.include_router(router=theme_router)
app.include_router(router=cdn_router,prefix="/cdn")

dns_worker = DomainVerificationWorker(interval_minutes=10)


@app.on_event("startup")
def startup_event():
    """
    Start background workers.
    Only enable when explicitly allowed.
    """
    dns_worker.start()


@app.on_event("shutdown")
def shutdown_event():
    dns_worker.shutdown()


@app.get("/")
async def root(request: Request):
    print(request.headers)
    return {"message": "Hello World"}
