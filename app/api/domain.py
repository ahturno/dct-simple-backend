from fastapi import APIRouter, Depends, Body, Response, HTTPException
from sqlalchemy.orm import Session
from starlette.responses import JSONResponse

from app.database import get_db
from app.dependency.merchant import merchant_dependency
from app.models import MerchantSession, DomainStatus, DomainVerificationStatus
from app.schemas.domain import DomainUpdate
from app.services.domain import DomainService

router = APIRouter(prefix="/domain", tags=["domain"])


@router.delete("")
async def delete_domain(domain_id: str, result: MerchantSession = Depends(merchant_dependency),
                        db: Session = Depends(get_db)):
    domain_service = DomainService(db)
    domain_service.delete(domain_id)
    return Response(status_code=204)


@router.get("/all")
async def get_all_domain(result: MerchantSession = Depends(merchant_dependency), db: Session = Depends(get_db)):
    domain_service = DomainService(db)
    domains = domain_service.get(result.merchant_id, True)

    return {"message": "success", "domains": [domain.as_dict() for domain in domains]}


@router.post("/add")
async def add_domain(domain: str = Body(..., embed=True), result: MerchantSession = Depends(merchant_dependency),
                     db: Session = Depends(get_db)):
    domain_service = DomainService(db)

    new_domain = domain_service.add(domain, result.merchant)
    return JSONResponse(status_code=201, content={
        'message': 'success',
        'domain': new_domain.as_dict(),
    })


@router.get("/verify/{domain_id}")
async def check_domain_progretion(domain_id: str, result: MerchantSession = Depends(merchant_dependency), db: Session = Depends(get_db)):
    domain_service = DomainService(db)
    domain = domain_service.get(domain_id)

    if not domain and not domain.merchant_id == result.merchant_id:
        raise HTTPException(status_code=404, detail="domain not found")

    if domain.verification_status == DomainVerificationStatus.VERIFIED:
        return JSONResponse(status_code=200, content={"message": "domain verified", "domain": domain.as_dict()})

    v_domain = domain_service.verify_domain(domain)

    return JSONResponse(status_code=200, content={"message":"domain verified", "domain": v_domain.as_dict()})


@router.patch("/{domain_id}")
async def update_domain_status(domain_id: str,obj:DomainUpdate, result: MerchantSession = Depends(merchant_dependency), db: Session = Depends(get_db)):

    domain_service = DomainService(db)
    domain = domain_service.get(domain_id)

    if not domain and not domain.merchant_id == result.merchant_id:
        raise HTTPException(status_code=404, detail="domain not found")

    if obj.status:
        domain.status = obj.status
    db.commit()
    db.refresh(domain)

    return JSONResponse(status_code=200, content={"status": "success", "domain": domain.as_dict()})