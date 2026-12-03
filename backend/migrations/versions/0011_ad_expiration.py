"""Add automatic advertisement expiration.

Revision ID: 0011
Revises: 0010
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0011"
down_revision: str | None = "0010"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "ads",
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.execute(
        "UPDATE ads "
        "SET expires_at = published_at + INTERVAL '360 hours' "
        "WHERE source = 'ADVERTISER' AND published_at IS NOT NULL"
    )
    op.create_check_constraint(
        op.f("ck_ads_expiration_matches_publication"),
        "ads",
        "expires_at IS NULL OR ("
        "source = 'ADVERTISER' AND published_at IS NOT NULL "
        "AND expires_at = published_at + INTERVAL '360 hours'"
        ")",
    )
    op.create_index(
        "ix_ads_public_expiration",
        "ads",
        ["expires_at"],
        postgresql_where=sa.text(
            "source = 'ADVERTISER' AND status = 'PUBLIC' AND expires_at IS NOT NULL"
        ),
    )


def downgrade() -> None:
    op.drop_index("ix_ads_public_expiration", table_name="ads")
    op.drop_constraint(
        op.f("ck_ads_expiration_matches_publication"),
        "ads",
        type_="check",
    )
    op.drop_column("ads", "expires_at")
