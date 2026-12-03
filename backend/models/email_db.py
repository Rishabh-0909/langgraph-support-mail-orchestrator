

from sqlalchemy import Column, String, DateTime, Text, Boolean, Integer
from sqlalchemy.dialects.postgresql import UUID
from database.connection import Base
import uuid


class EmailDB(Base):
    __tablename__ = "emails"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    gmail_message_id = Column(String, unique=True, nullable=True, index=True)

    # Original email
    sender = Column(String, nullable=False)
    recipient = Column(String, nullable=False)
    subject = Column(String, nullable=False)
    body = Column(Text, nullable=False)
    received_at = Column(DateTime, nullable=False)

    # AI classification
    category = Column(String, nullable=True)
    priority = Column(String, nullable=True)
    sentiment = Column(String, nullable=True)

    # AI-generated response
    draft_subject = Column(String, nullable=True)
    generated_email = Column(Text, nullable=True)
    proofreader_feedback = Column(Text, nullable=True)

    # Workflow information
    status = Column(String, default="unprocessed")
    trials = Column(Integer, default=0)
    sendable = Column(Boolean, nullable=True)
    requires_human_review = Column(Boolean, nullable=True)
    retrieved_documents = Column(Text, nullable=True)
