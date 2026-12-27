"""Route approved cinematic morning films through the 9 AM morning slot."""
from __future__ import annotations

from datetime import date
from typing import Any, Dict, Iterable, Optional

# Instagram publishes a single video as a Reel, and TikTok is vertical video.
# Facebook and Threads keep the 4:5 feed version.
ROUTES = {
    "facebook": "feed",
    "instagram": "vertical",
    "tiktok": "vertical",
    "threads": "feed",
}


def cinematic_block(entry: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    block = (entry or {}).get("cinematic") if isinstance(entry, dict) else None
    return block if isinstance(block, dict) else None


def routed_url(entry: Dict[str, Any], platform: Optional[str]) -> str:
    block = cinematic_block(entry) or {}
    key = (platform or "facebook").lower().strip()
    key = {"ig": "instagram", "fb": "facebook"}.get(key, key)
    profile = ROUTES.get(key)
    if not profile:
        return ""
    asset = (block.get("assets") or {}).get(profile) or {}
    return str(asset.get("url") or "").strip()


def block_reason(entry: Dict[str, Any]) -> Optional[str]:
    """Why a cinematic entry may not publish, independent of the calendar."""
    block = cinematic_block(entry)
    if block is None:
        return None
    from .cinematic.manifest import load_manifest, publishing_eligible

    day = str(block.get("campaign_date") or "")
    manifest = load_manifest(day) if day else None
    if not manifest:
        return "cinematic_manifest_missing"
    eligible = publishing_eligible(manifest)
    if not eligible.get("eligible"):
        return "cinematic_not_eligible:" + ",".join(eligible.get("reasons") or [])
    if manifest.get("publishing_authorized") is not True:
        return "cinematic_publishing_not_authorized"
    approved = manifest.get("approved_asset_hashes") or {}
    locked = manifest.get("locked_files") or {}
    assets = block.get("assets") or {}
    for profile in sorted(set(ROUTES.values())):
        asset = assets.get(profile) or {}
        url = str(asset.get("url") or "").strip()
        digest = str(asset.get("sha256") or "")
        if not url.split("?", 1)[0].lower().endswith(".mp4"):
            return f"cinematic_{profile}_missing"
        if not digest or digest != approved.get(profile) or digest != locked.get(f"{profile}_sha256"):
            return f"cinematic_{profile}_hash_mismatch"
    if str(entry.get("url") or "").strip() != routed_url(entry, "facebook"):
        return "cinematic_primary_url_mismatch"
    if not block.get("expected_events"):
        return "cinematic_calendar_facts_missing"
    return None


def _stamp(value: Any) -> str:
    return str(value or "").replace("T", " ")[:16]


def calendar_mismatch(entry: Dict[str, Any], events: Iterable[Any]) -> Optional[str]:
    """Hold the film when an event shown on it was removed or moved."""
    block = cinematic_block(entry) or {}
    live = {str(getattr(ev, "id", "")): ev for ev in events}
    for want in block.get("expected_events") or []:
        ev = live.get(str(want.get("id")))
        if ev is None:
            return f"event_{want.get('id')}_missing"
        if _stamp(ev.start_date) != _stamp(want.get("start")) or _stamp(ev.end_date) != _stamp(want.get("end")):
            return f"event_{want.get('id')}_moved"
    return None


def planning_hold(day: date, flyer_day: date, events: Iterable[Any]) -> Optional[Dict[str, Any]]:
    from .morning_flyers import flyer_entry_for_day

    own = flyer_entry_for_day(day) or {}
    chosen = flyer_entry_for_day(flyer_day) or {}
    if cinematic_block(own) is None and cinematic_block(chosen) is None:
        return None

    def hold(reason: str, detail: str) -> Dict[str, Any]:
        return {"id": reason, "campaign": "today", "day": day.isoformat(), "reason": reason, "detail": detail}

    if flyer_day != day:
        return hold("cinematic_wrong_day", "A cinematic morning only publishes on its own date.")
    reason = block_reason(own)
    if reason:
        return hold("cinematic_blocked", reason)
    mismatch = calendar_mismatch(own, events)
    if mismatch:
        return hold("cinematic_calendar_changed", mismatch)
    return None


def draft_block_reason(draft: Dict[str, Any], publish_day: date, flyer_day: date) -> Optional[str]:
    from .morning_flyers import flyer_entry_for_day

    own = flyer_entry_for_day(publish_day) or {}
    chosen = flyer_entry_for_day(flyer_day) or {}
    if cinematic_block(own) is None and cinematic_block(chosen) is None:
        return None
    if publish_day != flyer_day:
        return "cinematic_wrong_day"
    reason = block_reason(own)
    if reason:
        return reason
    url = str((draft.get("image") or {}).get("url") or "").strip()
    if not url or url != routed_url(own, str(draft.get("platform") or "")):
        return "cinematic_wrong_platform_asset"
    if f"cinematic_calendar_verified:{publish_day.isoformat()}" not in (draft.get("notes") or []):
        return "cinematic_calendar_unverified"
    return None
