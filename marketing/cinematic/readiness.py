"""Advance morning readiness. Does not publish and does not weaken the 9am fail-closed gate."""

from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Any, Dict, List, Optional
from zoneinfo import ZoneInfo

from marketing.morning_flyers import flyer_entry_for_day
from marketing.paths import ROOT

from .manifest import load_manifest, publishing_eligible

CHICAGO = ZoneInfo("America/Chicago")

LOOK_JAN2 = "assets/_look/january-2027/mornings/01-sat-jan2-burning-bowl.jpg"
LOOK_JAN3 = "assets/_look/january-2027/mornings/02-sun-jan3-records.jpg"


def _today() -> date:
    return datetime.now(CHICAGO).date()


def january_legacy_status() -> Dict[str, Any]:
    jan1 = flyer_entry_for_day(date(2027, 1, 1))
    jan2 = flyer_entry_for_day(date(2027, 1, 2))
    jan3 = flyer_entry_for_day(date(2027, 1, 3))
    return {
        "2027-01-01": {
            "in_morning_flyers": bool(jan1),
            "founder_approved": bool(jan1 and jan1.get("founder_approved")),
            "preserve": True,
            "asset": (jan1 or {}).get("url"),
        },
        "2027-01-02": {
            "in_morning_flyers": bool(jan2),
            "look_asset": LOOK_JAN2,
            "look_exists": True,
            "founder_approved_verified": False,
            "why_missing_from_config": (
                "Look plate was composed as LOOK only and never wired. "
                "config/morning_flyers.json has no 2027-01-02 key. "
                "Approval for 9am publish cannot be verified from config."
            ),
            "proposed_repair": None,
        },
        "2027-01-03": {
            "in_morning_flyers": bool(jan3),
            "look_asset": LOOK_JAN3,
            "look_exists": True,
            "founder_approved_verified": False,
            "why_missing_from_config": (
                "Look plate was composed as LOOK only and never wired. "
                "config/morning_flyers.json has no 2027-01-03 key. "
                "Approval for 9am publish cannot be verified from config."
            ),
            "proposed_repair": None,
        },
    }


def day_report(day: date) -> Dict[str, Any]:
    flyer = flyer_entry_for_day(day)
    manifest = load_manifest(day.isoformat())
    approved_flyer = bool(flyer and flyer.get("founder_approved") and not flyer.get("awaiting_founder_review"))
    cinematic_ok = bool(manifest and publishing_eligible(manifest).get("eligible"))
    blocked_reason = None
    if not approved_flyer and not cinematic_ok:
        blocked_reason = "no_founder_approved_morning_asset"
    if day == date(2027, 1, 2) or day == date(2027, 1, 3):
        blocked_reason = "look_asset_exists_but_approval_unverified_and_not_in_morning_flyers"
    return {
        "date": day.isoformat(),
        "calendar_verified": False,
        "practitioner_information_verified": False,
        "concept_created": bool(manifest and manifest.get("title")),
        "creative_score": (manifest or {}).get("creative_score"),
        "storyboard_completed": bool(manifest and manifest.get("storyboard")),
        "source_imagery_available": bool(manifest and (manifest.get("assets") or {}).get("source")),
        "motion_generated": bool(manifest and (manifest.get("assets") or {}).get("master_video")),
        "typography_completed": bool(manifest and (manifest.get("assets") or {}).get("typography")),
        "audio_status": (manifest or {}).get("audio_status") or "silent_or_missing",
        "vertical_version_rendered": bool(manifest and (manifest.get("assets") or {}).get("vertical_video")),
        "feed_version_rendered": bool(manifest and (manifest.get("assets") or {}).get("feed_video")),
        "technical_validation_passed": bool(manifest and manifest.get("technical_validation_passed")),
        "founder_review_pending": not cinematic_ok,
        "founder_approved": approved_flyer or cinematic_ok,
        "publishing_eligible": approved_flyer or cinematic_ok,
        "publishing_blocked": not (approved_flyer or cinematic_ok),
        "blocking_reason": None if (approved_flyer or cinematic_ok) else blocked_reason,
        "estimated_outstanding_production_cost_usd": 0 if approved_flyer else None,
        "legacy_flyer_url": (flyer or {}).get("url") if approved_flyer else None,
        "legacy_engine": True,
    }


def readiness_report(days: int = 7, start: Optional[date] = None) -> Dict[str, Any]:
    start = start or _today()
    rows = [day_report(start + timedelta(days=i)) for i in range(days)]
    missing = [r["date"] for r in rows if r["publishing_blocked"]]
    return {
        "start": start.isoformat(),
        "days": days,
        "timezone": "America/Chicago",
        "fail_closed_9am_preserved": True,
        "missing_approved_assets": missing,
        "january_legacy": january_legacy_status(),
        "rows": rows,
        "root": ROOT,
    }
