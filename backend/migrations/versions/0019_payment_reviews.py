"""Review private payment receipts and allow corrected submissions.

Revision ID: 0019
Revises: 0018
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0019"
down_revision: str | None = "0018"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

TABLE = "payment_receipts"
REVIEWER_FK = "fk_payment_receipts_reviewer_id_advertisers"
DECISION_CHECK = "ck_payment_receipts_decision_matches_status"


def upgrade() -> None:
    op.add_column(
        TABLE, sa.Column("status", sa.String(8), nullable=False, server_default="PENDING")
    )
    op.add_column(TABLE, sa.Column("reviewer_id", sa.Uuid(), nullable=True))
    op.add_column(TABLE, sa.Column("decided_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column(TABLE, sa.Column("rejection_reason", sa.String(500), nullable=True))
    op.add_column(TABLE, sa.Column("verified_reference", sa.Text(), nullable=True))
    op.add_column(TABLE, sa.Column("verified_payment_date", sa.Date(), nullable=True))
    op.create_foreign_key(
        op.f(REVIEWER_FK), TABLE, "advertisers", ["reviewer_id"], ["id"], ondelete="RESTRICT"
    )
    op.create_check_constraint(
        op.f(DECISION_CHECK),
        TABLE,
        "(status = 'PENDING' AND reviewer_id IS NULL AND decided_at IS NULL "
        "AND rejection_reason IS NULL AND verified_reference IS NULL "
        "AND verified_payment_date IS NULL) OR "
        "(status = 'REJECTED' AND reviewer_id IS NOT NULL AND decided_at IS NOT NULL "
        "AND coalesce(char_length(trim(rejection_reason)), 0) > 0 "
        "AND verified_reference IS NULL AND verified_payment_date IS NULL) OR "
        "(status = 'APPROVED' AND reviewer_id IS NOT NULL AND decided_at IS NOT NULL "
        "AND rejection_reason IS NULL AND verified_reference IS NOT NULL "
        "AND verified_payment_date IS NOT NULL)",
    )
    op.create_index(
        "uq_payment_receipts_pending_ad", TABLE, ["ad_id"], unique=True,
        postgresql_where=sa.text("status = 'PENDING'"),
    )
    op.create_index(
        "uq_payment_receipts_approved_ad", TABLE, ["ad_id"], unique=True,
        postgresql_where=sa.text("status = 'APPROVED'"),
    )
    op.create_index(
        "uq_payment_receipts_approved_operation", TABLE,
        ["verified_payment_date", "verified_reference"], unique=True,
        postgresql_where=sa.text("status = 'APPROVED'"),
    )
    op.create_index("ix_payment_receipts_ad_created", TABLE, ["ad_id", "created_at", "id"])
    op.create_index("ix_payment_receipts_status_created", TABLE, ["status", "created_at", "id"])
    op.drop_constraint(op.f("uq_payment_receipts_ad_id"), TABLE, type_="unique")


def downgrade() -> None:
    if op.get_bind().scalar(sa.text(
        "SELECT EXISTS (SELECT 1 FROM payment_receipts WHERE status <> 'PENDING')"
    )):
        raise RuntimeError("No se puede revertir la migración sin perder decisiones de pago.")
    op.create_unique_constraint(op.f("uq_payment_receipts_ad_id"), TABLE, ["ad_id"])
    op.drop_index("ix_payment_receipts_status_created", table_name=TABLE)
    op.drop_index("ix_payment_receipts_ad_created", table_name=TABLE)
    op.drop_index("uq_payment_receipts_approved_operation", table_name=TABLE)
    op.drop_index("uq_payment_receipts_approved_ad", table_name=TABLE)
    op.drop_index("uq_payment_receipts_pending_ad", table_name=TABLE)
    op.drop_constraint(op.f(DECISION_CHECK), TABLE, type_="check")
    op.drop_constraint(op.f(REVIEWER_FK), TABLE, type_="foreignkey")
    for column in (
        "verified_payment_date", "verified_reference", "rejection_reason",
        "decided_at", "reviewer_id", "status",
    ):
        op.drop_column(TABLE, column)
