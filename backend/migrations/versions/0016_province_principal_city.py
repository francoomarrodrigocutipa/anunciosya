"""Allow the location catalog to show a province's principal city.

Revision ID: 0016
Revises: 0015
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0016"
down_revision: str | None = "0015"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("provinces", sa.Column("principal_city", sa.String(120), nullable=True))


def downgrade() -> None:
    op.drop_column("provinces", "principal_city")
