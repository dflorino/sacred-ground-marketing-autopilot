"""Application-level spending controls. Phase One authorization is $0."""

from __future__ import annotations

from typing import Any, Dict

from .profiles import engine_config


class SpendBlocked(RuntimeError):
    pass


def spend_limits() -> Dict[str, Any]:
    cfg = engine_config()
    return {
        "billable_generation_authorized_usd": float(cfg.get("billable_generation_authorized_usd") or 0),
        "max_cost_per_image_usd": float(cfg.get("max_cost_per_image_usd") or 0),
        "max_cost_per_video_usd": float(cfg.get("max_cost_per_video_usd") or 0),
        "max_cost_per_shot_usd": float(cfg.get("max_cost_per_shot_usd") or 0),
        "max_cost_per_campaign_usd": float(cfg.get("max_cost_per_campaign_usd") or 0),
        "max_daily_expenditure_usd": float(cfg.get("max_daily_expenditure_usd") or 0),
        "max_monthly_expenditure_usd": float(cfg.get("max_monthly_expenditure_usd") or 0),
        "max_generation_attempts": int(cfg.get("max_generation_attempts") or 0),
        "max_regeneration_attempts": int(cfg.get("max_regeneration_attempts") or 0),
        "max_concurrent_billable_jobs": int(cfg.get("max_concurrent_billable_jobs") or 0),
        "kling_price_verified": bool(cfg.get("kling_price_verified")),
        "kling_price_per_second_usd": cfg.get("kling_price_per_second_usd"),
        "topview_allowed": bool(cfg.get("topview_allowed")),
    }


def preview_billable_request(
    *,
    campaign: str,
    shot: str,
    provider: str,
    model: str,
    duration_s: float,
    resolution: str,
    estimated_cost_usd: float,
    campaign_spent_usd: float = 0.0,
) -> Dict[str, Any]:
    limits = spend_limits()
    remaining = limits["billable_generation_authorized_usd"] - campaign_spent_usd
    return {
        "campaign": campaign,
        "shot": shot,
        "provider": provider,
        "model": model,
        "duration_s": duration_s,
        "resolution": resolution,
        "estimated_cost_usd": estimated_cost_usd,
        "campaign_spent_usd": campaign_spent_usd,
        "remaining_authorized_usd": remaining,
        "authorized": False,
        "reason": "billable_generation_authorization_is_zero",
    }


def authorize_billable_request(**kwargs: Any) -> Dict[str, Any]:
    preview = preview_billable_request(**kwargs)
    raise SpendBlocked(
        "Billable generation is blocked. Authorization is $0. "
        f"Preview: {preview}"
    )


def monthly_cost_scenarios() -> Dict[str, Any]:
    """Planning table only. Kling unit price remains unverified."""
    return {
        "kling_price_verified": False,
        "note": "The old $0.11/s Kling figure is unverified. These rows stay blank until Phase Two confirms live pricing.",
        "scenarios": [
            {"name": "one_generation_per_morning", "paid_shots_per_morning": 1},
            {"name": "two_generations_per_morning", "paid_shots_per_morning": 2},
            {"name": "three_generations_per_morning", "paid_shots_per_morning": 3},
            {"name": "four_generations_per_morning", "paid_shots_per_morning": 4},
            {"name": "hybrid_local_plus_ai", "paid_shots_per_morning": "varies"},
            {"name": "premium_plus_local_mornings", "paid_shots_per_morning": "varies"},
        ],
        "includes": [
            "failed_attempts",
            "revisions",
            "still_creation",
            "upscaling",
            "audio_where_applicable",
        ],
        "authorized_spend_usd": 0,
    }
