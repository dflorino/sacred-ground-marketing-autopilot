"""Paid generation starts only after the creative packet is finished."""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Optional

from marketing.paths import CONFIG_DIR

CAMPAIGN_DIR = os.path.join(CONFIG_DIR, "cinematic_campaigns")

REQUIRED_PACKET = (
    "creative_concept",
    "storyboard",
    "character_references",
    "visual_continuity",
    "motion_instructions",
    "typography_treatment",
    "sound_direction",
)

MANDATORY_GATES = (
    "character_continuity",
    "visual_integrity",
    "accurate_business_information",
    "professional_execution",
)


def _campaign_path(campaign: str) -> Optional[str]:
    if not campaign:
        return None
    date = campaign.replace("cinematic-morning-", "")
    path = os.path.join(CAMPAIGN_DIR, f"{date}.json")
    if os.path.isfile(path):
        return path
    return None


def load_preproduction(campaign: str) -> Dict[str, Any]:
    path = _campaign_path(campaign)
    if not path:
        return {}
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    packet = data.get("preproduction") or {}
    return packet if isinstance(packet, dict) else {}


def preproduction_ready(campaign: str, packet: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    data = packet if packet is not None else load_preproduction(campaign)
    missing: List[str] = []
    for key in REQUIRED_PACKET:
        value = data.get(key)
        if value in (None, "", [], {}):
            missing.append(key)
    failed_gates = [gate for gate in MANDATORY_GATES if data.get(gate) is not True]
    score = data.get("paid_creative_score")
    score_ok = isinstance(score, (int, float)) and float(score) >= 95
    ready = not missing and not failed_gates and score_ok
    reason = None
    if missing:
        reason = "paid_preproduction_incomplete"
    elif failed_gates:
        reason = "paid_mandatory_gate_failed"
    elif not score_ok:
        reason = "paid_creative_score_below_95"
    return {
        "campaign": campaign,
        "ready": ready,
        "reason": reason,
        "missing": missing,
        "failed_gates": failed_gates,
        "paid_creative_score": score,
        "paid_threshold": 95,
        "note": "A 95-point paid screen is not Founder approval and not permission to publish.",
    }
