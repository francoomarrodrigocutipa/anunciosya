"""Add advertiser profile fields.

Revision ID: 0006
Revises: 0005
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0006"
down_revision: str | None = "0005"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "advertisers",
        sa.Column("profile_name", sa.String(length=120), nullable=True),
    )
    op.add_column(
        "advertisers",
        sa.Column("profile_phone", sa.String(length=32), nullable=True),
    )
    op.add_column(
        "advertisers",
        sa.Column("profile_contact_email", sa.String(length=320), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("advertisers", "profile_contact_email")
    op.drop_column("advertisers", "profile_phone")
    op.drop_column("advertisers", "profile_name")
