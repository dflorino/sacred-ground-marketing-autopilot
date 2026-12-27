"""January 6 v4. One silent remake. Same galaxy-eye woman. Not publishable."""

from __future__ import annotations

import json
import os
import shutil
from datetime import datetime
from typing import Any, Dict, List
from zoneinfo import ZoneInfo

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from marketing.paths import ROOT

from .compose import paste_logo
from .ffmpeg_runtime import run_ffmpeg
from .jan6_v2 import FPS, LOGO, _fit, _write_video
from .profiles import profile
from .render import extract_frame
from .typography import fit_font, mobile_preview
from .validate import inspect_video

CHICAGO = ZoneInfo("America/Chicago")
SRC = os.path.join(ROOT, "assets/_look/january-2027/cinematic-jan6")
OUT = os.path.join(SRC, "v4")
SEE = os.path.join(ROOT, "assets/_look/january-2027/SEE-THESE/cinematic-jan6")
RAW = os.path.join(OUT, "jan06-v4-raw.mp4")
HOLD_S = 2.6


def _fit_top(im: Image.Image, w: int, h: int) -> Image.Image:
    """Keep the dark upper starfield so type is not pushed onto the ring."""
    im = im.convert("RGB")
    scale = max(w / im.width, h / im.height)
    nw, nh = int(im.width * scale + 0.5), int(im.height * scale + 0.5)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - w) // 2
    return im.crop((left, 0, left + w, h))


def _type_frame(base: Image.Image, t: float, profile_id: str) -> Image.Image:
    """Ivory type sits in the dark upper starfield, off the ring and the pupil star."""
    spec = profile(profile_id)
    w, h = int(spec["width"]), int(spec["height"])
    canvas = base.convert("RGBA") if base.size == (w, h) else (
        _fit_top(base, w, h) if profile_id == "feed" else _fit(base, w, h)
    ).convert("RGBA")
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if profile_id == "vertical":
        lines = [
            ("YOUR FUTURE JUST BLINKED.", 0.00, 46, 0.028),
            ("TINA", 0.16, 78, 0.068),
            ("TAROT  ·  RUNES  ·  REIKI", 0.32, 30, 0.122),
            ("TODAY  12–5", 0.46, 34, 0.148),
            ("SACRED GROUND", 0.60, 28, 0.174),
        ]
    else:
        lines = [
            ("YOUR FUTURE JUST BLINKED.", 0.00, 38, 0.028),
            ("TINA", 0.16, 64, 0.072),
            ("TAROT  ·  RUNES  ·  REIKI", 0.32, 28, 0.138),
            ("TODAY  12–5", 0.46, 32, 0.172),
            ("SACRED GROUND", 0.60, 26, 0.206),
        ]
    for text, appear, size, y_frac in lines:
        local = 0.0 if t < appear else min(1.0, (t - appear) / 0.28)
        if local <= 0:
            continue
        font = fit_font(text, int(w * 0.78), size)
        bbox = font.getbbox(text)
        tw = bbox[2] - bbox[0]
        x = (w - tw) // 2
        y = int(h * y_frac)
        mask = Image.new("L", (w, h), 0)
        md = ImageDraw.Draw(mask)
        md.rectangle((0, 0, int(w * local), h), fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(8))
        layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.text((x, y), text, font=font, fill=(255, 236, 186, int(255 * local)))
        layer.putalpha(
            Image.fromarray(
                np.minimum(np.array(layer.split()[-1]), np.array(mask)).astype(np.uint8)
            )
        )
        overlay = Image.alpha_composite(overlay, layer)
    canvas = Image.alpha_composite(canvas, overlay)
    if t >= 0.85:
        canvas = paste_logo(canvas, LOGO)
    return canvas.convert("RGB")


def _extract_all(src: str, dest_dir: str) -> List[str]:
    os.makedirs(dest_dir, exist_ok=True)
    run_ffmpeg(
        ["-i", src, "-vsync", "0", os.path.join(dest_dir, "r%04d.jpg")],
        timeout=120,
    )
    return [
        os.path.join(dest_dir, name)
        for name in sorted(os.listdir(dest_dir))
        if name.endswith(".jpg")
    ]


