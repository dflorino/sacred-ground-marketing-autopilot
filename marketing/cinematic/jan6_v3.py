"""January 6 v3. One face only. Existing footage. Not publishable."""

from __future__ import annotations

import json
import math
import os
import shutil
import wave
from datetime import datetime
from typing import Any, Dict, List
from zoneinfo import ZoneInfo

import numpy as np
from PIL import Image

from marketing.paths import ROOT

from .continuity import JAN6_PRIMARY, jan6_v3_continuity
from .ffmpeg_runtime import run_ffmpeg
from .jan6_v2 import (
    ORIGINAL_FEED,
    ORIGINAL_VERTICAL,
    SHOT_B,
    SHOT_C,
    _blend,
    _extract_span,
    _fit,
    _iris,
    _type_frame,
    _write_video,
)
from .profiles import profile
from .render import extract_frame
from .typography import mobile_preview
from .validate import inspect_video

CHICAGO = ZoneInfo("America/Chicago")
SRC = os.path.join(ROOT, "assets/_look/january-2027/cinematic-jan6")
OUT = os.path.join(SRC, "v3")
SEE = os.path.join(ROOT, "assets/_look/january-2027/SEE-THESE/cinematic-jan6")
V2_VERTICAL = os.path.join(SRC, "v2/jan06-cinematic-v2-vertical.mp4")
FPS = 30


def write_atmosphere(dest: str, duration: float) -> str:
    """Restrained original soundscape. No licensed music. No per-cut gimmicks."""
    sr = 44100
    n = int(sr * duration)
    t = np.arange(n) / sr
    fade_in = np.clip(t / 0.9, 0, 1)
    fade_out = np.clip((duration - t) / 1.35, 0, 1)
    bed = 0.11 * np.sin(2 * math.pi * 49.0 * t)
    bed += 0.045 * np.sin(2 * math.pi * 73.5 * t + 0.4)
    rng = np.random.default_rng(6)
    noise = rng.normal(0, 1, n).astype(np.float32)
    # Soft rising air as the camera approaches the galaxy.
    rise = np.clip((t - 0.55) / 1.7, 0, 1) * np.clip((3.3 - t) / 0.8, 0, 1)
    air = np.convolve(noise, np.ones(48) / 48, mode="same") * 0.035 * rise
    # Delicate crystalline partial, long and quiet, not a chime hit.
    crystal_env = np.clip((t - 1.35) / 0.55, 0, 1) * np.clip((4.1 - t) / 1.1, 0, 1)
    crystal = crystal_env * (
        0.018 * np.sin(2 * math.pi * 1174.0 * t)
        + 0.010 * np.sin(2 * math.pi * 1760.0 * t + 0.7)
    )
    # Gentle dimensional swell into the cards.
    card_env = np.clip((t - 3.15) / 0.7, 0, 1) * np.clip((5.4 - t) / 0.9, 0, 1)
    cards = card_env * 0.04 * np.sin(2 * math.pi * 61.0 * t)
    audio = (bed + air + crystal + cards) * fade_in * fade_out
    peak = float(np.max(np.abs(audio))) or 1.0
    audio = np.clip(audio / peak * 0.34, -1, 1).astype(np.float32)
    pcm = (audio * 32767).astype(np.int16)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with wave.open(dest, "w") as fh:
        fh.setnchannels(1)
        fh.setsampwidth(2)
        fh.setframerate(sr)
        fh.writeframes(pcm.tobytes())
    return dest


def _assemble_profile(profile_id: str) -> Dict[str, Any]:
    spec = profile(profile_id)
    w, h = int(spec["width"]), int(spec["height"])
    work = os.path.join(OUT, f"frames-{profile_id}")
    if os.path.isdir(work):
        shutil.rmtree(work)
    os.makedirs(work, exist_ok=True)
    tmp_root = os.path.join(OUT, f"src-{profile_id}")
    if os.path.isdir(tmp_root):
        shutil.rmtree(tmp_root)
    # Shot A is a different woman. Shot C begins inside the pupil, after the face is gone.
    spans = [
        (SHOT_B, 0.00, 3.35, "b"),
        (SHOT_C, 1.18, 3.42, "c"),
    ]
    frames: List[Image.Image] = []
    for src, start, end, prefix in spans:
        paths = _extract_span(src, os.path.join(tmp_root, prefix), start, end)
        frames.extend(_fit(Image.open(path), w, h) for path in paths)
    # Hard match cut: galaxy iris into the card world. A dissolve ghosts two images.
    fade = 0
    b_end = len(
        [
            name
            for name in os.listdir(os.path.join(tmp_root, "b"))
            if name.endswith(".jpg")
        ]
    )
    if fade and len(frames) > fade * 2:
        for i in range(fade):
            idx = b_end - fade + i
            frames[idx] = _blend(frames[idx], frames[min(len(frames) - 1, b_end + i)], (i + 1) / (fade + 1))
    last_card = frames[-1]
    opening = frames[0]
    type_n = int(3.55 * FPS)
    type_frames = [_type_frame(last_card, i / FPS, profile_id) for i in range(type_n)]
    loop_n = int(0.50 * FPS)
    loop_frames = [_iris(type_frames[-1], opening, (i + 1) / loop_n, w, h) for i in range(loop_n)]
    all_frames = frames + type_frames + loop_frames
    for i, im in enumerate(all_frames):
        im.save(os.path.join(work, f"f{i:04d}.jpg"), quality=92)
    silent = os.path.join(OUT, f"jan06-cinematic-v3-{profile_id}.mp4")
    _write_video(work, silent)
    info = inspect_video(silent)
    return {
        "video": silent,
        "duration_s": round(len(all_frames) / FPS, 3),
        "frames": len(all_frames),
        "inspect": {
            "width": info.get("width"),
            "height": info.get("height"),
            "duration_s": info.get("duration_s"),
            "has_audio": info.get("has_audio"),
            "video_codec": info.get("video_codec"),
        },
    }


