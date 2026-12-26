"""January 6 cinematic assembly. Experimental. Not publishable."""

from __future__ import annotations

import json
import os
import shutil
from datetime import datetime
from typing import Any, Dict, List
from zoneinfo import ZoneInfo

from PIL import Image, ImageEnhance, ImageFilter

from marketing.paths import ROOT

from .compose import paste_logo
from .ffmpeg_runtime import run_ffmpeg
from .manifest import empty_manifest, save_manifest
from .profiles import profile
from .render import concat_videos, extract_frame, normalize_fps
from .typography import GOLD, mobile_preview, title_sequence_frame
from .validate import inspect_image, inspect_video

CHICAGO = ZoneInfo("America/Chicago")
OUT_DIR = os.path.join(ROOT, "assets/_look/january-2027/cinematic-jan6")
SHOT_DIR = os.path.join(OUT_DIR, "shots")
SEE_DIR = os.path.join(ROOT, "assets/_look/january-2027/SEE-THESE/cinematic-jan6")
LOGO = os.path.join(ROOT, "config/brand/sacred-ground-logo-circle-transparent.png")
ENERGY = os.path.join(OUT_DIR, "stills/shot-d-37132.jpg")

SHOTS = {
    "A": os.path.join(SHOT_DIR, "shot-a.mp4"),
    "B": os.path.join(SHOT_DIR, "shot-b.mp4"),
    "C": os.path.join(SHOT_DIR, "shot-c-lastframe.mp4"),
}

LINES = [
    {"text": "YOUR FUTURE JUST BLINKED.", "size": 58, "appear_at": 0.0},
    {"text": "Tina", "size": 64, "appear_at": 0.35},
    {"text": "Tarot · Runes · Reiki", "size": 42, "appear_at": 0.7},
    {"text": "Today 12–5", "size": 42, "appear_at": 1.05},
    {"text": "Sacred Ground", "size": 40, "appear_at": 1.35},
]


