"""Store reusable advertiser contact methods.

Revision ID: 0017
Revises: 0016
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0017"
down_revision: str | None = "0016"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "advertiser_contacts",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("advertiser_id", sa.Uuid(), nullable=False),
        sa.Column("kind", sa.String(5), nullable=False),
        sa.Column("value", sa.String(320), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.CheckConstraint(
            "kind IN ('PHONE', 'EMAIL')", name=op.f("ck_advertiser_contacts_kind_allowed")
        ),
        sa.CheckConstraint(
            "length(trim(value)) > 0", name=op.f("ck_advertiser_contacts_value_not_blank")
        ),
        sa.ForeignKeyConstraint(
            ["advertiser_id"], ["advertisers.id"],
            name=op.f("fk_advertiser_contacts_advertiser_id_advertisers"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_advertiser_contacts")),
        sa.UniqueConstraint(
            "advertiser_id", "kind", "value", name="uq_advertiser_contacts_owner_value"
        ),
    )
    op.execute(
        """
        INSERT INTO advertiser_contacts (id, advertiser_id, kind, value, created_at)
        SELECT gen_random_uuid(), advertiser.id, contact.kind, contact.value, advertiser.updated_at
        FROM advertisers AS advertiser
        CROSS JOIN LATERAL (
            VALUES ('PHONE', trim(advertiser.profile_phone)),
                   ('EMAIL', lower(trim(advertiser.profile_contact_email)))
        ) AS contact(kind, value)
        WHERE contact.value <> ''
        """
    )


def downgrade() -> None:
    op.drop_table("advertiser_contacts")
