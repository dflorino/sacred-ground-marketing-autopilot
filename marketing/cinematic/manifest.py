"""Cinematic campaign manifests. Existence is not approval."""

from __future__ import annotations

import hashlib
import json
import os
from typing import Any, Dict, Optional

from marketing.paths import CONFIG_DIR, ROOT

MANIFEST_DIR = os.path.join(CONFIG_DIR, "cinematic_campaigns")

STATUSES = (
    "experimental",
    "generated",
    "rendered",
    "validated",
    "reviewed",
    "approved",
    "published",
)


def empty_manifest(campaign_date: str) -> Dict[str, Any]:
    return {
        "campaign_id": f"cinematic-morning-{campaign_date}",
        "campaign_date": campaign_date,
        "publication_time": "09:00",
        "timezone": "America/Chicago",
        "status": "experimental",
        "experimental": True,
        "founder_approved": False,
        "founder_approved_at": None,
        "publishing_eligible": False,
        "publishing_history": [],
        "assets": {},
        "shots": [],
        "revision_history": [],
        "legacy_flyer_compatible": True,
    }


def file_hash(path: str) -> Optional[str]:
    if not path or not os.path.isfile(path):
        return None
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def publishing_eligible(manifest: Dict[str, Any]) -> Dict[str, Any]:
    reasons = []
    if manifest.get("experimental"):
        reasons.append("experimental_asset")
    if manifest.get("status") != "approved":
        reasons.append("status_not_approved")
    if not manifest.get("founder_approved"):
        reasons.append("founder_approval_missing")
    if not manifest.get("approved_asset_hashes"):
        reasons.append("approved_hashes_missing")
    return {
        "eligible": not reasons,
        "reasons": reasons,
        "note": "Generated, rendered, validated, reviewed, approved and published stay separate.",
    }


def save_manifest(manifest: Dict[str, Any]) -> str:
    os.makedirs(MANIFEST_DIR, exist_ok=True)
    day = manifest["campaign_date"]
    path = os.path.join(MANIFEST_DIR, f"{day}.json")
    existing = load_manifest(day) or {}
    # Keep Founder spend authorization and other campaign locks across rebuilds.
    for key in ("spend", "family", "storyboard", "generation_prompts", "source_inspection"):
        if key not in manifest and key in existing:
            manifest[key] = existing[key]
    # Recompute eligibility every save. Never infer approval from existence.
    manifest["publishing"] = publishing_eligible(manifest)
    manifest["publishing_eligible"] = bool(manifest["publishing"]["eligible"])
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    return path


def load_manifest(campaign_date: str) -> Optional[Dict[str, Any]]:
    path = os.path.join(MANIFEST_DIR, f"{campaign_date}.json")
    if not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def mark_asset_changed(manifest: Dict[str, Any], asset_key: str) -> Dict[str, Any]:
    if manifest.get("founder_approved") or manifest.get("status") == "approved":
        manifest["founder_approved"] = False
        manifest["founder_approved_at"] = None
        manifest["status"] = "rendered"
        manifest.setdefault("revision_history", []).append(
            {"event": "approved_asset_changed", "asset": asset_key, "reapproval_required": True}
        )
    return manifest
