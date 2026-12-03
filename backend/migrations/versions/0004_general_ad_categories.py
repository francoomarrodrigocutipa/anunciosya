"""Expand categories for general advertisements.

Revision ID: 0004
Revises: 0003
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0004"
down_revision: str | None = "0003"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

NEW_CATEGORIES = ("INMUEBLES", "VEHICULOS", "NEGOCIOS", "OTROS")


def upgrade() -> None:
    for category in NEW_CATEGORIES:
        op.execute(f"ALTER TYPE ad_category ADD VALUE IF NOT EXISTS '{category}'")


def downgrade() -> None:
    # PostgreSQL does not safely remove enum values in place. The following
    # downgrade to 0002 drops the ads table and the complete enum.
    pass
