"""Remove administration while preserving non-public ads.

Revision ID: 0013
Revises: 0012
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0013"
down_revision: str | None = "0012"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def replace_ad_status(values: str) -> None:
    # This index has a predicate typed against the old enum.
    op.drop_index("ix_ads_public_expiration", table_name="ads")
    op.execute(f"CREATE TYPE new_ad_status AS ENUM ({values})")
    op.execute(
        "ALTER TABLE ads ALTER COLUMN status TYPE new_ad_status "
        "USING status::text::new_ad_status"
    )
    op.execute("DROP TYPE ad_status")
    op.execute("ALTER TYPE new_ad_status RENAME TO ad_status")
    op.create_index(
        "ix_ads_public_expiration",
        "ads",
        ["expires_at"],
        postgresql_where=sa.text(
            "source = 'ADVERTISER' AND status = 'PUBLIC' AND expires_at IS NOT NULL"
        ),
    )


def drop_visibility_checks() -> None:
    op.drop_constraint(op.f("ck_ads_release1_visibility"), "ads", type_="check")
    op.drop_constraint(op.f("ck_ads_withdrawal_metadata"), "ads", type_="check")


def upgrade() -> None:
    drop_visibility_checks()
    op.drop_constraint(op.f("ck_ads_retirement_metadata"), "ads", type_="check")
    op.drop_constraint(op.f("ck_ads_removal_reason_length"), "ads", type_="check")

    op.execute(
        "UPDATE ads SET status = 'WITHDRAWN', withdrawn_at = retired_at "
        "WHERE status = 'RETIRED'"
    )
    replace_ad_status("'DRAFT', 'PUBLIC', 'WITHDRAWN'")

    op.drop_column("ads", "retired_by_administrator_id")
    op.drop_column("ads", "retired_at")
    op.drop_column("ads", "removal_reason")
    op.drop_column("advertisers", "role")

    op.create_check_constraint(
        op.f("ck_ads_release1_visibility"),
        "ads",
        "(source = 'DEMO' AND status IN ('PUBLIC', 'WITHDRAWN') "
        "AND owner_advertiser_id IS NULL) OR "
        "(source = 'ADVERTISER' AND owner_advertiser_id IS NOT NULL)",
    )
    op.create_check_constraint(
        op.f("ck_ads_withdrawal_metadata"),
        "ads",
        "(status = 'WITHDRAWN' AND withdrawn_at IS NOT NULL) OR "
        "(status <> 'WITHDRAWN' AND withdrawn_at IS NULL)",
    )


def downgrade() -> None:
    # Restore the old schema without fabricating retirement decisions or actors.
    withdrawn_demos = op.get_bind().exec_driver_sql(
        "SELECT EXISTS (SELECT 1 FROM ads "
        "WHERE source = 'DEMO' AND status = 'WITHDRAWN')"
    ).scalar_one()
    if withdrawn_demos:
        raise RuntimeError(
            "La revisión 0012 no admite demos retirados sin auditoría. "
            "Usa un respaldo previo a la migración para restaurarlos."
        )

    drop_visibility_checks()
    replace_ad_status("'DRAFT', 'PUBLIC', 'RETIRED', 'WITHDRAWN'")
    op.add_column(
        "advertisers",
        sa.Column("role", sa.String(16), server_default="ADVERTISER", nullable=False),
    )
    op.create_check_constraint(
        op.f("ck_advertisers_role_allowed"),
        "advertisers",
        "role IN ('ADVERTISER', 'ADMIN')",
    )
    op.add_column("ads", sa.Column("removal_reason", sa.Text(), nullable=True))
    op.add_column(
        "ads",
        sa.Column("retired_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.add_column("ads", sa.Column("retired_by_administrator_id", sa.Uuid(), nullable=True))
    op.create_foreign_key(
        op.f("fk_ads_retired_by_administrator_id_advertisers"),
        "ads",
        "advertisers",
        ["retired_by_administrator_id"],
        ["id"],
        ondelete="RESTRICT",
    )
    op.create_check_constraint(
        op.f("ck_ads_retirement_metadata"),
        "ads",
        "(status = 'RETIRED' AND removal_reason IS NOT NULL "
        "AND retired_at IS NOT NULL AND retired_by_administrator_id IS NOT NULL) OR "
        "(status <> 'RETIRED' AND removal_reason IS NULL "
        "AND retired_at IS NULL AND retired_by_administrator_id IS NULL)",
    )
    op.create_check_constraint(
        op.f("ck_ads_removal_reason_length"),
        "ads",
        "removal_reason IS NULL OR char_length(trim(removal_reason)) BETWEEN 1 AND 1000",
    )
    op.create_check_constraint(
        op.f("ck_ads_release1_visibility"),
        "ads",
        "(source = 'DEMO' AND status IN ('PUBLIC', 'RETIRED') "
        "AND owner_advertiser_id IS NULL) OR "
        "(source = 'ADVERTISER' AND status IN ('DRAFT', 'PUBLIC', 'WITHDRAWN', 'RETIRED') "
        "AND owner_advertiser_id IS NOT NULL)",
    )
    op.create_check_constraint(
        op.f("ck_ads_withdrawal_metadata"),
        "ads",
        "(status = 'WITHDRAWN' AND source = 'ADVERTISER' AND withdrawn_at IS NOT NULL) OR "
        "(status <> 'WITHDRAWN' AND withdrawn_at IS NULL)",
    )
