"""100-point creative score. Separate from technical validation and Founder approval."""

from __future__ import annotations

from typing import Any, Dict, Mapping

CATEGORIES = [
    "originality",
    "scroll_stopping",
    "visual_sophistication",
    "motion_potential",
    "emotional_or_humorous_impact",
    "brand_relevance",
    "practitioner_relevance",
    "shareability",
    "replay_potential",
    "readability",
]


class ScoreError(ValueError):
    pass


def score_concept(scores: Mapping[str, Any], justifications: Mapping[str, str]) -> Dict[str, Any]:
    missing = [c for c in CATEGORIES if c not in scores]
    if missing:
        raise ScoreError(f"missing_scores:{','.join(missing)}")
    total = 0
    detail = {}
    for cat in CATEGORIES:
        value = int(scores[cat])
        if value < 1 or value > 10:
            raise ScoreError(f"score_out_of_range:{cat}")
        reason = str(justifications.get(cat) or "").strip()
        if len(reason) < 8:
            raise ScoreError(f"justification_required:{cat}")
        total += value
        detail[cat] = {"score": value, "justification": reason}
    threshold = 85
    return {
        "total": total,
        "threshold": threshold,
        "passes_internal_screen": total >= threshold,
        "founder_approved": False,
        "publish_authorized": False,
        "technical_validation": None,
        "categories": detail,
        "note": "An 85-point score is an internal screen, not publication approval.",
    }
