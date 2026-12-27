"""Founder publication holds and limits on automatic flyer generation."""
from __future__ import annotations

import os
from datetime import date
from typing import Any, Dict, Optional

from .paths import CONFIG_DIR, read_json

HOLDS_PATH = os.path.join(CONFIG_DIR, "publication_holds.json")


def load_holds() -> Dict[str, Any]:
    data = read_json(HOLDS_PATH, {})
    return data if isinstance(data, dict) else {}


def _covers(window: Dict[str, Any], day: date) -> bool:
    start = date.fromisoformat(str(window["from"]))
    end = date.fromisoformat(str(window.get("through") or window["from"]))
    return start <= day <= end


def publication_hold(campaign: str, day: date) -> Optional[Dict[str, Any]]:
    """Return the hold that stops this campaign on this day, if any."""
    key = "today" if campaign == "morning" else campaign
    for window in load_holds().get("holds") or []:
        if window.get("campaign") != key or not _covers(window, day):
            continue
        flag = str(window.get("release_flag") or "")
        if flag and key == "today":
            from .morning_flyers import flyer_entry_for_day, founder_approved_flyer_url

            entry = flyer_entry_for_day(day) or {}
            if entry.get(flag) is True and founder_approved_flyer_url(day):
                continue
        return {
            "id": str(window.get("id") or ""),
            "campaign": key,
            "day": day.isoformat(),
            "reason": str(window.get("reason") or "founder_hold"),
            "detail": str(window.get("detail") or ""),
        }
    return None


def automatic_flyer_generation_disabled(day: date) -> Optional[Dict[str, Any]]:
    for window in load_holds().get("automatic_flyer_generation_disabled") or []:
        if _covers(window, day):
            return window
    return None


def slot_hold(campaign: str, day: date) -> Optional[Dict[str, Any]]:
    """Every reason this campaign must not publish on this day."""
    hold = publication_hold(campaign, day)
    if hold:
        return hold
    if campaign == "week_ahead":
        from .atmosphere import retired_date_plate

        retired = retired_date_plate(day)
        if retired:
            return {
                "id": str(retired.get("id") or "retired_date_plate"),
                "campaign": campaign,
                "day": day.isoformat(),
                "reason": "retired_date_plate",
                "detail": "This night's plate is retired. No substitute is published.",
            }
    if campaign == "tuesday_meditation":
        from .images import meditation_plate_missing

        if meditation_plate_missing(day):
            return {
                "id": "meditation_plate_missing",
                "campaign": campaign,
                "day": day.isoformat(),
                "reason": "meditation_plate_missing",
                "detail": "No approved meditation plate is assigned to this Tuesday.",
            }
    return None
