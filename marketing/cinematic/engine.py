"""Cinematic Morning Engine stage map. Each stage is independently replaceable."""

from __future__ import annotations

from typing import Any, Dict, List

from .audio import audio_status
from .cost import spend_limits
from .ffmpeg_runtime import discover_ffmpeg
from .memory import init_memory, list_rejections
from .models import comparison_status
from .profiles import engine_config

STAGES: List[str] = [
    "live_business_information_retrieval",
    "practitioner_and_service_verification",
    "creative_concept_development",
    "creative_memory_retrieval",
    "originality_evaluation",
    "creative_scoring",
    "storyboard_development",
    "shot_sequencing",
    "first_frame_image_generation",
    "additional_keyframe_generation",
    "cinematic_motion_generation",
    "video_assembly",
    "visual_effects",
    "motion_graphics",
    "kinetic_typography",
    "brand_integration",
    "sound_design",
    "multiple_aspect_ratio_rendering",
    "technical_validation",
    "founder_review",
    "founder_approval",
    "publishing_eligibility",
    "performance_tracking",
    "creative_memory_updates",
]


def engine_status() -> Dict[str, Any]:
    init_memory()
    ffmpeg = discover_ffmpeg()
    cfg = engine_config()
    return {
        "engine": cfg.get("engine"),
        "phase": cfg.get("phase"),
        "stages": STAGES,
        "ffmpeg": ffmpeg,
        "spend": spend_limits(),
        "models": comparison_status(),
        "audio": audio_status(),
        "rejection_memory_count": len(list_rejections()),
        "publishes": False,
        "legacy_flyer_engine_preserved": True,
    }
