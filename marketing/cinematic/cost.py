"""Application-level spending controls.

Engine-wide authorization stays $0 unless a named campaign has its own
bounded Founder authorization. Unlimited spend is never allowed.
"""

from __future__ import annotations

import json
import os
from datetime import datetime
from typing import Any, Dict, Optional
from zoneinfo import ZoneInfo

from marketing.paths import ROOT

from .campaign_files import campaign_json_path, load_campaign
from .preproduction import preproduction_ready
from .profiles import engine_config

CHICAGO = ZoneInfo("America/Chicago")
LEDGER_PATH = os.path.join(ROOT, "data", "cinematic", "spend-ledger.json")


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
        "max_cost_per_comparison_usd": float(cfg.get("max_cost_per_comparison_usd") or 0),
        "max_daily_expenditure_usd": float(cfg.get("max_daily_expenditure_usd") or 0),
        "max_monthly_expenditure_usd": float(cfg.get("max_monthly_expenditure_usd") or 0),
        "january_6_experimental_cap_usd": float(cfg.get("january_6_experimental_cap_usd") or 0),
        "expense_month_follows_incurred_date": bool(cfg.get("expense_month_follows_incurred_date", True)),
        "carry_unused_monthly_funds": bool(cfg.get("carry_unused_monthly_funds")),
        "max_generation_attempts": int(cfg.get("max_generation_attempts") or 0),
        "max_regeneration_attempts": int(cfg.get("max_regeneration_attempts") or 0),
        "max_concurrent_billable_jobs": int(cfg.get("max_concurrent_billable_jobs") or 0),
        "kling_price_verified": bool(cfg.get("kling_price_verified")),
        "kling_price_per_second_usd": cfg.get("kling_price_per_second_usd"),
        "topview_allowed": bool(cfg.get("topview_allowed")),
        "veo_price_per_second_usd": cfg.get("veo_price_per_second_usd"),
        "veo_price_verified": bool(cfg.get("veo_price_verified")),
        "video_model": cfg.get("video_model"),
        "exclusive_video_model": cfg.get("exclusive_video_model"),
        "model_aware_selection": bool(cfg.get("model_aware_selection")),
        "creative_score_threshold": int(cfg.get("creative_score_threshold") or 85),
        "paid_cinematic_score_threshold": int(cfg.get("paid_cinematic_score_threshold") or 95),
        "paid_preproduction_required": bool(cfg.get("paid_preproduction_required", True)),
    }


def _campaign_file(campaign: str) -> Optional[str]:
    return campaign_json_path(campaign)


def campaign_authorization(campaign: str) -> Dict[str, Any]:
    empty = {
        "campaign": campaign,
        "kind": None,
        "authorized_usd": 0.0,
        "max_cost_per_video_usd": 0.0,
        "max_cost_per_shot_usd": 0.0,
        "max_generation_attempts": 0,
        "max_concurrent_billable_jobs": 0,
        "founder_spend_approved": False,
    }
    data = load_campaign(campaign)
    if not data:
        return empty
    spend = data.get("spend") or {}
    return {
        "campaign": data.get("campaign_id") or campaign,
        "kind": data.get("kind"),
        "authorized_usd": float(spend.get("authorized_usd") or 0),
        "max_cost_per_video_usd": float(spend.get("max_cost_per_video_usd") or 0),
        "max_cost_per_shot_usd": float(spend.get("max_cost_per_shot_usd") or 0),
        "max_generation_attempts": int(spend.get("max_generation_attempts") or 0),
        "max_concurrent_billable_jobs": int(spend.get("max_concurrent_billable_jobs") or 0),
        "founder_spend_approved": bool(spend.get("founder_spend_approved")),
        "further_generation_authorized": bool(spend.get("further_generation_authorized", True)),
        "model": spend.get("model"),
        "resolution": spend.get("resolution"),
        "generate_audio": bool(spend.get("generate_audio")),
    }


def load_ledger() -> Dict[str, Any]:
    if not os.path.isfile(LEDGER_PATH):
        return {"campaigns": {}, "jobs": []}
    with open(LEDGER_PATH, encoding="utf-8") as fh:
        return json.load(fh)


def save_ledger(ledger: Dict[str, Any]) -> None:
    os.makedirs(os.path.dirname(LEDGER_PATH), exist_ok=True)
    with open(LEDGER_PATH, "w", encoding="utf-8") as fh:
        json.dump(ledger, fh, indent=2)
        fh.write("\n")


def campaign_spent_usd(campaign: str) -> float:
    ledger = load_ledger()
    camp = (ledger.get("campaigns") or {}).get(campaign) or {}
    return float(camp.get("spent_usd") or 0)


BILLED_STATUSES = (
    "completed",
    "submitted",
    "failed_billed",
    "still",
    "pending",
    "reserved",
    "rejected_billed",
)


def _job_expense_stamp(job: Dict[str, Any]) -> str:
    return str(job.get("expense_date") or job.get("at") or "")


