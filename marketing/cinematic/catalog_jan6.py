"""Catalogue January 6 cinematic source footage into the production library."""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List

from marketing.paths import ROOT

from .ffmpeg_runtime import probe
from .library import save_library
from .validate import inspect_image

SRC = os.path.join(ROOT, "assets/_look/january-2027/cinematic-jan6")


def _video_meta(path: str) -> Dict[str, Any]:
    if not os.path.isfile(path):
        return {"exists": False, "path": path}
    info = probe(path)
    return {
        "exists": True,
        "resolution": f"{info.get('width')}x{info.get('height')}",
        "duration": info.get("duration_s"),
        "aspect_ratio": info.get("aspect_ratio"),
        "has_audio": info.get("has_audio"),
    }


def _image_meta(path: str) -> Dict[str, Any]:
    if not os.path.isfile(path):
        return {"exists": False, "path": path}
    info = inspect_image(path)
    return {
        "exists": True,
        "resolution": f"{info.get('width')}x{info.get('height')}",
        "aspect_ratio": info.get("aspect_ratio"),
    }


def _asset(**kwargs: Any) -> Dict[str, Any]:
    base = {
        "generation_provider": None,
        "generation_model": None,
        "original_prompt": None,
        "generation_settings": {},
        "resolution": None,
        "duration": None,
        "aspect_ratio": None,
        "actual_generation_cost_usd": 0,
        "commercial_usage_rights": "unknown_until_provider_terms_confirmed",
        "approval_status": "experimental",
        "previous_usage_history": [],
        "associated_campaigns": ["2027-01-06"],
        "character_identity": None,
        "lighting": None,
        "color_palette": None,
        "visual_mechanism": None,
        "movement_type": None,
        "emotional_characteristics": None,
        "relevant_practitioner_services": [],
        "potential_future_applications": [],
        "reuse_requires_search_before_paid_generation": True,
    }
    base.update(kwargs)
    return base


