"""Add query indexes.

Revision ID: 0003
Revises: 0002
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0003"
down_revision: str | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_index("ix_sessions_advertiser_id", "sessions", ["advertiser_id"])
    op.create_index("ix_sessions_expires_at", "sessions", ["expires_at"])
    op.create_index("ix_provinces_department_id", "provinces", ["department_id"])
    op.create_index(
        "ix_ads_owner_created",
        "ads",
        ["owner_advertiser_id", "created_at"],
    )
    op.create_index(
        "ix_ads_public_lookup",
        "ads",
        ["source", "status", "created_at"],
    )
    op.create_index(
        "ix_ads_public_filters",
        "ads",
        ["source", "status", "department_id", "province_id", "category"],
    )


def downgrade() -> None:
    op.drop_index("ix_ads_public_filters", table_name="ads")
    op.drop_index("ix_ads_public_lookup", table_name="ads")
    op.drop_index("ix_ads_owner_created", table_name="ads")
    op.drop_index("ix_provinces_department_id", table_name="provinces")
    op.drop_index("ix_sessions_expires_at", table_name="sessions")
    op.drop_index("ix_sessions_advertiser_id", table_name="sessions")
