"""Store advertisement retirement decision.

Revision ID: 0010
Revises: 0009
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0010"
down_revision: str | None = "0009"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("ads", sa.Column("removal_reason", sa.Text(), nullable=True))
    op.add_column(
        "ads",
        sa.Column("retired_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.add_column(
        "ads",
        sa.Column("retired_by_administrator_id", sa.Uuid(), nullable=True),
    )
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
        "("
        "status = 'RETIRED' AND removal_reason IS NOT NULL "
        "AND retired_at IS NOT NULL AND retired_by_administrator_id IS NOT NULL"
        ") OR ("
        "status <> 'RETIRED' AND removal_reason IS NULL "
        "AND retired_at IS NULL AND retired_by_administrator_id IS NULL"
        ")",
    )
    op.create_check_constraint(
        op.f("ck_ads_removal_reason_length"),
        "ads",
        "removal_reason IS NULL OR "
        "char_length(trim(removal_reason)) BETWEEN 1 AND 1000",
    )
    op.drop_constraint(op.f("ck_ads_release1_visibility"), "ads", type_="check")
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


def downgrade() -> None:
    retired = op.get_bind().exec_driver_sql(
        "SELECT EXISTS (SELECT 1 FROM ads WHERE status::text = 'RETIRED')"
    ).scalar_one()
    if retired:
        raise RuntimeError(
            "No se puede eliminar la auditoría mientras existan anuncios retirados."
        )
    op.drop_constraint(op.f("ck_ads_release1_visibility"), "ads", type_="check")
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
    op.drop_constraint(op.f("ck_ads_removal_reason_length"), "ads", type_="check")
    op.drop_constraint(op.f("ck_ads_retirement_metadata"), "ads", type_="check")
    op.drop_constraint(
        op.f("fk_ads_retired_by_administrator_id_advertisers"),
        "ads",
        type_="foreignkey",
    )
    op.drop_column("ads", "retired_by_administrator_id")
    op.drop_column("ads", "retired_at")
    op.drop_column("ads", "removal_reason")
