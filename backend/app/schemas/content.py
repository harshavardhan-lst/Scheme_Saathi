from datetime import date
from typing import Literal

from pydantic import BaseModel

ContentType = Literal["scheme", "notice", "policy", "rights"]
SourceLanguage = Literal["en", "hi", "te"]


class ContentSourceResponse(BaseModel):
    id: str
    content_type: str
    title: str
    issuing_authority: str | None
    official_url: str | None
    publication_date: date | None
    source_language: str
    is_verified: bool
    verified_by: str | None
    excerpt: str | None = None


class ContentUploadResponse(BaseModel):
    source: ContentSourceResponse
    chunks_indexed: int


class AdminAccessResponse(BaseModel):
    is_admin: bool


class ContentSearchResponse(BaseModel):
    data: list[ContentSourceResponse]
    total: int


class ContentExplainRequest(BaseModel):
    language: SourceLanguage
    mode: Literal["concise", "detailed"] = "concise"


class ContentExplainResponse(BaseModel):
    source: ContentSourceResponse
    explanation: str
    language: SourceLanguage
    mode: Literal["concise", "detailed"]
    truncated: bool
