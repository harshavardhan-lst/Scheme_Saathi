"""
Deterministic rule-based eligibility engine.
Pure functions — no database calls, no external API calls.
Fully unit-testable in isolation.
"""
import logging
from typing import Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)

PROFILE_LABELS = {
    "age": "age",
    "income": "annual household income",
    "occupation": "occupation",
    "state": "state",
    "district": "district",
    "category": "social category",
    "disability": "disability status",
    "gender": "gender",
    "family_size": "family size",
    "dependents_count": "number of dependents",
    "household_type": "household type",
}


@dataclass
class EligibilityResult:
    scheme_id: str
    scheme_name: str
    status: str
    eligible: bool
    score: float
    explanation: str
    reasons: list[str]
    missing_fields: list[str]
    deadline: Any
    state: str
    benefits: str
    source: dict | None = None


def evaluate_scheme(profile: dict, scheme_id: str, scheme_name: str,
                    eligibility: dict, deadline, state: str, benefits: str,
                    source: dict | None = None) -> EligibilityResult:
    """
    Evaluate supported objective rules. Missing facts yield "possibly_eligible";
    a known rule failure yields "not_eligible".
    """
    rules = eligibility if isinstance(eligibility, dict) else {}
    if not isinstance(eligibility, dict):
        logger.warning("Eligibility rules for scheme '%s' are not an object", scheme_name)

    reasons: list[str] = []
    missing: set[str] = set()
    failed: list[str] = []
    known_rules = {
        "min_age", "max_age", "max_income", "occupation", "states", "districts",
        "category", "disability_required", "gender", "min_family_size",
        "max_family_size", "min_dependents", "household_type",
    }
    if not rules:
        missing.add("scheme eligibility conditions")
    for unsupported in set(rules) - known_rules:
        logger.warning("Unsupported eligibility rule '%s' for scheme '%s'", unsupported, scheme_name)
        missing.add(f"scheme condition: {unsupported}")
    if not isinstance(eligibility, dict):
        missing.add("valid scheme eligibility conditions")

    def compare(field: str, predicate, success: str, failure: str) -> None:
        value = profile.get(field)
        if value is None or value == "":
            missing.add(PROFILE_LABELS[field])
        elif predicate(value):
            reasons.append(success)
        else:
            failed.append(failure)

    min_age = rules.get("min_age")
    max_age = rules.get("max_age")
    if min_age is not None or max_age is not None:
        min_age_label = min_age if min_age is not None else 0
        max_age_label = max_age if max_age is not None else "no upper limit"
        compare(
            "age",
            lambda value: (min_age is None or value >= min_age) and (max_age is None or value <= max_age),
            f"Age meets the scheme range ({min_age_label}–{max_age_label} years).",
            f"Age is outside the scheme range ({min_age_label}–{max_age_label} years).",
        )

    max_income = rules.get("max_income")
    if max_income is not None:
        compare(
            "income", lambda value: value <= max_income,
            f"Income is within the stated limit of ₹{max_income:,}.",
            f"Income exceeds the stated limit of ₹{max_income:,}.",
        )

    for rule_key, profile_key, label in (
        ("occupation", "occupation", "occupation"),
        ("states", "state", "state"),
        ("districts", "district", "district"),
        ("category", "category", "social category"),
    ):
        allowed = rules.get(rule_key) or []
        if allowed:
            allowed = allowed if isinstance(allowed, list) else [allowed]
            compare(
                profile_key,
                lambda value, allowed=allowed: value.casefold() in {str(item).casefold() for item in allowed},
                f"{label.capitalize()} matches the stated criteria.",
                f"{label.capitalize()} does not match the stated criteria.",
            )

    required_gender = rules.get("gender")
    if required_gender:
        compare(
            "gender",
            lambda value: value.casefold() == str(required_gender).casefold(),
            "Gender matches the stated criteria.",
            "Gender does not match the stated criteria.",
        )

    if rules.get("disability_required") is True:
        compare(
            "disability",
            bool,
            "Disability status matches the stated criteria.",
            "The scheme requires a disability status that is not present in the profile.",
        )

    for rule_key, profile_key, operator, label in (
        ("min_family_size", "family_size", "min", "family size"),
        ("max_family_size", "family_size", "max", "family size"),
        ("min_dependents", "dependents_count", "min", "number of dependents"),
    ):
        threshold = rules.get(rule_key)
        if threshold is not None:
            predicate = (lambda value, threshold=threshold: value >= threshold) if operator == "min" else (lambda value, threshold=threshold: value <= threshold)
            compare(
                profile_key, predicate,
                f"{label.capitalize()} meets the stated criteria.",
                f"{label.capitalize()} does not meet the stated criteria.",
            )

    household_types = rules.get("household_type") or []
    if household_types:
        allowed = household_types if isinstance(household_types, list) else [household_types]
        compare(
            "household_type",
            lambda value: value.casefold() in {str(item).casefold() for item in allowed},
            "Household type matches the stated criteria.",
            "Household type does not match the stated criteria.",
        )

    if not reasons and not failed and not missing:
        missing.add("scheme eligibility conditions")

    if failed:
        status = "not_eligible"
        explanation = "The available profile information does not meet one or more listed conditions."
    elif missing:
        status = "possibly_eligible"
        explanation = "Eligibility is not yet clear. Add the missing profile details to check the listed conditions."
    else:
        status = "eligible"
        explanation = "The available profile information matches the listed conditions."

    return EligibilityResult(
        scheme_id=scheme_id,
        scheme_name=scheme_name,
        status=status,
        eligible=status == "eligible",
        score=round(0.6 + min(len(reasons) * 0.03, 0.3), 2) if status == "eligible" else 0.0,
        explanation=explanation,
        reasons=reasons + failed,
        missing_fields=sorted(missing),
        deadline=deadline,
        state=state,
        benefits=benefits,
        source=source,
    )


def evaluate(profile: dict, schemes: list) -> list[EligibilityResult]:
    """
    Evaluate all schemes against a user profile and return ranked eligible matches.
    Returns eligible and possibly eligible matches; known failures are omitted.
    Results sort eligible matches before possible matches.
    """
    results = []
    for scheme in schemes:
        result = evaluate_scheme(
            profile=profile,
            scheme_id=str(scheme.id),
            scheme_name=scheme.scheme_name,
            eligibility=scheme.eligibility or {},
            deadline=scheme.deadline,
            state=scheme.state,
            benefits=scheme.benefits,
            source={
                "id": str(scheme.id),
                "title": scheme.source_title or scheme.scheme_name,
                "content_type": "scheme",
                "issuing_authority": scheme.issuing_authority,
                "url": scheme.source_url,
                "publication_date": scheme.publication_date.isoformat() if scheme.publication_date else None,
                "source_language": scheme.source_language,
                "is_verified": bool(scheme.source_verified),
            },
        )
        if result.status != "not_eligible":
            results.append(result)

    # Sort: descending score, then nearer deadline (None = open-ended → rank lower)
    def sort_key(r: EligibilityResult):
        deadline_rank = r.deadline.toordinal() if r.deadline else 9999999
        return (r.status != "eligible", -r.score, deadline_rank)

    results.sort(key=sort_key)
    return results
