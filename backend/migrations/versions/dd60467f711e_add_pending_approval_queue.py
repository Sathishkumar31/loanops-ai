"""add pending approval queue

Revision ID: dd60467f711e
Revises: daaf773281b6
Create Date: 2026-12-06 18:16:04.207481

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = 'dd60467f711e'
down_revision: Union[str, Sequence[str], None] = 'daaf773281b6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    """Create the pending approval queue."""

    op.create_table(
        "pending_approvals",
        sa.Column("approval_id", sa.UUID(), nullable=False),
        sa.Column("loan_id", sa.String(length=100), nullable=False),
        sa.Column("customer_id", sa.String(length=100), nullable=False),
        sa.Column("thread_id", sa.String(length=200), nullable=False),
        sa.Column("review_stage", sa.String(length=50), nullable=False),
        sa.Column(
            "review_payload",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
        ),
        sa.Column("status", sa.String(length=30), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("resolved_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("approval_id"),
        sa.UniqueConstraint(
            "thread_id",
            "review_stage",
            name="uq_pending_approval_thread_stage",
        ),
    )

    op.create_index(
        "ix_pending_approvals_loan_id",
        "pending_approvals",
        ["loan_id"],
        unique=False,
    )


def downgrade() -> None:
    """Remove only the pending approval queue."""

    op.drop_index(
        "ix_pending_approvals_loan_id",
        table_name="pending_approvals",
    )

    op.drop_table("pending_approvals")
    # ### end Alembic commands ###