def _fit_cover(im: Image.Image, w: int, h: int) -> Image.Image:
    im = im.convert("RGB")
    scale = max(w / im.width, h / im.height)
    nw, nh = int(im.width * scale + 0.5), int(im.height * scale + 0.5)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - w) // 2
    top = max(0, (nh - h) // 2)
    return im.crop((left, top, left + w, top + h))


def _energy_frame(profile_id: str, t: float, duration: float) -> Image.Image:
    spec = profile(profile_id)
    w, h = int(spec["width"]), int(spec["height"])
    base = _fit_cover(Image.open(ENERGY), w, h)
    progress = 0.0 if duration <= 0 else max(0.0, min(1.0, t / duration))
    bright = ImageEnhance.Brightness(base).enhance(1.0 + 0.35 * progress)
    glow = bright.filter(ImageFilter.GaussianBlur(radius=1.2 + 6.0 * progress))
    mixed = Image.blend(bright, glow, 0.25 * progress)
    return mixed


def _write_local_shot(profile_id: str, name: str, duration: float, maker) -> str:
    spec = profile(profile_id)
    fps = int(spec["fps"])
    frame_dir = os.path.join(OUT_DIR, f"frames-{profile_id}-{name}")
    os.makedirs(frame_dir, exist_ok=True)
    n = int(round(duration * fps))
    for i in range(n):
        frame = maker(i / fps, duration)
        frame.convert("RGB").save(os.path.join(frame_dir, f"f{i:04d}.jpg"), quality=92)
    dest = os.path.join(SHOT_DIR, f"{name}-{profile_id}.mp4")
    run_ffmpeg(
        [
            "-framerate",
            str(fps),
            "-i",
            os.path.join(frame_dir, "f%04d.jpg"),
            "-r",
            str(fps),
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-an",
            dest,
        ],
        timeout=180,
    )
    return dest


def _scale_to_profile(src: str, dest: str, profile_id: str) -> str:
    spec = profile(profile_id)
    w, h, fps = int(spec["width"]), int(spec["height"]), int(spec["fps"])
    if profile_id == "vertical":
        vf = f"scale={w}:{h}:flags=lanczos,fps={fps},format=yuv420p"
    else:
        # Independent 4:5 crop from the vertical master. Not a stretch.
        vf = (
            f"scale={w}:-2:flags=lanczos,"
            f"crop={w}:{h}:(iw-{w})/2:(ih-{h})/2,"
            f"fps={fps},format=yuv420p"
        )
    run_ffmpeg(["-i", src, "-vf", vf, "-c:v", "libx264", "-an", dest], timeout=180)
    return dest


def assemble() -> Dict[str, Any]:
    os.makedirs(SHOT_DIR, exist_ok=True)
    os.makedirs(SEE_DIR, exist_ok=True)
    outputs: Dict[str, Any] = {}
    for profile_id in ("vertical", "feed"):
        scaled = []
        for shot_id, src in SHOTS.items():
            dest = os.path.join(SHOT_DIR, f"{shot_id.lower()}-{profile_id}-30.mp4")
            _scale_to_profile(src, dest, profile_id)
            scaled.append(dest)

        def d_maker(t: float, duration: float, pid: str = profile_id) -> Image.Image:
            return _energy_frame(pid, t, duration)

        def e_maker(t: float, duration: float, pid: str = profile_id) -> Image.Image:
            spec = profile(pid)
            w, h = int(spec["width"]), int(spec["height"])
            bg = _energy_frame(pid, duration, duration).convert("RGBA")
            # Darken center so gold type stays readable.
            veil = Image.new("RGBA", (w, h), (6, 4, 10, 110))
            bg = Image.alpha_composite(bg, veil)
            lines = []
            for i, line in enumerate(LINES):
                item = dict(line)
                item["y"] = int(h * (0.30 + i * 0.09))
                if pid == "feed":
                    item["size"] = max(36, int(line["size"] * 0.86))
                lines.append(item)
            type_frame = title_sequence_frame(
                profile_id=pid, t=t, duration=duration, lines=lines, background=(0, 0, 0, 0)
            )
            composed = Image.alpha_composite(bg, type_frame)
            composed = paste_logo(composed, LOGO)
            return composed

        d_path = _write_local_shot(profile_id, "d", 1.5, d_maker)
        e_path = _write_local_shot(profile_id, "e", 3.5, e_maker)
        dest = os.path.join(OUT_DIR, f"jan06-cinematic-{profile_id}.mp4")
        concat_videos(scaled + [d_path, e_path], dest)
        info = inspect_video(dest)
        thumb = os.path.join(SEE_DIR, f"jan06-cinematic-{profile_id}-open.jpg")
        type_thumb = os.path.join(SEE_DIR, f"jan06-cinematic-{profile_id}-type.jpg")
        extract_frame(dest, thumb, at_s=0.15)
        extract_frame(dest, type_thumb, at_s=max(0.2, float(info.get("duration_s") or 16) - 0.4))
        outputs[profile_id] = {
            "video": dest,
            "inspect": {k: info.get(k) for k in ("width", "height", "duration_s", "fps", "video_codec", "has_audio")},
            "open_thumb": thumb,
            "type_thumb": type_thumb,
        }

    type_frame = Image.open(outputs["vertical"]["type_thumb"])
    mobile = os.path.join(SEE_DIR, "jan06-cinematic-type-mobile.jpg")
    mobile_preview(type_frame, mobile)

    # Review stills of the paid shots.
    review_stills = {
        "shot-a-open.jpg": os.path.join(SHOT_DIR, "a-first.jpg"),
        "shot-b-open.jpg": os.path.join(SHOT_DIR, "b-first.jpg"),
        "shot-b-close.jpg": os.path.join(SHOT_DIR, "b-last.jpg"),
        "shot-c-cards.jpg": os.path.join(SHOT_DIR, "c-lf-mid.jpg"),
    }
    for name, src in review_stills.items():
        shutil.copy2(src, os.path.join(SEE_DIR, name))

    report = {
        "ok": True,
        "label": "EXPERIMENTAL CINEMATIC TEST — NOT FOR PUBLISH",
        "publishable": False,
        "founder_approved": False,
        "silent": True,
        "practitioner": "Tina",
        "hours": "12:00-17:00 America/Chicago",
        "calendar_id": 34868,
        "outputs": outputs,
        "mobile_preview": mobile,
        "paid_shots": {
            "A": inspect_video(SHOTS["A"]),
            "B": inspect_video(SHOTS["B"]),
            "C": inspect_video(SHOTS["C"]),
        },
        "built_at": datetime.now(CHICAGO).isoformat(),
    }
    # Drop bulky ffmpeg raw text from paid shot inspects.
    for shot in report["paid_shots"].values():
        shot.pop("raw", None)
    manifest = empty_manifest("2027-01-06")
    manifest.update(
        {
            "title": "YOUR FUTURE JUST BLINKED",
            "practitioner": "Tina",
            "services": "Tarot · Runes · Reiki",
            "calendar_ids": [34868],
            "verified_hours": "12:00-17:00 America/Chicago",
            "status": "experimental",
            "experimental": True,
            "founder_approved": False,
            "publishing_eligible": False,
            "label": report["label"],
            "assets": {
                "vertical_video": outputs["vertical"]["video"],
                "feed_video": outputs["feed"]["video"],
                "typography": outputs["vertical"]["type_thumb"],
            },
            "audio_status": "silent",
            "built_at": report["built_at"],
        }
    )
    report["manifest"] = save_manifest(manifest)
    with open(os.path.join(OUT_DIR, "jan06-cinematic-report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    return report


if __name__ == "__main__":
    print(json.dumps(assemble(), indent=2))
