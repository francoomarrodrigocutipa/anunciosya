"""Add an optional advertised price in soles.

Revision ID: 0020
Revises: 0019
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0020"
down_revision: str | None = "0019"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("ads", sa.Column("price", sa.Numeric(10, 2), nullable=True))
    op.create_check_constraint(
        op.f("ck_ads_price_range"), "ads", "price BETWEEN 0 AND 99999999.99"
    )


def downgrade() -> None:
    op.drop_constraint(op.f("ck_ads_price_range"), "ads", type_="check")
    op.drop_column("ads", "price")
