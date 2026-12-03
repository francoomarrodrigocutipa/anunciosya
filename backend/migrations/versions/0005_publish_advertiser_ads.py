"""Publish advertiser advertisements immediately.

Revision ID: 0005
Revises: 0004
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0005"
down_revision: str | None = "0004"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.drop_constraint(op.f("ck_ads_release1_visibility"), "ads", type_="check")
    op.execute(
        "UPDATE ads SET status = 'PUBLIC' "
        "WHERE source = 'ADVERTISER' AND status = 'DRAFT'"
    )
    op.create_check_constraint(
        op.f("ck_ads_release1_visibility"),
        "ads",
        "("
        "source = 'DEMO' AND status = 'PUBLIC' AND owner_advertiser_id IS NULL"
        ") OR ("
        "source = 'ADVERTISER' AND status IN ('DRAFT', 'PUBLIC') "
        "AND owner_advertiser_id IS NOT NULL"
        ")",
    )

    op.drop_index("ix_ads_public_filters", table_name="ads")
    op.drop_index("ix_ads_public_lookup", table_name="ads")
    op.create_index(
        "ix_ads_public_lookup",
        "ads",
        ["status", "created_at"],
    )
    op.create_index(
        "ix_ads_public_filters",
        "ads",
        ["status", "department_id", "province_id", "category"],
    )


def downgrade() -> None:
    op.drop_constraint(op.f("ck_ads_release1_visibility"), "ads", type_="check")
    op.execute(
        "UPDATE ads SET status = 'DRAFT' "
        "WHERE source = 'ADVERTISER' AND status = 'PUBLIC'"
    )
    op.create_check_constraint(
        op.f("ck_ads_release1_visibility"),
        "ads",
        "("
        "source = 'DEMO' AND status = 'PUBLIC' AND owner_advertiser_id IS NULL"
        ") OR ("
        "source = 'ADVERTISER' AND status = 'DRAFT' "
        "AND owner_advertiser_id IS NOT NULL"
        ")",
    )

    op.drop_index("ix_ads_public_filters", table_name="ads")
    op.drop_index("ix_ads_public_lookup", table_name="ads")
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
