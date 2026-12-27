"""January 6 v4.1. Local revision of the liked v4 cut. Silent. Not publishable."""

from __future__ import annotations

import json
import os
import shutil
from datetime import datetime
from typing import Any, Dict, List, Tuple
from zoneinfo import ZoneInfo

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from marketing.paths import ROOT

from .compose import paste_logo
from .ffmpeg_runtime import run_ffmpeg
from .jan6_v2 import FPS, LOGO, SHOT_C, _extract_span, _fit, _write_video
from .jan6_v4 import RAW, _fit_top
from .profiles import profile
from .render import extract_frame
from .typography import fit_font, mobile_preview
from .validate import inspect_video

CHICAGO = ZoneInfo("America/Chicago")
SRC = os.path.join(ROOT, "assets/_look/january-2027/cinematic-jan6")
OUT = os.path.join(SRC, "v4.1")
SEE = os.path.join(ROOT, "assets/_look/january-2027/SEE-THESE/cinematic-jan6")
# Shot C opens on a different eye. Cards may enter only after that face is gone.
CARD_START = 0.90
CARD_END = 3.42
TYPE_HOLD_S = 2.85
GALAXY_RETURN_S = 0.40
IRIS_S = 0.70
EYE_HOLD_S = 0.85
OPEN_EYE_AT_S = 2.20


def _fitter(profile_id: str):
    return _fit_top if profile_id == "feed" else _fit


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


def _iris_center(eye: Image.Image) -> Tuple[int, int]:
    """Center the loop on this woman's galaxy pupil, not the cheek runes."""
    rgb = eye.convert("RGB")
    w, h = rgb.size
    px = rgb.load()
    best = None
    for y in range(int(h * 0.24), int(h * 0.40)):
        for x in range(int(w * 0.48), int(w * 0.82)):
            r, g, b = px[x, y]
            if r >= 40 or g >= 40 or b >= 45:
                continue
            gold = 0
            for dy in range(-18, 19, 3):
                for dx in range(-18, 19, 3):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < w and 0 <= yy < h:
                        rr, gg, bb = px[xx, yy]
                        if rr > 160 and 90 < gg < 200 and bb < 140 and rr > gg:
                            gold += 1
            if best is None or gold > best[0]:
                best = (gold, x, y)
    if best is None or best[0] < 12:
        return int(w * 0.65), int(h * 0.30)
    return best[1], best[2]


def _iris_to_eye(
    src: Image.Image,
    dest: Image.Image,
    progress: float,
    cx: int,
    cy: int,
) -> Image.Image:
    """Open this woman's iris out of the galaxy. One face only."""
    a = src.convert("RGBA")
    b = dest.convert("RGBA")
    w, h = a.size
    mask = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(mask)
    radius = int(max(w, h) * 1.15 * max(0.0, min(1.0, progress)))
    draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(18))
    return Image.composite(b, a, mask).convert("RGB")


def _type_frame(base: Image.Image, t: float, profile_id: str) -> Image.Image:
    """Type sits on the dark card starfield, with room between the lines."""
    spec = profile(profile_id)
    w, h = int(spec["width"]), int(spec["height"])
    canvas = base.convert("RGBA") if base.size == (w, h) else _fitter(profile_id)(base, w, h).convert("RGBA")
    veil = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    vd = ImageDraw.Draw(veil)
    band_h = int(h * (0.46 if profile_id == "vertical" else 0.42))
    for y in range(band_h):
        alpha = int(118 * (1.0 - y / max(1, band_h)))
        vd.line([(0, y), (w, y)], fill=(4, 3, 10, alpha))
    canvas = Image.alpha_composite(canvas, veil)
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if profile_id == "vertical":
        lines = [
            ("YOUR FUTURE JUST BLINKED.", 0.00, 48, 0.046),
            ("TINA", 0.20, 86, 0.112),
            ("TAROT  ·  RUNES  ·  REIKI", 0.42, 32, 0.178),
            ("TODAY  12–5", 0.62, 36, 0.236),
            ("SACRED GROUND", 0.82, 28, 0.292),
        ]
    else:
        lines = [
            ("YOUR FUTURE JUST BLINKED.", 0.00, 40, 0.040),
            ("TINA", 0.20, 70, 0.102),
            ("TAROT  ·  RUNES  ·  REIKI", 0.42, 30, 0.168),
            ("TODAY  12–5", 0.62, 34, 0.226),
            ("SACRED GROUND", 0.82, 26, 0.280),
        ]
    for text, appear, size, y_frac in lines:
        local = 0.0 if t < appear else min(1.0, (t - appear) / 0.30)
        if local <= 0:
            continue
        font = fit_font(text, int(w * 0.86), size)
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
    if t >= 0.90:
        canvas = paste_logo(canvas, LOGO)
    return canvas.convert("RGB")


