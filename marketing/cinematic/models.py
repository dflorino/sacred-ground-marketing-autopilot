"""Model-aware cinematic morning routing.

No exclusive video model. After the Founder review, Premium Grok Imagine 1.5
is preferred. Lite and Veo Lite stay available for secondary or specific work.
Permanent monthly counts stay flexible. Existing footage is searched first.
"""

from __future__ import annotations

import calendar
import json
import os
from typing import Any, Dict, List, Optional

from marketing.paths import CONFIG_DIR

MODELS_PATH = os.path.join(CONFIG_DIR, "cinematic_models.json")

CONCEPT_CLASSES = (
    "photographic_realism",
    "human_character_continuity",
    "complex_transformations",
    "sophisticated_cinematic_movement",
    "simpler_controlled_motion",
    "object_animation",
    "less_complicated_transformations",
    "environmental_movement",
    "abstract_visual_effects",
    "surreal_objects",
    "atmospheric_sequences",
)


def load_models() -> Dict[str, Any]:
    if not os.path.isfile(MODELS_PATH):
        return {
            "status": "comparison_required",
            "exclusive_video_model": None,
            "permanent_allocation_locked": False,
            "comparison_authorized": False,
        }
    with open(MODELS_PATH, encoding="utf-8") as fh:
        return json.load(fh)


def month_day_count(year: int, month: int) -> int:
    return int(calendar.monthrange(int(year), int(month))[1])


def six_second_planning_cost(model_key: str) -> float:
    models = (load_models().get("models") or {}).get(model_key) or {}
    if model_key == "veo_3_1_lite":
        return float(models.get("six_second_1080p_silent_planning_usd") or 0)
    return float(models.get("six_second_1080p_planning_usd") or 0)


def proposed_allocation_cost(allocation: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    cfg = load_models()
    alloc = allocation or cfg.get("proposed_monthly_allocation") or {}
    still_unit = 0.08
    premium_n = int(alloc.get("premium_grok_imagine_campaigns") or 0)
    lite_n = int(alloc.get("grok_imagine_lite_campaigns") or 0)
    veo_n = int(alloc.get("veo_3_1_lite_campaigns") or 0)
    still_n = alloc.get("planning_stills")
    if still_n is True:
        still_n = premium_n + lite_n + veo_n
    still_n = int(still_n or 0)
    premium = round(premium_n * six_second_planning_cost("grok_imagine_1_5"), 2)
    lite = round(lite_n * six_second_planning_cost("grok_imagine_1_5_lite"), 2)
    veo = round(veo_n * six_second_planning_cost("veo_3_1_lite"), 2)
    stills = round(still_n * still_unit, 2)
    subtotal = round(premium + lite + veo + stills, 2)
    reserve = round(50.0 - subtotal, 2)
    return {
        "premium_usd": premium,
        "lite_usd": lite,
        "veo_lite_usd": veo,
        "stills_usd": stills,
        "stills_included": True,
        "subtotal_usd": subtotal,
        "revision_reserve_usd": reserve,
        "monthly_ceiling_usd": 50.0,
        "fits_ceiling": subtotal <= 50.0 and reserve >= 0,
    }


def candidate_models_for(concept_class: str) -> List[str]:
    cfg = load_models()
    found: List[str] = []
    for key, model in (cfg.get("models") or {}).items():
        intended = model.get("intended_for") or []
        if concept_class in intended:
            found.append(key)
    return found


def recommend_model(concept_class: str) -> Dict[str, Any]:
    cfg = load_models()
    if cfg.get("exclusive_video_model"):
        return {
            "ok": False,
            "reason": "exclusive_video_model_forbidden",
            "model": None,
        }
    reviewed = cfg.get("status") in ("comparison_reviewed", "comparison_complete")
    if not reviewed:
        return {
            "ok": False,
            "reason": "comparison_required",
            "concept_class": concept_class,
            "candidates": candidate_models_for(concept_class) or list((cfg.get("models") or {}).keys()),
            "model": None,
            "rule": cfg.get("selection_rule"),
        }
    preferred = cfg.get("preferred_video_model") or "x-ai/grok-imagine-video-1.5"
    return {
        "ok": True,
        "reason": "preferred_premium_after_founder_review",
        "concept_class": concept_class,
        "model": preferred,
        "exclusive": False,
        "secondary_model": cfg.get("secondary_video_model"),
        "specific_assignment_model": cfg.get("specific_assignment_video_model"),
        "search_existing_footage_first": True,
        "permanent_allocation_locked": bool(cfg.get("permanent_allocation_locked")),
        "rule": cfg.get("selection_rule"),
    }


def comparison_status() -> Dict[str, Any]:
    cfg = load_models()
    return {
        "status": cfg.get("status"),
        "exclusive_video_model": cfg.get("exclusive_video_model"),
        "preferred_video_model": cfg.get("preferred_video_model"),
        "permanent_allocation_locked": bool(cfg.get("permanent_allocation_locked")),
        "comparison_authorized": bool(cfg.get("comparison_authorized")),
        "comparison_primary_usd": cfg.get("comparison_primary_usd"),
        "comparison_max_combined_usd": cfg.get("comparison_max_combined_usd"),
        "proposed_allocation": cfg.get("proposed_monthly_allocation"),
        "proposed_allocation_cost": proposed_allocation_cost(),
        "january_2027_days": month_day_count(2027, 1),
        "february_2027_days": month_day_count(2027, 2),
    }