def build_v3() -> Dict[str, Any]:
    if not os.path.isfile(ORIGINAL_VERTICAL) or not os.path.isfile(ORIGINAL_FEED):
        raise FileNotFoundError("original_jan6_cut_missing")
    if not os.path.isfile(V2_VERTICAL):
        raise FileNotFoundError("v2_jan6_cut_missing")
    continuity = jan6_v3_continuity()
    if not continuity["ok"]:
        raise RuntimeError(f"character_continuity_failed:{continuity}")
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(SEE, exist_ok=True)
    vertical = _assemble_profile("vertical")
    feed = _assemble_profile("feed")
    # Founder Dec 26, 2026 2:12pm CT: sound is not worth having on this commercial.
    # Preserve rejected sound files. Do not mix them into the proposed review cut.
    thumbs = {}
    for key, src, at in (
        ("v3-open", vertical["video"], 0.12),
        ("v3-galaxy", vertical["video"], 2.40),
        ("v3-cards", vertical["video"], 4.20),
        ("v3-type", vertical["video"], 7.40),
        ("v3-loop", vertical["video"], max(0.2, vertical["duration_s"] - 0.16)),
        ("v3-feed-type", feed["video"], 7.40),
    ):
        dest = os.path.join(SEE, f"jan06-cinematic-{key}.jpg")
        extract_frame(src, dest, at_s=at)
        thumbs[key] = dest
    mobile = os.path.join(SEE, "jan06-cinematic-v3-type-mobile.jpg")
    mobile_preview(Image.open(thumbs["v3-type"]), mobile)
    report = {
        "ok": True,
        "label": "EXPERIMENTAL V3 RECUT — NOT FOR PUBLISH",
        "paid_generation": False,
        "original_cut_preserved": True,
        "v2_cut_preserved": True,
        "primary_character": JAN6_PRIMARY,
        "continuity": continuity,
        "removed_face": "jan6-shot-a closed-eye woman. Different person from the galaxy-eye woman.",
        "vertical_silent": vertical,
        "feed_silent": feed,
        "proposed_review": "silent",
        "sound_decision": "Founder Dec 26, 2026 2:12pm CT: the sound is still terrible, and it is not worth having sound for that.",
        "rejected_sound_preserved": {
            "vertical_sound": os.path.join(OUT, "jan06-cinematic-v3-vertical-sound.mp4"),
            "feed_sound": os.path.join(OUT, "jan06-cinematic-v3-feed-sound.mp4"),
            "atmosphere": os.path.join(OUT, "jan06-cinematic-v3-atmosphere.wav"),
        },
        "thumbs": thumbs,
        "mobile": mobile,
        "edit_notes": [
            "Shot A removed. Cropping cannot turn two women into one.",
            "Shot B never closes the eye, so the commercial opens on the galaxy-eye woman.",
            "Cards begin after the pupil face is gone.",
            "V2 pacing and typography stay. Loop returns to the same woman.",
            "January 6 review copies are silent. Rejected sound files stay on disk.",
        ],
        "review_urls": {
            "vertical_silent": {
                "media_id": 37142,
                "url": "https://shopsacredground.com/wp-content/uploads/jan06-cinematic-v3-vertical.mp4",
            },
            "feed_silent": {
                "media_id": 37144,
                "url": "https://shopsacredground.com/wp-content/uploads/jan06-cinematic-v3-feed.mp4",
            },
        },
        "scheduled": False,
        "published": False,
        "built_at": datetime.now(CHICAGO).isoformat(),
    }
    with open(os.path.join(OUT, "jan06-cinematic-v3-report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    return report


if __name__ == "__main__":
    print(json.dumps(build_v3(), indent=2))