def build_jan6_library() -> Dict[str, Any]:
    shots = os.path.join(SRC, "shots")
    stills = os.path.join(SRC, "stills")
    assets: List[Dict[str, Any]] = []

    mapping = [
        (
            "jan6-shot-a",
            os.path.join(shots, "shot-a.mp4"),
            "video",
            {
                "original_source": "Veo 3.1 January 6 shot A",
                "generation_provider": "openrouter",
                "generation_model": "google/veo-3.1",
                "original_prompt": "Photoreal macro closed eye, runes glowing beneath translucent skin, no lettering, vertical 9:16.",
                "generation_settings": {"duration_s": 4, "resolution": "1080p", "generate_audio": False},
                "actual_generation_cost_usd": 0.80,
                "approval_status": "experimental",
                "character_identity": "jan6-woman-closed-eye",
                "lighting": "warm cinematic close-up",
                "color_palette": "skin, gold runes, deep brown hair",
                "visual_mechanism": "closed-eye-runes",
                "movement_type": "subtle facial stillness",
                "emotional_characteristics": "intimate, waiting",
                "relevant_practitioner_services": ["runes"],
                "potential_future_applications": ["opening hook", "interactive notice-first", "character reference"],
                "notes": "Runes still read as surface marks. Do not treat as under-skin success. Different woman from shot B. Continuity fail. Do not pair with the galaxy-eye woman.",
            },
        ),
        (
            "jan6-shot-b",
            os.path.join(shots, "shot-b.mp4"),
            "video",
            {
                "original_source": "Veo 3.1 January 6 shot B",
                "generation_provider": "openrouter",
                "generation_model": "google/veo-3.1",
                "original_prompt": "Same eye opens onto a rotating universe in the iris, rune ring, dimensional pupil, no lettering.",
                "generation_settings": {"duration_s": 4, "resolution": "1080p", "generate_audio": False},
                "actual_generation_cost_usd": 0.80,
                "approval_status": "experimental",
                "character_identity": "jan6-galaxy-eye-woman",
                "lighting": "low-key cinematic, galaxy emission from iris",
                "color_palette": "skin, gold runes, blue-violet galaxy",
                "visual_mechanism": "galaxy-in-eye",
                "movement_type": "eye open, camera approach",
                "emotional_characteristics": "wonder",
                "relevant_practitioner_services": ["tarot", "runes", "reiki"],
                "potential_future_applications": ["payoff shot", "recomposition component"],
                "notes": "Strongest January 6 visual. Master character for January 6. Different woman from shot A. Never closes the eye. Do not make glowing eyes the daily template.",
            },
        ),
        (
            "jan6-shot-c-lastframe",
            os.path.join(shots, "shot-c-lastframe.mp4"),
            "video",
            {
                "original_source": "Veo 3.1 January 6 shot C last-frame take",
                "generation_provider": "openrouter",
                "generation_model": "google/veo-3.1",
                "original_prompt": "Camera enters pupil, three tarot cards emerge toward camera, one begins to turn, no Death card, no lettering.",
                "generation_settings": {"duration_s": 4, "resolution": "1080p", "generate_audio": False, "last_frame": True},
                "actual_generation_cost_usd": 0.80,
                "approval_status": "experimental",
                "lighting": "cosmic tunnel, gold card edges",
                "color_palette": "teal, violet, gold, black",
                "visual_mechanism": "dimensional-tarot-emergence",
                "movement_type": "cards drift and turn",
                "emotional_characteristics": "reveal",
                "relevant_practitioner_services": ["tarot"],
                "potential_future_applications": ["card animation source", "fourth-wall card", "interactive choose-a-card"],
            },
        ),
        (
            "jan6-shot-c-rejected",
            os.path.join(shots, "shot-c.mp4"),
            "video",
            {
                "original_source": "Veo 3.1 January 6 shot C first take",
                "generation_provider": "openrouter",
                "generation_model": "google/veo-3.1",
                "actual_generation_cost_usd": 0.80,
                "approval_status": "rejected",
                "visual_mechanism": "dimensional-tarot-emergence",
                "notes": "Rejected. Skeleton / Death-like cards. Do not reuse.",
                "potential_future_applications": [],
            },
        ),
        (
            "jan6-shot-c-retry-rejected",
            os.path.join(shots, "shot-c-retry.mp4"),
            "video",
            {
                "original_source": "Veo 3.1 January 6 shot C retry",
                "generation_provider": "openrouter",
                "generation_model": "google/veo-3.1",
                "actual_generation_cost_usd": 0.80,
                "approval_status": "rejected",
                "visual_mechanism": "dimensional-tarot-emergence",
                "notes": "Rejected retry. Do not reuse.",
                "potential_future_applications": [],
            },
        ),
        (
            "jan6-original-vertical-cut",
            os.path.join(SRC, "jan06-cinematic-vertical.mp4"),
            "video",
            {
                "original_source": "January 6 original cinematic cut",
                "approval_status": "experimental",
                "visual_mechanism": "assembled-commercial",
                "notes": "Preserve. Independent review source. Not Founder-approved. Not publishable.",
            },
        ),
        (
            "jan6-original-feed-cut",
            os.path.join(SRC, "jan06-cinematic-feed.mp4"),
            "video",
            {
                "original_source": "January 6 original feed cut",
                "approval_status": "experimental",
                "visual_mechanism": "assembled-commercial",
            },
        ),
    ]

    still_map = [
        ("jan6-still-a-37128", os.path.join(stills, "shot-a-37128.jpg"), "closed-eye-runes", 0.16, "jan6-woman-closed-eye", "Different woman from the galaxy-eye master. Continuity fail if paired."),
        ("jan6-still-b-37134", os.path.join(stills, "shot-b-open-37134.jpg"), "galaxy-in-eye", 0.16, "jan6-galaxy-eye-woman", "January 6 master character reference. Galaxy-eye woman."),
        ("jan6-still-c-open-37135", os.path.join(stills, "shot-c-open-37135.jpg"), "pupil-universe", 0.16, None, "Opening pupil face. Do not use while a different woman is already in the cut."),
        ("jan6-still-c-cards-37131", os.path.join(stills, "shot-c-37131.jpg"), "living-tarot-cards", 0.16, None, None),
        ("jan6-still-energy-37132", os.path.join(stills, "shot-d-37132.jpg"), "cosmic-energy-field", 0.16, None, None),
    ]

    for asset_id, path, kind, extra in mapping:
        meta = _video_meta(path) if kind == "video" else _image_meta(path)
        assets.append(
            _asset(
                asset_id=asset_id,
                local_path=os.path.relpath(path, ROOT),
                media_kind=kind,
                resolution=meta.get("resolution"),
                duration=meta.get("duration"),
                aspect_ratio=meta.get("aspect_ratio"),
                file_exists=meta.get("exists"),
                **extra,
            )
        )

    for asset_id, path, mechanism, cost, character_identity, extra_notes in still_map:
        meta = _image_meta(path)
        status = "experimental"
        notes = extra_notes or "Native still is not 1080x1920. Upscale is not native 1080p."
        if "37132" in asset_id:
            notes = "Original flyer-like energy plate. Useful as a transition component, not as a closing advertisement."
        assets.append(
            _asset(
                asset_id=asset_id,
                local_path=os.path.relpath(path, ROOT),
                media_kind="still",
                original_source="ML Image / OpenRouter January 6 stills",
                generation_provider="mlimg_openrouter",
                actual_generation_cost_usd=cost,
                approval_status=status,
                character_identity=character_identity,
                resolution=meta.get("resolution"),
                aspect_ratio=meta.get("aspect_ratio"),
                file_exists=meta.get("exists"),
                visual_mechanism=mechanism,
                relevant_practitioner_services=["tarot", "runes", "reiki"],
                notes=notes,
            )
        )

    frame_map = [
        ("jan6-shot-a-first", os.path.join(shots, "a-first.jpg"), "closed-eye-runes", "opening frame"),
        ("jan6-shot-a-last", os.path.join(shots, "a-last.jpg"), "closed-eye-runes", "closing frame"),
        ("jan6-shot-b-first", os.path.join(shots, "b-first.jpg"), "galaxy-in-eye", "opening frame"),
        ("jan6-shot-b-last", os.path.join(shots, "b-last.jpg"), "galaxy-in-eye", "closing frame"),
        ("jan6-shot-c-first", os.path.join(shots, "c-lf-first.jpg"), "dimensional-tarot-emergence", "opening frame"),
        ("jan6-shot-c-last", os.path.join(shots, "c-lf-last.jpg"), "dimensional-tarot-emergence", "closing frame"),
    ]
    for asset_id, path, mechanism, role in frame_map:
        meta = _image_meta(path)
        assets.append(
            _asset(
                asset_id=asset_id,
                local_path=os.path.relpath(path, ROOT),
                media_kind="still",
                original_source=f"January 6 extracted {role}",
                approval_status="experimental",
                resolution=meta.get("resolution"),
                aspect_ratio=meta.get("aspect_ratio"),
                file_exists=meta.get("exists"),
                visual_mechanism=mechanism,
                potential_future_applications=["match cut", "loop", "recomposition"],
                notes="Extracted from existing January 6 footage. Not a new paid generation.",
            )
        )

    v2_map = [
        (
            "jan6-v2-vertical-cut",
            os.path.join(SRC, "v2/jan06-cinematic-v2-vertical.mp4"),
            "video",
            "January 6 v2 experimental recut, silent",
        ),
        (
            "jan6-v2-feed-cut",
            os.path.join(SRC, "v2/jan06-cinematic-v2-feed.mp4"),
            "video",
            "January 6 v2 experimental feed recut, silent",
        ),
        (
            "jan6-v2-sfx",
            os.path.join(SRC, "v2/jan06-cinematic-v2-sfx.wav"),
            "audio",
            "Original procedural January 6 v2 sound. Optional. Silent cut remains complete.",
        ),
    ]
    for asset_id, path, kind, source in v2_map:
        meta = _video_meta(path) if kind == "video" else {"exists": os.path.isfile(path)}
        assets.append(
            _asset(
                asset_id=asset_id,
                local_path=os.path.relpath(path, ROOT),
                media_kind=kind,
                original_source=source,
                generation_provider="local",
                actual_generation_cost_usd=0,
                approval_status="rejected" if kind == "audio" else "experimental",
                resolution=meta.get("resolution"),
                duration=meta.get("duration"),
                aspect_ratio=meta.get("aspect_ratio"),
                file_exists=meta.get("exists"),
                visual_mechanism="assembled-commercial-v2",
                commercial_usage_rights="sacred_ground_owned_local_edit",
                notes=(
                    "Rejected January 6 soundtrack. Preserve the file. Do not offer it as the next version."
                    if kind == "audio"
                    else "Separately versioned silent cut. Original 16.9s cut is preserved. Not publishable."
                ),
            )
        )

    v3_map = [
        (
            "jan6-v3-vertical-silent",
            os.path.join(SRC, "v3/jan06-cinematic-v3-vertical.mp4"),
            "video",
            "January 6 v3 experimental recut, silent",
        ),
        (
            "jan6-v3-feed-silent",
            os.path.join(SRC, "v3/jan06-cinematic-v3-feed.mp4"),
            "video",
            "January 6 v3 experimental feed recut, silent",
        ),
        (
            "jan6-v3-vertical-sound",
            os.path.join(SRC, "v3/jan06-cinematic-v3-vertical-sound.mp4"),
            "video",
            "January 6 v3 experimental recut with restrained original atmosphere",
        ),
        (
            "jan6-v3-feed-sound",
            os.path.join(SRC, "v3/jan06-cinematic-v3-feed-sound.mp4"),
            "video",
            "January 6 v3 experimental feed recut with restrained original atmosphere",
        ),
        (
            "jan6-v3-atmosphere",
            os.path.join(SRC, "v3/jan06-cinematic-v3-atmosphere.wav"),
            "audio",
            "Original procedural January 6 v3 atmosphere. Optional. Silent cut remains complete.",
        ),
    ]
    for asset_id, path, kind, source in v3_map:
        meta = _video_meta(path) if kind == "video" else {"exists": os.path.isfile(path)}
        assets.append(
            _asset(
                asset_id=asset_id,
                local_path=os.path.relpath(path, ROOT),
                media_kind=kind,
                original_source=source,
                generation_provider="local",
                actual_generation_cost_usd=0,
                approval_status=(
                    "rejected"
                    if kind == "audio" or asset_id.endswith("-sound")
                    else "experimental"
                ),
                character_identity="jan6-galaxy-eye-woman" if kind == "video" else None,
                resolution=meta.get("resolution"),
                duration=meta.get("duration"),
                aspect_ratio=meta.get("aspect_ratio"),
                file_exists=meta.get("exists"),
                visual_mechanism="assembled-commercial-v3",
                commercial_usage_rights="sacred_ground_owned_local_edit",
                notes=(
                    "Rejected January 6 sound. Founder: not worth having sound for that. Preserve the file. Do not offer it as the next version."
                    if kind == "audio" or asset_id.endswith("-sound")
                    else "One face only. Shot A removed. Silent review cut. Original and v2 cuts are preserved. Not publishable."
                ),
            )
        )

    assets.append(
        _asset(
            asset_id="brand-logo-circle",
            local_path="config/brand/sacred-ground-logo-circle-transparent.png",
            media_kind="brand",
            original_source="Sacred Ground brand asset",
            approval_status="approved",
            associated_campaigns=[],
            commercial_usage_rights="sacred_ground_owned",
            visual_mechanism="corner-mark",
            potential_future_applications=["all social plates"],
        )
    )

    library = {
        "library": "Sacred Ground cinematic production asset library",
        "updated": "2026-12-26",
        "search_before_paid_generation": True,
        "do_not_reuse_rejected": True,
        "assets": assets,
    }
    save_library(library)
    return library


if __name__ == "__main__":
    print(json.dumps(build_jan6_library(), indent=2)[:2000])
