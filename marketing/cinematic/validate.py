"""Inspect actual media. Requested generation parameters are not evidence."""

from __future__ import annotations

import os
from typing import Any, Dict, Optional, Tuple

from PIL import Image, ImageFilter, ImageStat

from .ffmpeg_runtime import probe
from .profiles import feed_safe_for_instagram_feed, profile


def inspect_image(path: str) -> Dict[str, Any]:
    if not os.path.isfile(path):
        return {"ok": False, "reason": "missing_file", "path": path}
    with Image.open(path) as im:
        im.load()
        width, height = im.size
        gray = im.convert("L")
        sharpness = float(ImageStat.Stat(gray.filter(ImageFilter.FIND_EDGES)).mean[0])
        extrema = gray.getextrema()
    ratio = width / height if height else 0
    native_1080_1920 = width == 1080 and height == 1920
    return {
        "ok": True,
        "path": path,
        "width": width,
        "height": height,
        "aspect_ratio": round(ratio, 4),
        "native_1080x1920": native_1080_1920,
        "upscaled": False,
        "sharpness_edge_mean": round(sharpness, 3),
        "luma_extrema": extrema,
        "instagram_feed_safe": feed_safe_for_instagram_feed(width, height),
        "meets_vertical_master": native_1080_1920,
        "flag_for_replacement": min(width, height) < 1080,
    }


def inspect_video(path: str) -> Dict[str, Any]:
    info = probe(path)
    width = int(info.get("width") or 0)
    height = int(info.get("height") or 0)
    info["instagram_feed_safe"] = feed_safe_for_instagram_feed(width, height)
    info["ok"] = bool(width and height and info.get("video_codec"))
    return info


def classify_resolution(
    native: Tuple[int, int],
    exported: Tuple[int, int],
) -> Dict[str, Any]:
    upscaled = exported[0] > native[0] or exported[1] > native[1]
    return {
        "native_width": native[0],
        "native_height": native[1],
        "exported_width": exported[0],
        "exported_height": exported[1],
        "upscaled": upscaled,
        "represent_as_native_1080p": (not upscaled) and exported == (1080, 1920),
        "flag_for_replacement": native[0] < 1080 or native[1] < 1920,
    }


def validate_against_profile(path: str, profile_id: str, *, kind: str) -> Dict[str, Any]:
    spec = profile(profile_id)
    inspected = inspect_video(path) if kind == "video" else inspect_image(path)
    matches = (
        inspected.get("width") == int(spec["width"])
        and inspected.get("height") == int(spec["height"])
    )
    inspected["profile"] = profile_id
    inspected["matches_profile"] = matches
    inspected["technical_pass"] = bool(inspected.get("ok") and matches)
    return inspected
