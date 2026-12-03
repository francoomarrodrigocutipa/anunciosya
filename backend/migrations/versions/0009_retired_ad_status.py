"""Add retired advertisement status.

Revision ID: 0009
Revises: 0008
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0009"
down_revision: str | None = "0008"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    with op.get_context().autocommit_block():
        op.execute("ALTER TYPE ad_status ADD VALUE IF NOT EXISTS 'RETIRED'")


def downgrade() -> None:
    retired = op.get_bind().exec_driver_sql(
        "SELECT EXISTS (SELECT 1 FROM ads WHERE status::text = 'RETIRED')"
    ).scalar_one()
    if retired:
        raise RuntimeError(
            "No se puede retirar RETIRED del enum mientras existan anuncios retirados."
        )
    op.drop_constraint(op.f("ck_ads_release1_visibility"), "ads", type_="check")
    op.drop_index("ix_ads_public_filters", table_name="ads")
    op.drop_index("ix_ads_public_lookup", table_name="ads")
    op.execute("CREATE TYPE ad_status_without_retired AS ENUM ('DRAFT', 'PUBLIC')")
    op.execute(
        "ALTER TABLE ads ALTER COLUMN status TYPE ad_status_without_retired "
        "USING status::text::ad_status_without_retired"
    )
    op.execute("DROP TYPE ad_status")
    op.execute("ALTER TYPE ad_status_without_retired RENAME TO ad_status")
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
