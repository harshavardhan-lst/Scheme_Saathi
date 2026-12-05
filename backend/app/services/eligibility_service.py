import logging
from sqlalchemy.orm import Session
from app.models.user import User
from app.services.scheme_service import get_scheme
from app.ai.eligibility_engine import evaluate_scheme
from app.ai.simplifier import simplify_text


def _scheme_source(scheme) -> dict:
    return {
        "id": str(scheme.id),
        "title": scheme.source_title or scheme.scheme_name,
        "content_type": "scheme",
        "issuing_authority": scheme.issuing_authority,
        "url": scheme.source_url,
        "publication_date": scheme.publication_date.isoformat() if scheme.publication_date else None,
        "source_language": scheme.source_language,
        "is_verified": bool(scheme.source_verified),
    }

logger = logging.getLogger(__name__)


def check_single_scheme(db: Session, user: User, scheme_id: str) -> dict:
    """
    Check eligibility for a single scheme using the deterministic engine.
    The AI never makes the yes/no eligibility claim — only the rule engine does.
    """
    scheme = get_scheme(db, scheme_id)
    profile = {
        "age": user.age,
        "gender": user.gender,
        "income": user.income,
        "occupation": user.occupation,
        "state": user.state,
        "district": user.district,
        "category": user.category,
        "disability": user.disability,
        "family_size": user.family_size,
        "dependents_count": user.dependents_count,
        "household_type": user.household_type,
    }
    result = evaluate_scheme(
        profile=profile,
        scheme_id=str(scheme.id),
        scheme_name=scheme.scheme_name,
        eligibility=scheme.eligibility or {},
        deadline=scheme.deadline,
        state=scheme.state,
        benefits=scheme.benefits,
        source=_scheme_source(scheme),
    )
    return {
        "scheme_id": scheme_id,
        "eligible": result.eligible,
        "status": result.status,
        "explanation": result.explanation,
        "reasons": result.reasons,
        "missing_fields": result.missing_fields,
        "source": _scheme_source(scheme),
    }


def explain_scheme(db: Session, scheme_id: str, language: str = "en", mode: str = "concise") -> dict:
    """
    Return AI-simplified eligibility and benefits text.
    Caches result per scheme_id + language to avoid repeated Gemini calls.
    """
    scheme = get_scheme(db, scheme_id)
    cache_key = f"simplified_eligibility_{language}_{mode}"
    benefits_key = f"simplified_benefits_{language}_{mode}"
    existing_cache = scheme.simplified_cache or {}

    if cache_key not in existing_cache:
        import json
        eligibility_text = json.dumps(scheme.eligibility, indent=2)
        combined_text = f"ELIGIBILITY CRITERIA:\n{eligibility_text}\n\nBENEFITS:\n{scheme.benefits}"
        simplified = simplify_text(combined_text, language=language, mode=mode)
        # Store in cache
        existing_cache[cache_key] = simplified
        logger.info(f"Cached simplification for scheme {scheme_id} in '{language}'")
    else:
        simplified = existing_cache[cache_key]

    simplified_benefits = existing_cache.get(benefits_key)
    if simplified_benefits is None:
        simplified_benefits = simplify_text(scheme.benefits, language=language, mode=mode)
        existing_cache[benefits_key] = simplified_benefits

    scheme.simplified_cache = existing_cache
    db.commit()

    return {
        "scheme_id": scheme_id,
        "language": language,
        "mode": mode,
        "simplified_eligibility": simplified,
        "simplified_benefits": simplified_benefits,
        "source": _scheme_source(scheme),
    }
