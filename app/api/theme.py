import random

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependency.merchant import merchant_dependency
from app.models import MerchantSession, DomainStatus
from app.services.domain import DomainService
import tldextract


router = APIRouter(prefix="/theme", tags=["theme"])

@router.get("")
async def get_theme(host: str, db: Session = Depends(get_db)):
    """
    Fetch theme based on host. Handles subdomains and falls back to merchant ID if needed.
    """
    # raise HTTPException(status_code=404, detail="Domain not found")

    domain_service = DomainService(db)

    # Extract domain and suffix using tldextract (robust for subdomains)
    ext = tldextract.extract(host)
    domain_name = f"{ext.domain}.{ext.suffix}"  # e.g., nuraloom.xyz
    # Try to get domain by extracted domain
    domain = domain_service.get(domain_name)

    # Fallback: if domain not found, attempt by merchant_id (assuming host contains it)
    if not domain and ext.subdomain:
        # Example: if merchant_id is the first subdomain
        merchant_id = ext.subdomain
        # domain = domain_service.get_by_merchant_id(merchant_id)

    if not domain:
        raise HTTPException(status_code=404, detail="Domain not found")

    if domain.status != DomainStatus.ACTIVE:
        raise HTTPException(status_code=404, detail="Domain is not active")

    return JSONResponse({
        "id": str(domain.id),
        "theme_name": "atlas"
    })