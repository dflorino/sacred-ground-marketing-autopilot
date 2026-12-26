"""Searchable cinematic production asset library. Metadata only in git."""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Optional

from marketing.paths import CONFIG_DIR, ROOT

LIBRARY_PATH = os.path.join(CONFIG_DIR, "cinematic_asset_library.json")


def load_library() -> Dict[str, Any]:
    if not os.path.isfile(LIBRARY_PATH):
        return {"assets": []}
    with open(LIBRARY_PATH, encoding="utf-8") as fh:
        return json.load(fh)


def save_library(data: Dict[str, Any]) -> str:
    os.makedirs(os.path.dirname(LIBRARY_PATH), exist_ok=True)
    with open(LIBRARY_PATH, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    return LIBRARY_PATH


def search_library(
    *,
    query: str = "",
    status: Optional[str] = None,
    visual_mechanism: Optional[str] = None,
    include_rejected: bool = False,
) -> List[Dict[str, Any]]:
    hits = []
    q = query.lower().strip()
    for asset in load_library().get("assets") or []:
        approval = asset.get("approval_status")
        if approval == "rejected" and not include_rejected and status != "rejected":
            continue
        if status and approval != status:
            continue
        if visual_mechanism and asset.get("visual_mechanism") != visual_mechanism:
            continue
        blob = json.dumps(asset, ensure_ascii=False).lower()
        if q and q not in blob:
            continue
        hits.append(asset)
    return hits


def rejected_ids() -> List[str]:
    return [
        str(a.get("asset_id"))
        for a in load_library().get("assets") or []
        if a.get("approval_status") == "rejected"
    ]


def local_path(asset: Dict[str, Any]) -> str:
    rel = str(asset.get("local_path") or "")
    if os.path.isabs(rel):
        return rel
    return os.path.join(ROOT, rel)
