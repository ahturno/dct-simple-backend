from uuid import UUID
from pydantic import EmailStr
from sqlalchemy.orm import Session

from app.models.enum import (
    EmailStatus,
    Status,
    UserRoleEnum,
)
from app.security.stk import SecurityToolkit

from app.models.merchant import (
    Merchant,
    MerchantEmail,
    MerchantPassword,
    MerchantName,
)



class SetResult:
    """Wrapper for operation results that can be used in boolean context."""

    def __init__(self, success: bool, err: Exception | None = None):
        self.success = success
        self.err = err

    def __bool__(self):
        return self.success


class GetResult:
    """Wrapper for operation results that can be used in boolean context."""

    def __init__(self, success: bool, merchant: Merchant | None = None):
        self.success = success
        self.merchant = merchant

    def __bool__(self):
        return self.success



class MerchantService:
    def __init__(self, db: Session):
        self.db = db

    # -------------------------------------------------------------------------
    # 🔍 Get merchant by ID or email
    # -------------------------------------------------------------------------
    def get(self, identifier: str) -> GetResult:

        # Try UUID-based access
        try:
            merchant_id = UUID(identifier)
            merchant = (
                self.db.query(Merchant)
                .filter(Merchant.id == merchant_id)
                .first()
            )
            if merchant:
                return GetResult(True, merchant)
        except ValueError:
            pass

        # Try email lookup
        merchant = (
            self.db.query(Merchant)
            .outerjoin(Merchant.emails)
            .filter(
                MerchantEmail.email == identifier,
                MerchantEmail.status == EmailStatus.ACTIVE
            )
            .first()
        )

        if merchant:
            return GetResult(True, merchant)

        return GetResult(False, None)

    # -------------------------------------------------------------------------
    # 🔐 Password management
    # -------------------------------------------------------------------------
    def set_password(self, merchant: Merchant, password: str) -> SetResult:
        try:
            # Mark old passwords as CHANGED
            for existing_password in merchant.passwords:
                if existing_password.status == Status.ACTIVE:
                    existing_password.status = Status.CHANGED

            stk = SecurityToolkit()
            password_hash = stk.hash(password)

            new_password = MerchantPassword(
                merchant=merchant,
                password_hash=password_hash,
                status=Status.ACTIVE,
            )

            self.db.add(new_password)
            self.db.commit()
            return SetResult(True)

        except Exception as e:
            self.db.rollback()
            return SetResult(False, e)

    # -------------------------------------------------------------------------
    # 📧 Email management
    # -------------------------------------------------------------------------
    def set_email(self, merchant: Merchant, email: str | EmailStr) -> SetResult:
        try:
            for existing_email in merchant.emails:
                if existing_email.status == EmailStatus.ACTIVE:
                    existing_email.status = EmailStatus.INACTIVE

            new_email = MerchantEmail(
                merchant=merchant,
                email=str(email),
                status=EmailStatus.ACTIVE,
            )

            self.db.add(new_email)
            self.db.commit()
            return SetResult(True)

        except Exception as e:
            self.db.rollback()
            return SetResult(False, e)

    # -------------------------------------------------------------------------
    # 🧍‍♂️ Name management
    # -------------------------------------------------------------------------
    def set_name(self, merchant: Merchant, first_name: str, last_name: str) -> SetResult:
        try:
            for existing_name in merchant.names:
                if existing_name.status == Status.ACTIVE:
                    existing_name.status = Status.CHANGED

            new_name = MerchantName(
                merchant=merchant,
                first_name=first_name,
                last_name=last_name,
                status=Status.ACTIVE,
            )

            self.db.add(new_name)
            self.db.commit()
            return SetResult(True)

        except Exception as e:
            self.db.rollback()
            return SetResult(False, e)

    # -------------------------------------------------------------------------
    # 🧾 Merchant registration
    # -------------------------------------------------------------------------
    def register(self) -> Merchant:
        try:
            new_merchant = Merchant()
            self.db.add(new_merchant)
            self.db.commit()
            self.db.refresh(new_merchant)
            return new_merchant
        except Exception:
            self.db.rollback()
            raise

class UserManager:
    @staticmethod
    def merchant(db: Session):
        return MerchantService(db=db)
