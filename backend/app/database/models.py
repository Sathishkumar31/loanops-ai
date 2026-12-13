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
import uuid

from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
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
    status = Column(
        String(30),
        nullable=False,
        default="received",
        server_default="completed",
    )
    processing_token = Column(
        UUID(as_uuid=True),
        nullable=True,
        index=False,
    )
    loan_id = Column(String(100), nullable=True)
    error_message = Column(Text, nullable=True)
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

class HumanReviewRecord(Base):
    __tablename__ = "human_review_records"

    __table_args__ = (
        UniqueConstraint(
            "thread_id",
            "review_stage",
            name="uq_pending_approval_thread_stage",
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


class PendingApproval(Base):
    __tablename__ = "pending_approvals"

    approval_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    loan_id = Column(
    String(100),
    nullable=False,
    index=True,
    )

    customer_id = Column(String(100), nullable=False)
    thread_id = Column(String(200), nullable=False)
    review_stage = Column(String(50), nullable=False)

    review_payload = Column(
        JSONB,
        nullable=False,
    )

    status = Column(
        String(30),
        nullable=False,
        default="pending",
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    resolved_at = Column(
        DateTime(timezone=True),
        nullable=True,
    )


class InvestigationCase(Base):
    __tablename__ = "investigation_cases"

    case_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    loan_id = Column(String(100), nullable=False, index=True)
    customer_id = Column(String(100), nullable=False)

    investigation_type = Column(String(100), nullable=False)
    status = Column(String(30), nullable=False, default="open")
    severity = Column(String(20), nullable=False, default="medium")

    findings = Column(JSONB, nullable=False, default=list)
    summary = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


class ExceptionRecord(Base):
    __tablename__ = "exception_records"

    exception_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    loan_id = Column(String(100), nullable=False, index=True)
    case_id = Column(
        UUID(as_uuid=True),
        nullable=True,
    )

    exception_type = Column(String(100), nullable=False)
    severity = Column(String(20), nullable=False)
    status = Column(String(30), nullable=False, default="open")

    description = Column(Text, nullable=False)
    resolution = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    resolved_at = Column(DateTime(timezone=True), nullable=True)
