"""Permanently excluded Galactic episodes.

S1E12 is NEVER PUBLISH (Founder Dec 26–27, 2026). The exclusion is fixed in
code, so editing or removing the config record cannot bring it back.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, Iterable

from .paths import CONFIG_DIR

REELS_MEDIA_PATH = Path(CONFIG_DIR) / "reels_media.json"

EXCLUDED_EPISODES = frozenset({"s1e12"})
EXCLUDED_MEDIA_IDS = frozenset(
    {
        28556, 28515, 28572, 28552, 28541, 28406, 28402, 28396, 28362,
        28378, 28399, 28400, 28401, 28532, 28533, 28534, 28535, 28536,
    }
)
EXCLUDED_REASON = "s1e12_never_publish"

_FILE_RE = re.compile(r"(?<![a-z0-9])s0*1[\s._-]*e0*12(?![0-9])|1790087734", re.I)
_TITLE_RE = re.compile(
    r"season[\s._-]*0*1[\s._,-]*episode[\s._-]*0*12(?![0-9])|everybody[\s._-]*act[\s._-]*normal",
    re.I,
)
_ID_KEYS = {"media_id", "plate_id", "poster_id", "attachment_id", "wp_media_id", "image_id"}


def is_excluded_file(value: Any) -> bool:
    return bool(_FILE_RE.search(str(value or "")))


def is_excluded_episode(key: Any = "", record: Dict[str, Any] | None = None) -> bool:
    record = record or {}
    if str(key).strip().lower() in EXCLUDED_EPISODES or is_excluded_file(key):
        return True
    if record.get("never_publish") or record.get("schedule_status") == "NEVER_PUBLISH":
        return True
    if record.get("season") == 1 and record.get("episode") == 12:
        return True
    identity = {
        k: record.get(k)
        for k in (
            "library_name", "title", "file", "url", "clip", "library_player",
            "plate_library_name", "media_id", "plate_id", "poster_id",
        )
    }
    return _contains_excluded(identity, titles=True)


def _walk(value: Any, key: str = "") -> Iterable[tuple[str, Any]]:
    if isinstance(value, dict):
        for k, v in value.items():
            yield from _walk(v, str(k))
    elif isinstance(value, (list, tuple)):
        for v in value:
            yield from _walk(v, key)
    else:
        yield key, value


def _contains_excluded(value: Any, *, titles: bool) -> bool:
    for key, item in _walk(value):
        if key in _ID_KEYS:
            try:
                if int(item) in EXCLUDED_MEDIA_IDS:
                    return True
            except (TypeError, ValueError):
                pass
        if isinstance(item, str):
            if is_excluded_file(item) or (titles and _TITLE_RE.search(item)):
                return True
    return False


def is_excluded_draft(draft: Dict[str, Any]) -> bool:
    """True when a social draft carries S1E12 media, title, or episode key."""
    for field in ("image", "media", "video", "episode", "reel", "fingerprint"):
        if _contains_excluded(draft.get(field), titles=True):
            return True
    return _contains_excluded(draft.get("caption"), titles=True)


def publishable_episodes(data: Dict[str, Any] | None = None) -> Dict[str, Dict[str, Any]]:
    """Episodes any feed or sync may use. Excluded episodes are never returned."""
    if data is None:
        if not REELS_MEDIA_PATH.is_file():
            return {}
        with REELS_MEDIA_PATH.open(encoding="utf-8") as fh:
            data = json.load(fh)
    episodes = data.get("episodes") or {}
    return {k: v for k, v in episodes.items() if not is_excluded_episode(k, v)}
