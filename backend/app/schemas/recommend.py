from typing import Optional
from datetime import date
from pydantic import BaseModel
from app.schemas.chat import SourceCitation


class RecommendationItem(BaseModel):
    scheme_id: str
    scheme_name: str
    score: float
    status: str
    explanation: str
    reasons: list[str]
    missing_fields: list[str]
    deadline: Optional[date]
    state: str
    benefits: str
    source: SourceCitation | None = None


class RecommendResponse(BaseModel):
    recommendations: list[RecommendationItem]
