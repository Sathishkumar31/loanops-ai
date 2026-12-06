import uuid

from sqlalchemy import Column, String, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy import (
    Column,
    String,
    DateTime,
    Text,
    UniqueConstraint,
)

from backend.app.database.base import Base

class Customer(Base):
    __tablename__ = "customers"

    customer_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    full_name = Column(String(150), nullable=False)

    email = Column(String(255), unique=True, nullable=True)

    employment_type = Column(String(50), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

class ProcessedEvent(Base):
    __tablename__ = "processed_events"

    event_id = Column(UUID(as_uuid=True), primary_key=True)
    event_type = Column(String(100), nullable=False)
    processed_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )


import uuid

from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func


class HumanReviewRecord(Base):
    __tablename__ = "human_review_records"

    __table_args__ = (
        UniqueConstraint(
            "thread_id",
            "review_stage",
            name="uq_human_review_thread_stage",
        ),
    )

    review_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    loan_id = Column(String(100), nullable=False, index=True)
    thread_id = Column(String(200), nullable=False)
    review_stage = Column(String(50), nullable=False)

    decision = Column(String(50), nullable=False)
    reason = Column(Text, nullable=False)

    reviewed_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