def _job_billed_usd(job: Dict[str, Any]) -> float:
    billed = job.get("actual_cost_usd")
    if billed is None:
        billed = job.get("estimated_cost_usd") or 0
    return float(billed)


def monthly_spent_usd(when: Optional[datetime] = None) -> float:
    stamp = when or datetime.now(CHICAGO)
    prefix = stamp.strftime("%Y-%m")
    total = 0.0
    for job in load_ledger().get("jobs") or []:
        if not _job_expense_stamp(job).startswith(prefix):
            continue
        if job.get("status") not in BILLED_STATUSES:
            continue
        total += _job_billed_usd(job)
    return round(total, 4)


def daily_spent_usd(when: Optional[datetime] = None) -> float:
    stamp = when or datetime.now(CHICAGO)
    prefix = stamp.strftime("%Y-%m-%d")
    total = 0.0
    for job in load_ledger().get("jobs") or []:
        if not _job_expense_stamp(job).startswith(prefix):
            continue
        if job.get("status") not in BILLED_STATUSES:
            continue
        total += _job_billed_usd(job)
    return round(total, 4)


def pending_reserved_usd() -> float:
    total = 0.0
    for job in load_ledger().get("jobs") or []:
        if job.get("status") in ("submitted", "pending", "reserved"):
            total += _job_billed_usd(job)
    return round(total, 4)


def remaining_monthly_usd(when: Optional[datetime] = None) -> float:
    cap = float(spend_limits().get("max_monthly_expenditure_usd") or 0)
    return round(max(0.0, cap - monthly_spent_usd(when)), 4)


def record_spend(
    *,
    campaign: str,
    shot: str,
    model: str,
    job_id: str,
    estimated_cost_usd: float,
    actual_cost_usd: Optional[float] = None,
    status: str,
) -> Dict[str, Any]:
    ledger = load_ledger()
    campaigns = ledger.setdefault("campaigns", {})
    camp = campaigns.setdefault(campaign, {"spent_usd": 0.0, "attempts": 0})
    billed = float(actual_cost_usd if actual_cost_usd is not None else estimated_cost_usd)
    if status in ("completed", "submitted", "failed_billed"):
        camp["spent_usd"] = round(float(camp.get("spent_usd") or 0) + billed, 4)
    camp["attempts"] = int(camp.get("attempts") or 0) + 1
    now = datetime.now(CHICAGO)
    ledger.setdefault("jobs", []).append(
        {
            "at": now.isoformat(),
            "expense_date": now.strftime("%Y-%m-%d"),
            "campaign": campaign,
            "campaign_publish_date": campaign.replace("cinematic-morning-", ""),
            "shot": shot,
            "model": model,
            "job_id": job_id,
            "estimated_cost_usd": estimated_cost_usd,
            "actual_cost_usd": actual_cost_usd,
            "status": status,
        }
    )
    save_ledger(ledger)
    return camp


