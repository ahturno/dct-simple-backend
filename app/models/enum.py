from enum import Enum
from sqlalchemy import Enum as SQLEnum



class Status(str, Enum):
    """Represents the status of a user's password."""
    ACTIVE = "active"  # Password is valid and can be used
    CHANGED = "changed"
    DELETED = "deleted"


class UserStatus(str, Enum):
    """Represents the status of a user account."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    DISABLED = "disabled"
    SUSPENDED = "suspended"
    DELETED = "deleted"


class UserRole(str, Enum):
    """Represents the status of a user account."""
    ADMIN = "admin"
    MERCHANT = "merchant"
    CUSTOMER = "customer"


class EmailStatus(str, Enum):
    """Represents the status of a user's email address."""

    ACTIVE = "active"  # Verified and usable
    INACTIVE = "inactive"
    DISABLED = "disabled"
    SUSPENDED = "suspended"  # Temporarily disabled due to issues
    DELETED = "deleted"  # Removed from the system


class EmailVerificationStatus(str, Enum):
    NOT_VERIFIED = "not_verified"  # Default state, verification not done yet
    PENDING = "pending"  # Verification request sent but not yet completed
    VERIFIED = "verified"  # Successfully verified
    REJECTED = "rejected"  # Verification attempt rejected
    EXPIRED = "expired"  # Verification token/code expired
    DISABLED = "disabled"  # Verification temporarily disabled


class UserSessionStatus(str, Enum):
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"
    EXPIRED = "EXPIRED"
    LOGGED_OUT = "LOGGED_OUT"
    REVOKED = "REVOKED"
    SUSPICIOUS = "SUSPICIOUS"
    HIJACKED = "HIJACKED"


class IpLogStatus(str, Enum):
    CURRENT = "CURRENT"
    CHANGED = "CHANGED"
    BLOCKED = "BLOCKED"
    SUSPICIOUS = "SUSPICIOUS"


# Merchant status enum
class MerchantStatus(str, Enum):
    PENDING = "pending"
    ACTIVE = "active"
    SUSPENDED = "suspended"
    DEACTIVATED = "deactivated"
    DELETED = "deleted"


# Store status enum
class BusinessStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    SUSPENDED = "suspended"
    DELETED = "deleted"


# Store type enum
class StoreType(str, Enum):
    RETAIL_STORE = "Retail Store"
    RESTAURANT_FOOD_SERVICE = "Restaurant & Food Service"
    SERVICE_PROVIDER = "Service Provider"
    E_COMMERCE = "E-commerce"
    WHOLESALE_DISTRIBUTION = "Wholesale & Distribution"
    MANUFACTURER = "Manufacturer"
    FREELANCER_CONSULTANT = "Freelancer & Consultant"
    HEALTHCARE = "Healthcare"
    EDUCATION = "Education"
    TECHNOLOGY = "Technology"
    REAL_ESTATE = "Real Estate"
    OTHER = "Other"


class DomainStatus(str, Enum):
    ACTIVE = "ACTIVE"
    DISABLED = "DISABLED"
    INACTIVE = "INACTIVE"
    DELETED = "DELETED"


class DomainVerificationStatus(str, Enum):
    PENDING = "PENDING"
    VERIFIED = "VERIFIED"
    FAILED = "FAILED"


class DnsRecordType(str, Enum):
    A = "A"
    AAAA = "AAAA"
    CNAME = "CNAME"
    TXT = "TXT"
    MX = "MX"
    NS = "NS"
    SRV = "SRV"
    CAA = "CAA"

class Currency(str, Enum):
    BDT = "BDT"
    USD = "USD"
    EUR = "EUR"
    GBP = "GBP"

    @property
    def symbol(self):
        return {
            "BDT": "৳",
            "USD": "$",
            "EUR": "€",
            "GBP": "£"
        }[self.value]

class ProductImageType(str, Enum):
    PRIMARY = "PRIMARY"
    SECONDARY = "SECONDARY"

class ProductStatus(str, Enum):
    ACTIVE = "ACTIVE"
    DRAFT = "DRAFT"
    DELETED = "DELETED"

class MediaStatus(str, Enum):
    ACTIVE = "ACTIVE"
    DRAFT = "DRAFT"
    TRASH = "TRASH"
    DELETED = "DELETED"
    REVOKED = "REVOKED"


StoreTypeEnum = SQLEnum(StoreType, name="store_type_enum", create_type=False, native_enum=False)
StatusEnum = SQLEnum(Status, name="status_enum", create_type=False, native_enum=False)
UserStatusEnum = SQLEnum(UserStatus, name="user_status_enum", create_type=False, native_enum=False)
UserRoleEnum = SQLEnum(UserRole, name="user_role_enum", create_type=False, native_enum=False)
EmailStatusEnum = SQLEnum(EmailStatus, name="email_status_enum", create_type=False, native_enum=False)
EmailVerificationStatusEnum = SQLEnum(EmailVerificationStatus, name="email_verification_status_enum", create_type=False, native_enum=False)
UserSessionStatusEnum = SQLEnum(UserSessionStatus, name="user_session_status_enum", create_type=False, native_enum=False)
IpLogStatusEnum = SQLEnum(IpLogStatus, name="ip_log_status_enum", create_type=False, native_enum=False)
MerchantStatusEnum = SQLEnum(MerchantStatus, name="merchant_status_enum", create_type=False, native_enum=False)
BusinessStatusEnum = SQLEnum(BusinessStatus, name="business_status_enum", create_type=False, native_enum=False)
DomainStatusEnum = SQLEnum(DomainStatus, name="domain_status_enum", create_type=False, native_enum=False)
DomainVerificationStatusEnum = SQLEnum(DomainVerificationStatus, name="domain_verification_status_enum", create_type=False, native_enum=False)
DnsRecordTypeEnum = SQLEnum(DnsRecordType, name="dns_record_type_enum", create_type=False, native_enum=False)
CurrencyEnum = SQLEnum(Currency, name="currency_enum", create_type=False, native_enum=False)
ProductStatusEnum = SQLEnum(ProductStatus, name="ProductStatus_enum", create_type=False, native_enum=False)
ProductImageTypeEnum = SQLEnum(ProductImageType, name="ProductImageType_enum", create_type=False, native_enum=False)
MediaStatusEnum = SQLEnum(MediaStatus, name="MediaStatus_enum", create_type=False, native_enum=False)
