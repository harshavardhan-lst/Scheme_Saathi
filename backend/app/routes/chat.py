from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.user import User
from app.schemas.chat import ChatRequest, ChatResponse
from app.services import chat_service
from app.utils.dependencies import get_current_user

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("", response_model=ChatResponse)
def chat(
    body: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    answer, scheme_refs, sources = chat_service.handle_chat(
        db, current_user, body.message, language=body.language, mode=body.mode
    )
    return ChatResponse(
        answer=answer,
        scheme_refs=[str(sid) for sid in scheme_refs],
        sources=sources,
        language=body.language or current_user.language_pref or "en",
        disclaimer="This information is indicative. Confirm eligibility and legal information on the official portal.",
    )


@router.get("/history")
def chat_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    history = chat_service.get_chat_history(db, str(current_user.id))
    return [
        {
            "id": str(item.id),
            "question": item.question,
            "answer": item.answer,
            "scheme_refs": [str(ref) for ref in (item.scheme_refs or [])],
            "sources": item.source_refs or [],
            "timestamp": item.timestamp,
            "language": current_user.language_pref or "en",
        }
        for item in history
    ]
