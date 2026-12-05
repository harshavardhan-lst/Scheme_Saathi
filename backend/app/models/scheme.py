import uuid
from sqlalchemy import Column, String, Text, Date, DateTime, Boolean
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from app.models.base import Base

class Scheme(Base):
    __tablename__ = "schemes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    scheme_name = Column(String(500), nullable=False, index=True)
    description = Column(Text, nullable=False)
    benefits = Column(Text, nullable=False)
    documents = Column(JSONB, nullable=False, default=list)
    application_link = Column(String(1000), nullable=True)
    state = Column(String(100), nullable=False, default="Central")
    deadline = Column(Date, nullable=True)
    source_title = Column(String(500), nullable=True)
    issuing_authority = Column(String(300), nullable=True)
    source_url = Column(String(1000), nullable=True)
    publication_date = Column(Date, nullable=True)
    source_language = Column(String(10), nullable=True)
    source_verified = Column(Boolean, nullable=False, default=False)
    eligibility = Column(JSONB, nullable=False, default=dict)

    # AI-simplified text cache (keyed per language inside JSON)
    simplified_cache = Column(JSONB, nullable=True, default=dict)

    # Keep the existing scheme embedding column compatible with deployed JSONB schemas.
    embedding = Column(JSONB, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
