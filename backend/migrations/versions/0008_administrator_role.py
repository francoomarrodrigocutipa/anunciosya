"""Add administrator account role.

Revision ID: 0008
Revises: 0007
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0008"
down_revision: str | None = "0007"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "advertisers",
        sa.Column(
            "role",
            sa.String(length=16),
            server_default="ADVERTISER",
            nullable=False,
        ),
    )
    op.create_check_constraint(
        op.f("ck_advertisers_role_allowed"),
        "advertisers",
        "role IN ('ADVERTISER', 'ADMIN')",
    )


def downgrade() -> None:
    op.drop_constraint(
        op.f("ck_advertisers_role_allowed"),
        "advertisers",
        type_="check",
    )
    op.drop_column("advertisers", "role")
