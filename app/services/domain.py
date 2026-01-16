import secrets
from uuid import UUID
from datetime import datetime

import dns.resolver
import dns.exception

from fastapi import HTTPException
from sqlalchemy.exc import DataError
from sqlalchemy.orm import Session

from apscheduler.schedulers.background import BackgroundScheduler

from app.models import Merchant, Domain, DnsRecord
from app.models.enum import DomainStatus, DnsRecordType, DomainVerificationStatus
from app.database import SessionLocal

# ----------------------------
# Scheduler (GLOBAL, SAFE)
# ----------------------------
scheduler = BackgroundScheduler(timezone="UTC")
scheduler.start()

# ----------------------------
# DNS CONFIG
# ----------------------------
PUBLIC_NAMESERVERS = ["1.1.1.1", "8.8.8.8", "9.9.9.9"]


def resolve_dns(name: str, record_type: str) -> list[str]:
    resolver = dns.resolver.Resolver()
    resolver.nameservers = PUBLIC_NAMESERVERS
    resolver.timeout = 2
    resolver.lifetime = 5
    answers = resolver.resolve(name, record_type)
    return [r.to_text().strip() for r in answers]


# ----------------------------
# DOMAIN SERVICE
# ----------------------------
class DomainService:
    def __init__(self, db: Session):
        self.db = db

    # ---------- Verification Token ----------
    def generate_verification_txt(self) -> str:
        return "dct-domain-verify=" + secrets.token_hex(16)

    # ---------- Get Domain ----------
    def get(self, identifier: str, get_all: bool = False)-> Domain|None:
        query = self.db.query(Domain).filter(Domain.status != DomainStatus.DELETED)

        if get_all:
            return query.filter(Domain.merchant_id == identifier).all()

        try:
            domain_id = UUID(identifier)
            domain = query.filter(Domain.id == domain_id).first()
            if domain:
                return domain
        except ValueError:
            pass

        try:
            merchant_id = UUID(identifier)
            domain = query.filter(Domain.merchant_id == merchant_id).first()
            if domain:
                return domain
        except ValueError:
            pass

        try:
            return query.filter(Domain.name == identifier).first()
        except DataError:
            return None

    # ---------- DNS RECORD CREATION ----------
    def create_records(self, domain: Domain):
        txt_value = self.generate_verification_txt()

        self.db.add_all([
            DnsRecord(
                domain=domain,
                name="_delta",
                type=DnsRecordType.TXT,
                value=txt_value,
            ),
            DnsRecord(
                domain=domain,
                name="@",
                type=DnsRecordType.CNAME,
                value="cn.deltacubetechnology.com",
            ),
            DnsRecord(
                domain=domain,
                name="www",
                type=DnsRecordType.CNAME,
                value="cn.deltacubetechnology.com",
            ),
        ])

        self.db.commit()

    # ---------- ADD DOMAIN ----------
    def add(self, name: str, merchant: Merchant, is_initial: bool = False):
        if self.get(name):
            raise HTTPException(status_code=400, detail="Domain already exists")

        domain = Domain(
            name=name,
            merchant_id=merchant.id,
        )

        self.db.add(domain)
        self.db.flush()

        if not is_initial:
            self.create_records(domain)

        self.db.commit()
        self.db.refresh(domain)
        return domain

    # ---------- DELETE DOMAIN ----------
    def delete(self, domain_id: str):
        domain = self.get(domain_id)
        if not domain:
            raise HTTPException(status_code=404, detail="Domain not found")

        domain.status = DomainStatus.DELETED
        self.db.commit()
        self.db.refresh(domain)

    # ---------- DNS VERIFICATION ----------
    def verify_domain(self, domain: Domain) -> Domain:
        txt_records = [r for r in domain.records if r.type == DnsRecordType.TXT]
        cname_records = [r for r in domain.records if r.type == DnsRecordType.CNAME]
        # ----------------
        # TXT verification (all records)
        # ----------------
        for record in txt_records:
            try:
                fqdn = domain.name if record.name == "@" else f"{record.name}.{domain.name}"
                values = resolve_dns(fqdn, DnsRecordType.TXT.value)
                clean_values = [v.strip().strip('"') for v in values]

                if record.value not in clean_values:
                    return False

            except dns.exception.DNSException:
                return False

        # ----------------
        # CNAME verification (exclude root "@")
        # ----------------
        # for record in cname_records:
        #     if record.name == "@":
        #         # Skip root domain for CNAME verification
        #         continue
        #
        #     try:
        #         fqdn = f"{record.name}.{domain.name}"
        #         values = [v.rstrip(".") for v in resolve_dns(fqdn, DnsRecordType.CNAME.value)]
        #
        #         if record.value.rstrip(".") not in values:
        #             return False
        #
        #     except dns.exception.DNSException:
        #         return False

        # ----------------
        # Mark domain verified
        # ----------------
        domain.verification_status = DomainVerificationStatus.VERIFIED
        domain.status = DomainStatus.ACTIVE if domain.status != DomainStatus.ACTIVE else domain.status
        self.db.commit()
        self.db.refresh(domain)
        return domain

