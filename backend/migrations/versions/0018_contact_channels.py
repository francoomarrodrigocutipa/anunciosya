"""Allow a saved contact to have both phone and email.

Revision ID: 0018
Revises: 0017
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0018"
down_revision: str | None = "0017"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

TABLE = "advertiser_contacts"


def upgrade() -> None:
    op.add_column(TABLE, sa.Column("phone", sa.String(32), nullable=True))
    op.add_column(TABLE, sa.Column("email", sa.String(320), nullable=True))
    op.execute(
        """
        UPDATE advertiser_contacts
        SET phone = CASE WHEN kind = 'PHONE' THEN value END,
            email = CASE WHEN kind = 'EMAIL' THEN value END
        """
    )
    op.create_check_constraint(
        op.f("ck_advertiser_contacts_channel_required"),
        TABLE,
        "phone IS NOT NULL OR email IS NOT NULL",
    )
    op.create_index(
        "uq_advertiser_contacts_owner_channels",
        TABLE,
        ["advertiser_id", sa.text("coalesce(phone, '')"), sa.text("coalesce(email, '')")],
        unique=True,
    )
    op.drop_constraint("uq_advertiser_contacts_owner_value", TABLE, type_="unique")
    op.drop_constraint(op.f("ck_advertiser_contacts_kind_allowed"), TABLE, type_="check")
    op.drop_constraint(op.f("ck_advertiser_contacts_value_not_blank"), TABLE, type_="check")
    op.drop_column(TABLE, "value")
    op.drop_column(TABLE, "kind")


def downgrade() -> None:
    paired = (
        op.get_bind()
        .exec_driver_sql(
            "SELECT EXISTS (SELECT 1 FROM advertiser_contacts "
            "WHERE phone IS NOT NULL AND email IS NOT NULL)"
        )
        .scalar_one()
    )
    if paired:
        raise RuntimeError("La versión anterior no puede conservar contactos con ambos medios.")
    op.add_column(TABLE, sa.Column("kind", sa.String(5), nullable=True))
    op.add_column(TABLE, sa.Column("value", sa.String(320), nullable=True))
    op.execute(
        """
        UPDATE advertiser_contacts
        SET kind = CASE WHEN phone IS NOT NULL THEN 'PHONE' ELSE 'EMAIL' END,
            value = coalesce(phone, email)
        """
    )
    op.alter_column(TABLE, "kind", nullable=False)
    op.alter_column(TABLE, "value", nullable=False)
    op.create_check_constraint(
        op.f("ck_advertiser_contacts_kind_allowed"), TABLE, "kind IN ('PHONE', 'EMAIL')"
    )
    op.create_check_constraint(
        op.f("ck_advertiser_contacts_value_not_blank"), TABLE, "length(trim(value)) > 0"
    )
    op.create_unique_constraint(
        "uq_advertiser_contacts_owner_value", TABLE, ["advertiser_id", "kind", "value"]
    )
    op.drop_index("uq_advertiser_contacts_owner_channels", table_name=TABLE)
    op.drop_constraint(op.f("ck_advertiser_contacts_channel_required"), TABLE, type_="check")
    op.drop_column(TABLE, "email")
    op.drop_column(TABLE, "phone")
