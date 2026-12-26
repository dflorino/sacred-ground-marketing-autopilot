"""Shot-based production. One failed shot does not discard a kept shot."""

from __future__ import annotations

from typing import Any, Dict, List


def empty_shot(shot_id: str) -> Dict[str, Any]:
    return {
        "shot_id": shot_id,
        "duration_s": None,
        "opening_frame": None,
        "closing_frame": None,
        "visual_description": "",
        "motion_description": "",
        "camera_direction": "",
        "subject_movement": "",
        "environment_movement": "",
        "lighting_reference": "",
        "continuity": "",
        "negative_prompt": "",
        "generation_provider": None,
        "generation_settings": {},
        "source_resolution": None,
        "output_resolution": None,
        "approval_status": "experimental",
        "generation_cost_usd": 0,
        "requires_paid_ai": False,
        "local_completion_possible": False,
    }


def replace_shot(shots: List[Dict[str, Any]], shot_id: str, replacement: Dict[str, Any]) -> List[Dict[str, Any]]:
    out = []
    found = False
    for shot in shots:
        if shot.get("shot_id") == shot_id:
            out.append(replacement)
            found = True
        else:
            out.append(shot)
    if not found:
        out.append(replacement)
    return out
