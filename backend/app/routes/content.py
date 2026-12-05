from datetime import date
from typing import Literal

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.user import User
from app.schemas.content import (
    AdminAccessResponse,
    ContentExplainRequest,
    ContentExplainResponse,
    ContentSearchResponse,
    ContentSourceResponse,
    ContentUploadResponse,
)
from app.services import content_service
from app.utils.dependencies import get_admin_user, get_current_user

router = APIRouter(tags=["Content"])


@router.get("/content/search", response_model=ContentSearchResponse)
def search_content(
    q: str | None = Query(None, min_length=1, max_length=200),
    content_type: Literal["scheme", "notice", "policy", "rights"] | None = None,
    limit: int = Query(20, ge=1, le=50),
    db: Session = Depends(get_db),
):
    sources = content_service.search_sources(db, query=q, content_type=content_type, limit=limit)
    return {
        "data": [content_service.source_response(source) for source in sources],
        "total": len(sources),
    }


@router.get("/content/notices", response_model=list[ContentSourceResponse])
def recent_notices(
    limit: int = Query(5, ge=1, le=20),
    db: Session = Depends(get_db),
):
    sources = content_service.search_sources(db, content_type="notice", limit=limit)
    return [content_service.source_response(source) for source in sources]


@router.post("/content/{source_id}/explain", response_model=ContentExplainResponse)
def explain_content(
    source_id: str,
    body: ContentExplainRequest,
    db: Session = Depends(get_db),
):
    source, explanation, truncated = content_service.explain_source(
        db, source_id, body.language, body.mode
    )
    return {
        "source": content_service.source_response(source),
        "explanation": explanation,
        "language": body.language,
        "mode": body.mode,
        "truncated": truncated,
    }


@router.get("/admin/access", response_model=AdminAccessResponse)
def check_admin_access(current_user: User = Depends(get_current_user)):
    from app.utils.dependencies import admin_email_allowlist

    return {"is_admin": current_user.email.casefold() in admin_email_allowlist()}


@router.post("/admin/sources", response_model=ContentUploadResponse, status_code=201)
async def upload_source(
    title: str = Form(..., min_length=3, max_length=500),
    content_type: Literal["scheme", "notice", "policy", "rights"] = Form(...),
    source_language: Literal["en", "hi", "te"] = Form(...),
    issuing_authority: str | None = Form(None, max_length=300),
    official_url: str | None = Form(None, max_length=1000),
    publication_date: date | None = Form(None),
    is_verified: bool = Form(False),
    file: UploadFile = File(...),
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    data = await file.read(content_service.MAX_UPLOAD_BYTES + 1)
    source, chunks_indexed = content_service.ingest_source(
        db,
        filename=file.filename or "",
        mime_type=file.content_type or "",
        data=data,
        content_type=content_type,
        title=title.strip(),
        issuing_authority=issuing_authority.strip() if issuing_authority else None,
        official_url=official_url.strip() if official_url else None,
        publication_date=publication_date,
        source_language=source_language,
        is_verified=is_verified,
        verified_by=admin.email,
    )
    return {
        "source": content_service.source_response(source),
        "chunks_indexed": chunks_indexed,
    }
