"""Locate a cinematic campaign JSON by date, filename, or campaign_id."""

from __future__ import annotations

import json
import os
from typing import Any, Dict, Optional

from marketing.paths import CONFIG_DIR

CAMPAIGN_DIR = os.path.join(CONFIG_DIR, "cinematic_campaigns")


def campaign_json_path(campaign: str) -> Optional[str]:
    if not campaign:
        return None
    names = [
        campaign,
        campaign.replace("cinematic-morning-", ""),
        campaign.replace("cinematic-", ""),
    ]
    seen = set()
    for name in names:
        if not name or name in seen:
            continue
        seen.add(name)
        path = os.path.join(CAMPAIGN_DIR, f"{name}.json")
        if os.path.isfile(path):
            return path
    if not os.path.isdir(CAMPAIGN_DIR):
        return None
    for filename in os.listdir(CAMPAIGN_DIR):
        if not filename.endswith(".json"):
            continue
        path = os.path.join(CAMPAIGN_DIR, filename)
        try:
            with open(path, encoding="utf-8") as fh:
                data = json.load(fh)
        except (OSError, json.JSONDecodeError):
            continue
        if isinstance(data, dict) and data.get("campaign_id") == campaign:
            return path
    return None


def load_campaign(campaign: str) -> Dict[str, Any]:
    path = campaign_json_path(campaign)
    if not path:
        return {}
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    return data if isinstance(data, dict) else {}


def refuse_locked_rebuild(campaign: str) -> None:
    """Stop a builder before it can overwrite a Founder-locked cut."""
    record = load_campaign(campaign)
    if record.get("founder_lock") is True or record.get("status") == "founder_locked":
        raise SystemExit(f"{campaign} is Founder-locked. Do not rebuild without approval.")