def finalize_job(
    job_id: str,
    *,
    status: str,
    actual_cost_usd: Optional[float] = None,
) -> Dict[str, Any]:
    ledger = load_ledger()
    for job in ledger.get("jobs") or []:
        if str(job.get("job_id") or "") != str(job_id):
            continue
        old = _job_billed_usd(job) if job.get("status") in BILLED_STATUSES else 0.0
        if actual_cost_usd is not None:
            job["actual_cost_usd"] = float(actual_cost_usd)
        job["status"] = status
        new = _job_billed_usd(job) if status in BILLED_STATUSES else 0.0
        camp = ledger.setdefault("campaigns", {}).setdefault(
            job.get("campaign") or "", {"spent_usd": 0.0, "attempts": 0}
        )
        camp["spent_usd"] = round(float(camp.get("spent_usd") or 0) + (new - old), 4)
        save_ledger(ledger)
        return job
    raise KeyError(f"unknown_job:{job_id}")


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
    camp = campaign_authorization(campaign)
    engine_auth = float(limits["billable_generation_authorized_usd"] or 0)
    monthly_cap = float(limits["max_monthly_expenditure_usd"] or 0)
    camp_auth = float(camp.get("authorized_usd") or 0)
    campaign_cap = float(limits.get("max_cost_per_campaign_usd") or 0)
    comparison_cap = float(limits.get("max_cost_per_comparison_usd") or 0)
    if camp.get("founder_spend_approved"):
        authorized_total = camp_auth
        if camp.get("kind") == "model_comparison":
            if comparison_cap > 0:
                authorized_total = min(authorized_total, comparison_cap) if authorized_total > 0 else comparison_cap
        elif campaign_cap > 0:
            authorized_total = min(authorized_total, campaign_cap) if authorized_total > 0 else campaign_cap
    else:
        authorized_total = engine_auth
    if monthly_cap > 0 and authorized_total > 0:
        authorized_total = min(authorized_total, monthly_cap)
    spent = campaign_spent_usd if campaign_spent_usd else campaign_spent_from_ledger(campaign)
    month_spent = monthly_spent_usd()
    remaining_campaign = authorized_total - spent
    remaining_month = (monthly_cap - month_spent) if monthly_cap > 0 else remaining_campaign
    remaining = min(remaining_campaign, remaining_month) if monthly_cap > 0 else remaining_campaign
    concurrent = int(camp.get("max_concurrent_billable_jobs") or limits["max_concurrent_billable_jobs"] or 0)
    pending_jobs = [
        job
        for job in load_ledger().get("jobs") or []
        if job.get("status") in ("submitted", "pending", "reserved")
    ]
    max_video = float(camp.get("max_cost_per_video_usd") or limits["max_cost_per_video_usd"] or 0)
    max_shot = float(camp.get("max_cost_per_shot_usd") or limits["max_cost_per_shot_usd"] or 0)
    max_attempts = int(camp.get("max_generation_attempts") or limits["max_generation_attempts"] or 0)
    attempts = int(((load_ledger().get("campaigns") or {}).get(campaign) or {}).get("attempts") or 0)
    reason = None
    authorized = True
    if limits.get("topview_allowed") is False and "topview" in (provider + model).lower():
        authorized = False
        reason = "topview_forbidden_for_morning_engine"
    elif camp.get("founder_spend_approved") and not camp.get("further_generation_authorized", True):
        authorized = False
        reason = "further_generation_not_authorized"
    elif concurrent <= 0 and pending_jobs:
        authorized = False
        reason = "concurrent_billable_jobs_blocked"
    elif authorized_total <= 0 or (monthly_cap <= 0 and not camp.get("founder_spend_approved")):
        authorized = False
        reason = "billable_generation_authorization_is_zero"
    elif monthly_cap > 0 and estimated_cost_usd > remaining_month + 1e-9:
        authorized = False
        reason = "monthly_budget_exceeded"
    elif estimated_cost_usd > remaining + 1e-9:
        authorized = False
        reason = "campaign_budget_exceeded"
    elif max_video and estimated_cost_usd > max_video + 1e-9:
        authorized = False
        reason = "max_cost_per_video_exceeded"
    elif max_shot and estimated_cost_usd > max_shot + 1e-9:
        authorized = False
        reason = "max_cost_per_shot_exceeded"
    elif max_attempts and attempts >= max_attempts:
        authorized = False
        reason = "max_generation_attempts_exceeded"
    packet = preproduction_ready(campaign)
    if authorized and limits.get("paid_preproduction_required", True) and not packet.get("ready"):
        authorized = False
        reason = packet.get("reason") or "paid_preproduction_incomplete"
    return {
        "campaign": campaign,
        "shot": shot,
        "provider": provider,
        "model": model,
        "duration_s": duration_s,
        "resolution": resolution,
        "estimated_cost_usd": estimated_cost_usd,
        "campaign_spent_usd": spent,
        "monthly_spent_usd": month_spent,
        "daily_spent_usd": daily_spent_usd(),
        "pending_reserved_usd": pending_reserved_usd(),
        "monthly_cap_usd": monthly_cap,
        "remaining_monthly_usd": remaining_month,
        "authorized_total_usd": authorized_total,
        "remaining_authorized_usd": remaining,
        "carry_unused_monthly_funds": bool(limits.get("carry_unused_monthly_funds")),
        "expense_month_follows_incurred_date": bool(limits.get("expense_month_follows_incurred_date")),
        "authorized": authorized,
        "reason": reason,
        "founder_spend_approved": bool(camp.get("founder_spend_approved")),
        "paid_preproduction": packet,
    }


def campaign_spent_from_ledger(campaign: str) -> float:
    return campaign_spent_usd(campaign)


def authorize_billable_request(**kwargs: Any) -> Dict[str, Any]:
    preview = preview_billable_request(**kwargs)
    if not preview.get("authorized"):
        raise SpendBlocked(
            "Billable generation is blocked. "
            f"Preview: {preview}"
        )
    return preview


def monthly_cost_scenarios() -> Dict[str, Any]:
    """Planning table only. Kling unit price remains unverified."""
    limits = spend_limits()
    veo = limits.get("veo_price_per_second_usd")
    return {
        "kling_price_verified": False,
        "kling_available": False,
        "veo_price_verified": bool(limits.get("veo_price_verified")),
        "veo_price_per_second_usd": veo,
        "note": "No exclusive cinematic morning video model. Permanent allocations wait for the approved three-model comparison. Kling 3.0 is not in the live OpenRouter video catalog.",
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
        "authorized_spend_usd": limits["max_monthly_expenditure_usd"],
        "monthly_cap_usd": limits["max_monthly_expenditure_usd"],
        "monthly_spent_usd": monthly_spent_usd(),
        "daily_spent_usd": daily_spent_usd(),
        "pending_reserved_usd": pending_reserved_usd(),
        "remaining_monthly_usd": remaining_monthly_usd(),
        "do_not_spend_remaining_just_because_available": True,
    }
