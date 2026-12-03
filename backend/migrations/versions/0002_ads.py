"""Create advertisements.

Revision ID: 0002
Revises: 0001
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

ad_source = postgresql.ENUM("DEMO", "ADVERTISER", name="ad_source", create_type=False)
ad_status = postgresql.ENUM("DRAFT", "PUBLIC", name="ad_status", create_type=False)
ad_category = postgresql.ENUM(
    "LABORAL",
    "COMERCIAL",
    "SERVICIOS",
    name="ad_category",
    create_type=False,
)


def upgrade() -> None:
    bind = op.get_bind()
    ad_source.create(bind, checkfirst=True)
    ad_status.create(bind, checkfirst=True)
    ad_category.create(bind, checkfirst=True)

    op.create_table(
        "ads",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("owner_advertiser_id", sa.Uuid(), nullable=True),
        sa.Column("source", ad_source, nullable=False),
        sa.Column("status", ad_status, nullable=False),
        sa.Column("category", ad_category, nullable=False),
        sa.Column("title", sa.String(length=120), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("department_id", sa.Uuid(), nullable=False),
        sa.Column("province_id", sa.Uuid(), nullable=False),
        sa.Column("contact_name", sa.String(length=120), nullable=False),
        sa.Column("contact_phone", sa.String(length=40), nullable=True),
        sa.Column("contact_email", sa.String(length=320), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "("
            "source = 'DEMO' AND status = 'PUBLIC' AND owner_advertiser_id IS NULL"
            ") OR ("
            "source = 'ADVERTISER' AND status = 'DRAFT' "
            "AND owner_advertiser_id IS NOT NULL"
            ")",
            name=op.f("ck_ads_release1_visibility"),
        ),
        sa.CheckConstraint(
            "char_length(trim(title)) BETWEEN 5 AND 120",
            name=op.f("ck_ads_title_length"),
        ),
        sa.CheckConstraint(
            "char_length(trim(description)) BETWEEN 20 AND 5000",
            name=op.f("ck_ads_description_length"),
        ),
        sa.CheckConstraint(
            "char_length(trim(contact_name)) > 0",
            name=op.f("ck_ads_contact_name_not_blank"),
        ),
        sa.CheckConstraint(
            "contact_phone IS NOT NULL OR contact_email IS NOT NULL",
            name=op.f("ck_ads_contact_method_required"),
        ),
        sa.ForeignKeyConstraint(
            ["department_id"],
            ["departments.id"],
            name=op.f("fk_ads_department_id_departments"),
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["owner_advertiser_id"],
            ["advertisers.id"],
            name=op.f("fk_ads_owner_advertiser_id_advertisers"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["province_id", "department_id"],
            ["provinces.id", "provinces.department_id"],
            name="fk_ads_province_department",
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_ads")),
    )


def downgrade() -> None:
    op.drop_table("ads")
    ad_category.drop(op.get_bind(), checkfirst=True)
    ad_status.drop(op.get_bind(), checkfirst=True)
    ad_source.drop(op.get_bind(), checkfirst=True)
