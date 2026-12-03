"""Add voluntary advertisement withdrawal.

Revision ID: 0012
Revises: 0011
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0012"
down_revision: str | None = "0011"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    with op.get_context().autocommit_block():
        op.execute("ALTER TYPE ad_status ADD VALUE IF NOT EXISTS 'WITHDRAWN'")

    op.add_column(
        "ads",
        sa.Column("withdrawn_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.drop_constraint(op.f("ck_ads_release1_visibility"), "ads", type_="check")
    op.create_check_constraint(
        op.f("ck_ads_release1_visibility"),
        "ads",
        "("
        "source = 'DEMO' AND status IN ('PUBLIC', 'RETIRED') "
        "AND owner_advertiser_id IS NULL"
        ") OR ("
        "source = 'ADVERTISER' "
        "AND status IN ('DRAFT', 'PUBLIC', 'WITHDRAWN', 'RETIRED') "
        "AND owner_advertiser_id IS NOT NULL"
        ")",
    )
    op.create_check_constraint(
        op.f("ck_ads_withdrawal_metadata"),
        "ads",
        "(status = 'WITHDRAWN' AND source = 'ADVERTISER' "
        "AND withdrawn_at IS NOT NULL) OR "
        "(status <> 'WITHDRAWN' AND withdrawn_at IS NULL)",
    )


def downgrade() -> None:
    withdrawn = op.get_bind().exec_driver_sql(
        "SELECT EXISTS (SELECT 1 FROM ads WHERE status::text = 'WITHDRAWN')"
    ).scalar_one()
    if withdrawn:
        raise RuntimeError(
            "No se puede retirar WITHDRAWN del enum mientras existan anuncios "
            "retirados voluntariamente."
        )

    op.drop_constraint(op.f("ck_ads_withdrawal_metadata"), "ads", type_="check")
    op.drop_constraint(op.f("ck_ads_release1_visibility"), "ads", type_="check")
    op.drop_constraint(op.f("ck_ads_retirement_metadata"), "ads", type_="check")
    op.drop_index("ix_ads_public_expiration", table_name="ads")
    op.drop_index("ix_ads_public_filters", table_name="ads")
    op.drop_index("ix_ads_public_lookup", table_name="ads")

    op.execute(
        "CREATE TYPE ad_status_without_withdrawn "
        "AS ENUM ('DRAFT', 'PUBLIC', 'RETIRED')"
    )
    op.execute(
        "ALTER TABLE ads ALTER COLUMN status TYPE ad_status_without_withdrawn "
        "USING status::text::ad_status_without_withdrawn"
    )
    op.execute("DROP TYPE ad_status")
    op.execute("ALTER TYPE ad_status_without_withdrawn RENAME TO ad_status")

    op.create_check_constraint(
        op.f("ck_ads_release1_visibility"),
        "ads",
        "("
        "source = 'DEMO' AND status IN ('PUBLIC', 'RETIRED') "
        "AND owner_advertiser_id IS NULL"
        ") OR ("
        "source = 'ADVERTISER' AND status IN ('DRAFT', 'PUBLIC', 'RETIRED') "
        "AND owner_advertiser_id IS NOT NULL"
        ")",
    )
    op.create_check_constraint(
        op.f("ck_ads_retirement_metadata"),
        "ads",
        "("
        "status = 'RETIRED' AND removal_reason IS NOT NULL "
        "AND retired_at IS NOT NULL AND retired_by_administrator_id IS NOT NULL"
        ") OR ("
        "status <> 'RETIRED' AND removal_reason IS NULL "
        "AND retired_at IS NULL AND retired_by_administrator_id IS NULL"
        ")",
    )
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
    op.create_index(
        "ix_ads_public_expiration",
        "ads",
        ["expires_at"],
        postgresql_where=sa.text(
            "source = 'ADVERTISER' AND status = 'PUBLIC' AND expires_at IS NOT NULL"
        ),
    )
    op.drop_column("ads", "withdrawn_at")
