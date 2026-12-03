"""Add simulated payments and publication timestamp.

Revision ID: 0007
Revises: 0006
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0007"
down_revision: str | None = "0006"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "ads",
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_table(
        "simulated_payments",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("ad_id", sa.Uuid(), nullable=False),
        sa.Column("advertiser_id", sa.Uuid(), nullable=False),
        sa.Column("amount", sa.Numeric(precision=5, scale=2), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column("ad_updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("decided_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint("amount = 5.00", name=op.f("ck_simulated_payments_amount_fixed")),
        sa.CheckConstraint(
            "currency = 'PEN'",
            name=op.f("ck_simulated_payments_currency_fixed"),
        ),
        sa.CheckConstraint(
            "status IN ('PENDING', 'CONFIRMED', 'CANCELLED')",
            name=op.f("ck_simulated_payments_status_allowed"),
        ),
        sa.CheckConstraint(
            "(status = 'PENDING' AND decided_at IS NULL) OR "
            "(status IN ('CONFIRMED', 'CANCELLED') AND decided_at IS NOT NULL)",
            name=op.f("ck_simulated_payments_decision_time_matches_status"),
        ),
        sa.ForeignKeyConstraint(
            ["ad_id"],
            ["ads.id"],
            name=op.f("fk_simulated_payments_ad_id_ads"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["advertiser_id"],
            ["advertisers.id"],
            name=op.f("fk_simulated_payments_advertiser_id_advertisers"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_simulated_payments")),
    )
    op.create_index(
        "ix_simulated_payments_ad_created",
        "simulated_payments",
        ["ad_id", "created_at"],
    )
    op.create_index(
        "uq_simulated_payments_pending_ad",
        "simulated_payments",
        ["ad_id"],
        unique=True,
        postgresql_where=sa.text("status = 'PENDING'"),
    )
    op.create_index(
        "uq_simulated_payments_confirmed_ad",
        "simulated_payments",
        ["ad_id"],
        unique=True,
        postgresql_where=sa.text("status = 'CONFIRMED'"),
    )


def downgrade() -> None:
    op.drop_index(
        "uq_simulated_payments_confirmed_ad",
        table_name="simulated_payments",
    )
    op.drop_index(
        "uq_simulated_payments_pending_ad",
        table_name="simulated_payments",
    )
    op.drop_index(
        "ix_simulated_payments_ad_created",
        table_name="simulated_payments",
    )
    op.drop_table("simulated_payments")
    op.drop_column("ads", "published_at")
