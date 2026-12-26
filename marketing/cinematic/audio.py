"""Silent-first audio pipeline and registry. No copyrighted downloads."""

from __future__ import annotations

import os
from typing import Any, Dict, List

from marketing.paths import CONFIG_DIR, _load_json

REGISTRY_PATH = os.path.join(CONFIG_DIR, "cinematic_audio_registry.json")


def registry() -> Dict[str, Any]:
    return _load_json(REGISTRY_PATH)


def approved_assets() -> List[Dict[str, Any]]:
    return list(registry().get("approved_library") or [])


def audio_status() -> Dict[str, Any]:
    assets = approved_assets()
    return {
        "silent_allowed": bool(registry().get("silent_allowed", True)),
        "approved_count": len(assets),
        "ready_for_designed_sound": bool(assets),
        "status": "silent_until_approved_library" if not assets else "library_present",
    }


def validate_asset_record(record: Dict[str, Any]) -> Dict[str, Any]:
    required = [
        "file_source",
        "creator",
        "license",
        "commercial_usage",
        "attribution",
        "platform_restrictions",
        "approval_status",
    ]
    missing = [k for k in required if not str(record.get(k) or "").strip()]
    return {"ok": not missing, "missing": missing}
