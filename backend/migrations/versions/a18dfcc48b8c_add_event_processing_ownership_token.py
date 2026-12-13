
"""add event processing ownership token

Revision ID: a18dfcc48b8c
Revises: 28853e18e1bc
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "a18dfcc48b8c"
down_revision: Union[str, Sequence[str], None] = "28853e18e1bc"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "processed_events",
        sa.Column(
            "processing_token",
            sa.UUID(),
            nullable=True,
        ),
    )


def downgrade() -> None:
    op.drop_column("processed_events", "processing_token")
