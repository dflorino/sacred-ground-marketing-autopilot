"""Character continuity gate. A changed face is a quality-control failure."""

from __future__ import annotations

from typing import Any, Dict, Iterable, List, Optional

JAN6_PRIMARY = {
    "character_id": "jan6-galaxy-eye-woman",
    "master_reference": "assets/_look/january-2027/cinematic-jan6/stills/shot-b-open-37134.jpg",
    "source_shot": "jan6-shot-b",
    "description": "Woman with the galaxy inside her open eye. Dark hair, dark coat, cooler cinematic light.",
    "wardrobe": "dark textured coat",
    "lighting": "low-key, cooler, galaxy emission from the iris",
    "do_not_pair_with": ["jan6-shot-a", "jan6-woman-closed-eye"],
}

REQUIRED_TRAITS = (
    "facial_structure",
    "age",
    "eye_shape",
    "eyebrows",
    "eyelashes",
    "skin_tone_and_texture",
    "hair_color",
    "makeup",
    "clothing",
    "lighting_direction",
    "facial_proportions",
)


def review_continuity(
    shots: Iterable[Dict[str, Any]],
    *,
    master_character_id: Optional[str] = None,
) -> Dict[str, Any]:
    rows = list(shots)
    ids = []
    failures: List[str] = []
    for shot in rows:
        character_id = str(shot.get("character_identity") or "").strip()
        if not character_id:
            continue
        ids.append(character_id)
        if master_character_id and character_id != master_character_id:
            failures.append(f"character_mismatch:{shot.get('asset_id') or character_id}")
        missing = [trait for trait in REQUIRED_TRAITS if shot.get(trait) is False]
        if missing:
            failures.append(
                f"trait_break:{shot.get('asset_id') or character_id}:{','.join(missing)}"
            )
    unique = sorted(set(ids))
    if len(unique) > 1:
        failures.append("multiple_character_identities")
    return {
        "ok": not failures,
        "master_character_id": master_character_id,
        "character_ids": unique,
        "failures": failures,
        "note": "A character inconsistency is a creative quality-control failure, not an accepted AI limitation.",
    }


def jan6_v3_continuity() -> Dict[str, Any]:
    return review_continuity(
        [
            {
                "asset_id": "jan6-shot-b",
                "character_identity": JAN6_PRIMARY["character_id"],
            }
        ],
        master_character_id=JAN6_PRIMARY["character_id"],
    )
