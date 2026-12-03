import enum
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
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
    RETIRED = "RETIRED"


class PaymentStatus(enum.StrEnum):
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    CANCELLED = "CANCELLED"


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
            "source = 'DEMO' AND status IN ('PUBLIC', 'RETIRED') "
            "AND owner_advertiser_id IS NULL"
            ") OR ("
            "source = 'ADVERTISER' "
            "AND status IN ('DRAFT', 'PUBLIC', 'WITHDRAWN', 'RETIRED') "
            "AND owner_advertiser_id IS NOT NULL"
            ")",
            name="release1_visibility",
        ),
        CheckConstraint(
            "("
            "status = 'RETIRED' AND removal_reason IS NOT NULL "
            "AND retired_at IS NOT NULL AND retired_by_administrator_id IS NOT NULL"
            ") OR ("
            "status <> 'RETIRED' AND removal_reason IS NULL "
            "AND retired_at IS NULL AND retired_by_administrator_id IS NULL"
            ")",
            name="retirement_metadata",
        ),
        CheckConstraint(
            "removal_reason IS NULL OR "
            "char_length(trim(removal_reason)) BETWEEN 1 AND 1000",
            name="removal_reason_length",
        ),
        CheckConstraint(
            "(status = 'WITHDRAWN' AND source = 'ADVERTISER' "
            "AND withdrawn_at IS NOT NULL) OR "
            "(status <> 'WITHDRAWN' AND withdrawn_at IS NULL)",
            name="withdrawal_metadata",
        ),
        CheckConstraint("char_length(trim(title)) BETWEEN 5 AND 120", name="title_length"),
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
    removal_reason: Mapped[str | None] = mapped_column(Text)
    retired_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    retired_by_administrator_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("advertisers.id", ondelete="RESTRICT"),
    )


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
