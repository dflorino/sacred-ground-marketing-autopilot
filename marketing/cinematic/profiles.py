"""Independent cinematic rendering profiles. Never stretch one format into another."""

from __future__ import annotations

from typing import Any, Dict

from marketing.paths import CONFIG_DIR, _load_json
import os

CONFIG_PATH = os.path.join(CONFIG_DIR, "cinematic_morning.json")


def engine_config() -> Dict[str, Any]:
    return _load_json(CONFIG_PATH)


def profile(name: str) -> Dict[str, Any]:
    profiles = engine_config().get("profiles") or {}
    if name not in profiles:
        raise KeyError(f"unknown_profile:{name}")
    return dict(profiles[name])


def feed_safe_for_instagram_feed(width: int, height: int) -> bool:
    if height <= 0:
        return False
    ratio = width / height
    cfg = engine_config()
    lo = float(cfg.get("instagram_feed_safe_min_ratio") or 0.75)
    hi = float(cfg.get("instagram_feed_safe_max_ratio") or 1.91)
    return lo <= ratio <= hi


def placement_route(profile_id: str, placement: str) -> Dict[str, Any]:
    spec = profile(profile_id)
    allowed = list(spec.get("placements") or [])
    feed_placement = placement in ("instagram_feed", "facebook_feed")
    if feed_placement and not feed_safe_for_instagram_feed(int(spec["width"]), int(spec["height"])):
        return {
            "ok": False,
            "reason": "instagram_feed_unsafe_aspect",
            "profile": profile_id,
            "placement": placement,
        }
    if placement not in allowed:
        return {
            "ok": False,
            "reason": "placement_requires_different_profile",
            "profile": profile_id,
            "placement": placement,
            "allowed": allowed,
        }
    return {"ok": True, "profile": profile_id, "placement": placement, "spec": spec}
