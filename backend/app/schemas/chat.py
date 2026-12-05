from typing import Literal
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str
    language: Literal["en", "hi", "te"] | None = None
    mode: Literal["concise", "detailed"] = "concise"


class SourceCitation(BaseModel):
    id: str
    title: str
    content_type: str
    issuing_authority: str | None = None
    url: str | None = None
    publication_date: str | None = None
    source_language: str | None = None
    is_verified: bool
    excerpt: str | None = None


class ChatResponse(BaseModel):
    answer: str
    scheme_refs: list[str]
    sources: list[SourceCitation] = Field(default_factory=list)
    language: str
    disclaimer: str
