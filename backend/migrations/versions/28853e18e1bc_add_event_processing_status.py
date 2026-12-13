
"""add event processing status

Revision ID: 28853e18e1bc
Revises: 1a85bbcec394
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "28853e18e1bc"
down_revision: Union[str, Sequence[str], None] = "1a85bbcec394"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "processed_events",
        sa.Column(
            "status",
            sa.String(length=30),
            nullable=False,
            server_default="completed",
        ),
    )

    op.add_column(
        "processed_events",
        sa.Column(
            "loan_id",
            sa.String(length=100),
            nullable=True,
        ),
    )

    op.add_column(
        "processed_events",
        sa.Column(
            "error_message",
            sa.Text(),
            nullable=True,
        ),
    )

    op.add_column(
        "processed_events",
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )

    op.create_index(
        "ix_processed_events_status",
        "processed_events",
        ["status"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_processed_events_status",
        table_name="processed_events",
    )

    op.drop_column("processed_events", "updated_at")
    op.drop_column("processed_events", "error_message")
    op.drop_column("processed_events", "loan_id")
    op.drop_column("processed_events", "status")
