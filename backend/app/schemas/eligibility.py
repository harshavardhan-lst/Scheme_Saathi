from pydantic import BaseModel
from typing import Literal
from app.schemas.chat import SourceCitation


class EligibilityRequest(BaseModel):
    scheme_id: str


class EligibilityResponse(BaseModel):
    scheme_id: str
    eligible: bool
    status: Literal["eligible", "possibly_eligible", "not_eligible"]
    explanation: str
    reasons: list[str]
    missing_fields: list[str]
    source: SourceCitation | None = None


class ExplainRequest(BaseModel):
    scheme_id: str
    language: Literal["en", "hi", "te"] = "en"
    mode: Literal["concise", "detailed"] = "concise"


class ExplainResponse(BaseModel):
    scheme_id: str
    language: str
    simplified_eligibility: str
    simplified_benefits: str
    source: SourceCitation | None = None