def _assemble(profile_id: str, raw_frames: List[str]) -> Dict[str, Any]:
    spec = profile(profile_id)
    w, h = int(spec["width"]), int(spec["height"])
    work = os.path.join(OUT, f"frames-{profile_id}")
    if os.path.isdir(work):
        shutil.rmtree(work)
    os.makedirs(work, exist_ok=True)
    fitter = _fit_top if profile_id == "feed" else _fit
    fitted = [fitter(Image.open(path), w, h) for path in raw_frames]
    if not fitted:
        raise RuntimeError("v4_raw_frames_missing")
    # Keep the whole take, resampled from 24 fps to 30 fps, then hold for type.
    duration_s = len(fitted) / 24.0
    picture_n = max(1, int(round(duration_s * FPS)))
    picture = []
    for i in range(picture_n):
        src_i = min(len(fitted) - 1, int(round(i * 24 / FPS)))
        picture.append(fitted[src_i])
    hold_src = fitted[-1]
    hold_n = int(HOLD_S * FPS)
    typed = [_type_frame(hold_src, i / FPS, profile_id) for i in range(hold_n)]
    frames = picture + typed
    for i, im in enumerate(frames):
        im.save(os.path.join(work, f"f{i:04d}.jpg"), quality=92)
    dest = os.path.join(OUT, f"jan06-cinematic-v4-{profile_id}.mp4")
    _write_video(work, dest)
    info = inspect_video(dest)
    return {
        "video": dest,
        "frames": len(frames),
        "inspect": {
            "width": info.get("width"),
            "height": info.get("height"),
            "duration_s": info.get("duration_s"),
            "has_audio": info.get("has_audio"),
        },
    }


def build_v4() -> Dict[str, Any]:
    if not os.path.isfile(RAW):
        raise FileNotFoundError("v4_raw_missing")
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(SEE, exist_ok=True)
    raw_dir = os.path.join(OUT, "src-raw")
    if os.path.isdir(raw_dir):
        shutil.rmtree(raw_dir)
    raw_frames = _extract_all(RAW, raw_dir)
    vertical = _assemble("vertical", raw_frames)
    feed = _assemble("feed", raw_frames)
    thumbs = {}
    for key, src, at in (
        ("v4-closed", vertical["video"], 0.15),
        ("v4-open", vertical["video"], 2.20),
        ("v4-pupil", vertical["video"], 4.20),
        ("v4-type", vertical["video"], max(0.2, float(vertical["inspect"]["duration_s"] or 6) - 0.25)),
        ("v4-feed-type", feed["video"], max(0.2, float(feed["inspect"]["duration_s"] or 6) - 0.25)),
    ):
        dest = os.path.join(SEE, f"jan06-cinematic-{key}.jpg")
        extract_frame(src, dest, at_s=at)
        thumbs[key] = dest
    mobile = os.path.join(SEE, "jan06-cinematic-v4-type-mobile.jpg")
    mobile_preview(Image.open(thumbs["v4-type"]), mobile)
    report = {
        "ok": True,
        "built_at": datetime.now(CHICAGO).isoformat(),
        "label": "EXPERIMENTAL CINEMATIC TEST — NOT FOR PUBLISH",
        "audio": "silent",
        "master_reference": "assets/_look/january-2027/cinematic-jan6/stills/shot-b-open-37134.jpg",
        "closed_eye_still": "assets/_look/january-2027/cinematic-jan6/v4/stills/closed-eye-master.png",
        "raw": RAW,
        "vertical": vertical,
        "feed": feed,
        "thumbs": thumbs,
        "mobile": mobile,
        "note": "Founder review only. Not scheduled. Not published. Not Founder-approved.",
    }
    with open(os.path.join(OUT, "jan06-v4-report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
    return report


if __name__ == "__main__":
    print(json.dumps(build_v4(), indent=2))