def _assemble(profile_id: str, raw_frames: List[str], card_paths: List[str]) -> Dict[str, Any]:
    spec = profile(profile_id)
    w, h = int(spec["width"]), int(spec["height"])
    work = os.path.join(OUT, f"frames-{profile_id}")
    if os.path.isdir(work):
        shutil.rmtree(work)
    os.makedirs(work, exist_ok=True)
    fitter = _fitter(profile_id)
    fitted = [fitter(Image.open(path), w, h) for path in raw_frames]
    if not fitted:
        raise RuntimeError("v4_raw_frames_missing")
    duration_s = len(fitted) / 24.0
    picture_n = max(1, int(round(duration_s * FPS)))
    picture = []
    for i in range(picture_n):
        src_i = min(len(fitted) - 1, int(round(i * 24 / FPS)))
        picture.append(fitted[src_i])
    galaxy = fitted[-1]
    cards = [fitter(Image.open(path), w, h) for path in card_paths]
    if not cards:
        raise RuntimeError("card_frames_missing")
    last_card = cards[-1]
    open_i = min(len(picture) - 1, max(0, int(round(OPEN_EYE_AT_S * FPS))))
    open_eye = picture[open_i]
    cx, cy = _iris_center(open_eye)
    type_n = int(TYPE_HOLD_S * FPS)
    typed = [_type_frame(last_card, i / FPS, profile_id) for i in range(type_n)]
    galaxy_n = max(1, int(GALAXY_RETURN_S * FPS))
    galaxy_return = [galaxy] * galaxy_n
    iris_n = max(1, int(IRIS_S * FPS))
    iris = [_iris_to_eye(galaxy, open_eye, (i + 1) / iris_n, cx, cy) for i in range(iris_n)]
    eye_n = max(1, int(EYE_HOLD_S * FPS))
    eye_hold = [open_eye] * eye_n
    frames = picture + cards + typed + galaxy_return + iris + eye_hold
    for i, im in enumerate(frames):
        im.save(os.path.join(work, f"f{i:04d}.jpg"), quality=92)
    dest = os.path.join(OUT, f"jan06-cinematic-v41-{profile_id}.mp4")
    _write_video(work, dest)
    info = inspect_video(dest)
    return {
        "video": dest,
        "frames": len(frames),
        "iris_center": [cx, cy],
        "eye_frames": len(picture),
        "card_frames": len(cards),
        "inspect": {
            "width": info.get("width"),
            "height": info.get("height"),
            "duration_s": info.get("duration_s"),
            "has_audio": info.get("has_audio"),
        },
    }


def build_v41() -> Dict[str, Any]:
    if not os.path.isfile(RAW):
        raise FileNotFoundError("v4_raw_missing")
    if not os.path.isfile(SHOT_C):
        raise FileNotFoundError("card_shot_missing")
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(SEE, exist_ok=True)
    raw_dir = os.path.join(OUT, "src-raw")
    if os.path.isdir(raw_dir):
        shutil.rmtree(raw_dir)
    raw_frames = _extract_all(RAW, raw_dir)
    card_dir = os.path.join(OUT, "src-cards")
    if os.path.isdir(card_dir):
        shutil.rmtree(card_dir)
    card_paths = _extract_span(SHOT_C, card_dir, CARD_START, CARD_END)
    vertical = _assemble("vertical", raw_frames, card_paths)
    feed = _assemble("feed", raw_frames, card_paths)
    v_dur = float(vertical["inspect"]["duration_s"] or 12)
    f_dur = float(feed["inspect"]["duration_s"] or 12)
    eye_s = vertical["eye_frames"] / FPS
    card_s = vertical["card_frames"] / FPS
    thumbs = {}
    for key, src, at in (
        ("v41-closed", vertical["video"], 0.15),
        ("v41-open", vertical["video"], 2.20),
        ("v41-pupil", vertical["video"], 4.20),
        ("v41-cards", vertical["video"], eye_s + 0.70),
        ("v41-type", vertical["video"], eye_s + card_s + TYPE_HOLD_S - 0.20),
        ("v41-galaxy", vertical["video"], eye_s + card_s + TYPE_HOLD_S + 0.18),
        ("v41-iris", vertical["video"], max(0.2, v_dur - 0.40)),
        ("v41-feed-type", feed["video"], eye_s + card_s + TYPE_HOLD_S - 0.20),
        ("v41-feed-iris", feed["video"], max(0.2, f_dur - 0.40)),
    ):
        dest = os.path.join(SEE, f"jan06-cinematic-{key}.jpg")
        extract_frame(src, dest, at_s=at)
        thumbs[key] = dest
    mobile = os.path.join(SEE, "jan06-cinematic-v41-type-mobile.jpg")
    mobile_preview(Image.open(thumbs["v41-type"]), mobile)
    report = {
        "ok": True,
        "built_at": datetime.now(CHICAGO).isoformat(),
        "label": "EXPERIMENTAL CINEMATIC TEST — NOT FOR PUBLISH",
        "audio": "silent",
        "paid_generation": False,
        "v4_preserved": True,
        "raw": RAW,
        "card_span_s": [CARD_START, CARD_END],
        "vertical": vertical,
        "feed": feed,
        "thumbs": thumbs,
        "mobile": mobile,
        "edit_notes": [
            "V4 eye sequence stays intact.",
            "Cards begin after the Shot C face is gone.",
            "Type sits on the darker card starfield with more room between lines.",
            "Final galaxy opens back into this same woman's iris so the cut can loop.",
            "Silent. No new paid generation.",
        ],
        "note": "Founder review only. Not scheduled. Not published. Not Founder-approved.",
    }
    with open(os.path.join(OUT, "jan06-v41-report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    return report


if __name__ == "__main__":
    print(json.dumps(build_v41(), indent=2))
