import uuid

from sqlalchemy import Boolean, Column, Date, DateTime, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func

from app.models.base import Base


class ContentSource(Base):
    __tablename__ = "content_sources"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    content_type = Column(String(20), nullable=False, index=True)
    title = Column(String(500), nullable=False)
    issuing_authority = Column(String(300), nullable=True)
    official_url = Column(String(1000), nullable=True)
    publication_date = Column(Date, nullable=True)
    source_language = Column(String(10), nullable=False)
    filename = Column(String(255), nullable=True)
    content_text = Column(Text, nullable=False)
    content_hash = Column(String(64), nullable=False, index=True)
    is_verified = Column(Boolean, nullable=False, default=False, index=True)
    verified_by = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
