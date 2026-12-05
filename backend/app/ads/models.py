import enum
import uuid
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    LargeBinary,
    Numeric,
    String,
    Text,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class AdSource(enum.StrEnum):
    DEMO = "DEMO"
    ADVERTISER = "ADVERTISER"


class AdStatus(enum.StrEnum):
    DRAFT = "DRAFT"
    PUBLIC = "PUBLIC"
    WITHDRAWN = "WITHDRAWN"


class PaymentStatus(enum.StrEnum):
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    CANCELLED = "CANCELLED"


class ReceiptStatus(enum.StrEnum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class AdCategory(enum.StrEnum):
    LABORAL = "LABORAL"
    COMERCIAL = "COMERCIAL"
    SERVICIOS = "SERVICIOS"
    INMUEBLES = "INMUEBLES"
    VEHICULOS = "VEHICULOS"
    NEGOCIOS = "NEGOCIOS"
    OTROS = "OTROS"


class Ad(Base):
    __tablename__ = "ads"
    __table_args__ = (
        ForeignKeyConstraint(
            ["province_id", "department_id"],
            ["provinces.id", "provinces.department_id"],
            name="fk_ads_province_department",
            ondelete="RESTRICT",
        ),
        CheckConstraint(
            "("
            "source = 'DEMO' AND status IN ('PUBLIC', 'WITHDRAWN') "
            "AND owner_advertiser_id IS NULL"
            ") OR ("
            "source = 'ADVERTISER' "
            "AND owner_advertiser_id IS NOT NULL"
            ")",
            name="release1_visibility",
        ),
        CheckConstraint(
            "(status = 'WITHDRAWN' AND withdrawn_at IS NOT NULL) OR "
            "(status <> 'WITHDRAWN' AND withdrawn_at IS NULL)",
            name="withdrawal_metadata",
        ),
        CheckConstraint("char_length(trim(title)) BETWEEN 5 AND 120", name="title_length"),
        CheckConstraint("price BETWEEN 0 AND 99999999.99", name="price_range"),
        CheckConstraint(
            "char_length(trim(description)) BETWEEN 20 AND 5000",
            name="description_length",
        ),
        CheckConstraint(
            "char_length(trim(contact_name)) > 0",
            name="contact_name_not_blank",
        ),
        CheckConstraint(
            "contact_phone IS NOT NULL OR contact_email IS NOT NULL",
            name="contact_method_required",
        ),
        Index("ix_ads_owner_created", "owner_advertiser_id", "created_at"),
        Index("ix_ads_public_lookup", "status", "created_at"),
        Index(
            "ix_ads_public_filters",
            "status",
            "department_id",
            "province_id",
            "category",
        ),
        Index(
            "ix_ads_public_expiration",
            "expires_at",
            postgresql_where=text(
                "source = 'ADVERTISER' AND status = 'PUBLIC' "
                "AND expires_at IS NOT NULL"
            ),
        ),
        CheckConstraint(
            "expires_at IS NULL OR ("
            "source = 'ADVERTISER' AND published_at IS NOT NULL "
            "AND expires_at = published_at + INTERVAL '360 hours'"
            ")",
            name="expiration_matches_publication",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    owner_advertiser_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("advertisers.id", ondelete="CASCADE"),
    )
    source: Mapped[AdSource] = mapped_column(
        Enum(AdSource, name="ad_source"),
    )
    status: Mapped[AdStatus] = mapped_column(
        Enum(AdStatus, name="ad_status"),
    )
    category: Mapped[AdCategory] = mapped_column(
        Enum(AdCategory, name="ad_category"),
    )
    title: Mapped[str] = mapped_column(String(120))
    description: Mapped[str] = mapped_column(Text)
    price: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    department_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("departments.id", ondelete="RESTRICT"),
    )
    province_id: Mapped[uuid.UUID] = mapped_column()
    contact_name: Mapped[str] = mapped_column(String(120))
    contact_phone: Mapped[str | None] = mapped_column(String(40))
    contact_email: Mapped[str | None] = mapped_column(String(320))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    withdrawn_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class SimulatedPayment(Base):
    __tablename__ = "simulated_payments"
    __table_args__ = (
        CheckConstraint("amount = 5.00", name="amount_fixed"),
        CheckConstraint("currency = 'PEN'", name="currency_fixed"),
        CheckConstraint(
            "status IN ('PENDING', 'CONFIRMED', 'CANCELLED')",
            name="status_allowed",
        ),
        CheckConstraint(
            "(status = 'PENDING' AND decided_at IS NULL) OR "
            "(status IN ('CONFIRMED', 'CANCELLED') AND decided_at IS NOT NULL)",
            name="decision_time_matches_status",
        ),
        Index(
            "uq_simulated_payments_pending_ad",
            "ad_id",
            unique=True,
            postgresql_where=text("status = 'PENDING'"),
        ),
        Index(
            "uq_simulated_payments_confirmed_ad",
            "ad_id",
            unique=True,
            postgresql_where=text("status = 'CONFIRMED'"),
        ),
        Index("ix_simulated_payments_ad_created", "ad_id", "created_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    ad_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("ads.id", ondelete="CASCADE"),
    )
    advertiser_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("advertisers.id", ondelete="CASCADE"),
    )
    amount: Mapped[Decimal] = mapped_column(Numeric(5, 2))
    currency: Mapped[str] = mapped_column(String(3))
    status: Mapped[PaymentStatus] = mapped_column(
        Enum(
            PaymentStatus,
            name="simulated_payment_status",
            native_enum=False,
            create_constraint=False,
            length=16,
        )
    )
    ad_updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )
    decided_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class PaymentReceipt(Base):
    __tablename__ = "payment_receipts"
    __table_args__ = (
        CheckConstraint(
            "char_length(trim(operation_reference)) BETWEEN 1 AND 64",
            name="operation_reference_length",
        ),
        CheckConstraint(
            "octet_length(image) BETWEEN 1 AND 1048576",
            name="image_size",
        ),
        CheckConstraint(
            "(status = 'PENDING' AND reviewer_id IS NULL AND decided_at IS NULL "
            "AND rejection_reason IS NULL AND verified_reference IS NULL "
            "AND verified_payment_date IS NULL) OR "
            "(status = 'REJECTED' AND reviewer_id IS NOT NULL AND decided_at IS NOT NULL "
            "AND coalesce(char_length(trim(rejection_reason)), 0) > 0 "
            "AND verified_reference IS NULL AND verified_payment_date IS NULL) OR "
            "(status = 'APPROVED' AND reviewer_id IS NOT NULL AND decided_at IS NOT NULL "
            "AND rejection_reason IS NULL AND verified_reference IS NOT NULL "
            "AND verified_payment_date IS NOT NULL)",
            name="decision_matches_status",
        ),
        Index(
            "uq_payment_receipts_pending_ad",
            "ad_id",
            unique=True,
            postgresql_where=text("status = 'PENDING'"),
        ),
        Index(
            "uq_payment_receipts_approved_ad",
            "ad_id",
            unique=True,
            postgresql_where=text("status = 'APPROVED'"),
        ),
        Index(
            "uq_payment_receipts_approved_operation",
            "verified_payment_date",
            "verified_reference",
            unique=True,
            postgresql_where=text("status = 'APPROVED'"),
        ),
        Index("ix_payment_receipts_ad_created", "ad_id", "created_at", "id"),
        Index("ix_payment_receipts_status_created", "status", "created_at", "id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    ad_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("ads.id", ondelete="CASCADE"),
    )
    advertiser_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("advertisers.id", ondelete="CASCADE"),
    )
    ad_updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    operation_reference: Mapped[str] = mapped_column(String(64))
    image: Mapped[bytes] = mapped_column(LargeBinary, deferred=True)
    status: Mapped[ReceiptStatus] = mapped_column(
        Enum(ReceiptStatus, native_enum=False, length=8),
        server_default=ReceiptStatus.PENDING.value,
    )
    reviewer_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("advertisers.id", ondelete="RESTRICT"),
    )
    decided_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    rejection_reason: Mapped[str | None] = mapped_column(String(500))
    verified_reference: Mapped[str | None] = mapped_column(Text)
    verified_payment_date: Mapped[date | None] = mapped_column(Date())
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )
