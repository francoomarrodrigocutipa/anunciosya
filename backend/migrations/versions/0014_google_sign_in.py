"""Add Google as an advertiser sign-in method.

Revision ID: 0014
Revises: 0013
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0014"
down_revision: str | None = "0013"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("advertisers", sa.Column("google_subject", sa.String(255), nullable=True))
    op.create_unique_constraint(
        op.f("uq_advertisers_google_subject"), "advertisers", ["google_subject"]
    )
    op.alter_column("advertisers", "password_hash", existing_type=sa.String(255), nullable=True)
    op.create_check_constraint(
        op.f("ck_advertisers_login_method_required"),
        "advertisers",
        "password_hash IS NOT NULL OR google_subject IS NOT NULL",
    )


def downgrade() -> None:
    google_only = op.get_bind().exec_driver_sql(
        "SELECT EXISTS (SELECT 1 FROM advertisers WHERE password_hash IS NULL)"
    ).scalar_one()
    if google_only:
        raise RuntimeError("No se puede quitar Google mientras haya cuentas sin contraseña.")
    op.drop_constraint(op.f("ck_advertisers_login_method_required"), "advertisers", type_="check")
    op.alter_column("advertisers", "password_hash", existing_type=sa.String(255), nullable=False)
    op.drop_constraint(op.f("uq_advertisers_google_subject"), "advertisers", type_="unique")
    op.drop_column("advertisers", "google_subject")
