"""Store private demonstration payment receipts.

Revision ID: 0015
Revises: 0014
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0015"
down_revision: str | None = "0014"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "payment_receipts",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("ad_id", sa.Uuid(), nullable=False),
        sa.Column("advertiser_id", sa.Uuid(), nullable=False),
        sa.Column("ad_updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("operation_reference", sa.String(64), nullable=False),
        sa.Column("image", sa.LargeBinary(), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.CheckConstraint(
            "char_length(trim(operation_reference)) BETWEEN 1 AND 64",
            name=op.f("ck_payment_receipts_operation_reference_length"),
        ),
        sa.CheckConstraint(
            "octet_length(image) BETWEEN 1 AND 1048576",
            name=op.f("ck_payment_receipts_image_size"),
        ),
        sa.ForeignKeyConstraint(
            ["ad_id"],
            ["ads.id"],
            name=op.f("fk_payment_receipts_ad_id_ads"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["advertiser_id"],
            ["advertisers.id"],
            name=op.f("fk_payment_receipts_advertiser_id_advertisers"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_payment_receipts")),
        sa.UniqueConstraint("ad_id", name=op.f("uq_payment_receipts_ad_id")),
    )


def downgrade() -> None:
    op.drop_table("payment_receipts")
