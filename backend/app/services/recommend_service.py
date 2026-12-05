from sqlalchemy.orm import Session
from app.models.user import User
from app.services.scheme_service import get_all_schemes
from app.ai.eligibility_engine import evaluate, EligibilityResult


def get_recommendations(db: Session, user: User) -> list[EligibilityResult]:
    """
    Load schemes and return deterministic eligible/possibly-eligible matches.
    """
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

    schemes = get_all_schemes(db)
    return evaluate(profile, schemes)
