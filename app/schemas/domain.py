from pydantic import BaseModel
from typing import Optional

from app.models import DomainStatus


class DomainUpdate(BaseModel):
    status: DomainStatus