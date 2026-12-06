from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers
revision: str = 'daaf773281b6'
down_revision: Union[str, Sequence[str], None] = '0f81c495b47a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    """Create human review audit records."""

    op.create_table(
        "human_review_records",
        sa.Column("review_id", sa.UUID(), nullable=False),
        sa.Column("loan_id", sa.String(length=100), nullable=False),
        sa.Column("thread_id", sa.String(length=200), nullable=False),
        sa.Column("review_stage", sa.String(length=50), nullable=False),
        sa.Column("decision", sa.String(length=50), nullable=False),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.Column(
            "reviewed_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("review_id"),
        sa.UniqueConstraint(
            "thread_id",
            "review_stage",
            name="uq_human_review_thread_stage",
        ),
    )

    op.create_index(
        "ix_human_review_records_loan_id",
        "human_review_records",
        ["loan_id"],
        unique=False,
    )


def downgrade() -> None:
    """Remove human review audit records."""

    op.drop_index(
        "ix_human_review_records_loan_id",
        table_name="human_review_records",
    )

    op.drop_table("human_review_records")
