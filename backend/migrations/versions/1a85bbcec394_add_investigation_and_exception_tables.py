
"""add investigation and exception tables

Revision ID: 1a85bbcec394
Revises: dd60467f711e
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "1a85bbcec394"
down_revision: Union[str, Sequence[str], None] = "dd60467f711e"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "exception_records",
        sa.Column("exception_id", sa.UUID(), nullable=False),
        sa.Column("loan_id", sa.String(100), nullable=False),
        sa.Column("case_id", sa.UUID(), nullable=True),
        sa.Column("exception_type", sa.String(100), nullable=False),
        sa.Column("severity", sa.String(20), nullable=False),
        sa.Column("status", sa.String(30), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("resolution", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("resolved_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("exception_id"),
    )

    op.create_index(
        "ix_exception_records_loan_id",
        "exception_records",
        ["loan_id"],
        unique=False,
    )

    op.create_table(
        "investigation_cases",
        sa.Column("case_id", sa.UUID(), nullable=False),
        sa.Column("loan_id", sa.String(100), nullable=False),
        sa.Column("customer_id", sa.String(100), nullable=False),
        sa.Column("investigation_type", sa.String(100), nullable=False),
        sa.Column("status", sa.String(30), nullable=False),
        sa.Column("severity", sa.String(20), nullable=False),
        sa.Column(
            "findings",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
        ),
        sa.Column("summary", sa.Text(), nullable=True),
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
        sa.PrimaryKeyConstraint("case_id"),
    )

    op.create_index(
        "ix_investigation_cases_loan_id",
        "investigation_cases",
        ["loan_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        "ix_investigation_cases_loan_id",
        table_name="investigation_cases",
    )
    op.drop_table("investigation_cases")

    op.drop_index(
        "ix_exception_records_loan_id",
        table_name="exception_records",
    )
    op.drop_table("exception_records")
