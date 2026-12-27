"""January 24 crystalline-bird review cut. Existing premium footage only. Not publishable."""

from __future__ import annotations

import json
import os
import shutil
from datetime import datetime
from typing import Any, Dict, List, Tuple
from zoneinfo import ZoneInfo

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from marketing.paths import ROOT

from .compose import paste_logo
from .ffmpeg_runtime import run_ffmpeg
from .jan6_v2 import FPS, LOGO
from .profiles import profile
from .render import encode_frames_to_mp4, extract_frame
from .typography import mobile_preview
from .validate import inspect_video

CHICAGO = ZoneInfo("America/Chicago")
SRC = os.path.join(
    ROOT,
    "assets/_look/december-2026/model-comparison/videos/cmp-b-x-ai-grok-imagine-video-1.5.mp4",
)
OUT = os.path.join(ROOT, "assets/_look/january-2027/cinematic-jan24-bird")
SEE = os.path.join(ROOT, "assets/_look/january-2027/SEE-THESE/cinematic-jan24-bird")
HOLD_S = 3.2
HEADLINE_AT = 5.05
FACTS_AT = 6.35
CONTACT_AT = 0.70
AVENIR = "/System/Library/Fonts/Avenir Next.ttc"
GOLD = (238, 191, 42, 255)
HEADLINE = (
    "NOT EVERYTHING",
    "MADE OF STONE",
    "IS MEANT TO",
    "STAND STILL.",
)


def _font(size: int, index: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(AVENIR, size, index=index)


def _paste_logo_in_box(
    canvas: Image.Image,
    logo_path: str,
    box: Tuple[int, int, int, int],
    *,
    opacity: float = 0.85,
) -> Image.Image:
    pic_x, pic_y, pic_w, pic_h = box
    out = canvas.convert("RGBA")
    logo = Image.open(logo_path).convert("RGBA")
    target_w = max(56, int(pic_w * 0.13))
    ratio = target_w / logo.width
    logo = logo.resize((target_w, int(logo.height * ratio)), Image.Resampling.LANCZOS)
    alpha = logo.split()[-1].point(lambda p: int(p * opacity))
    logo.putalpha(alpha)
    x = pic_x + int(pic_w * 0.05)
    y = pic_y + pic_h - logo.height - int(pic_h * 0.04)
    out.alpha_composite(logo, (x, y))
    return out


def _fit_vertical(im: Image.Image, w: int, h: int) -> Image.Image:
    """Keep the full original height. Never crop the selenite or the bird."""
    im = im.convert("RGB")
    scale = h / im.height
    nw, nh = int(im.width * scale + 0.5), h
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    if nw == w:
        return im
    if nw > w:
        left = (nw - w) // 2
        return im.crop((left, 0, left + w, h))
    canvas = Image.new("RGB", (w, h), im.getpixel((0, 0)))
    canvas.paste(im, ((w - nw) // 2, 0))
    return canvas


def _edge_fill(im: Image.Image) -> Tuple[int, int, int]:
    arr = np.asarray(im.convert("RGB"))
    sample = np.concatenate([arr[:, :8].reshape(-1, 3), arr[:, -8:].reshape(-1, 3)], axis=0)
    color = np.median(sample, axis=0)
    return int(color[0]), int(color[1]), int(color[2])


def _fit_feed(im: Image.Image, w: int, h: int) -> Tuple[Image.Image, Tuple[int, int, int, int]]:
    """Fit the entire 9:16 take inside 4:5. The wand and bird stay whole."""
    im = im.convert("RGB")
    scale = min(w / im.width, h / im.height)
    nw, nh = int(im.width * scale + 0.5), int(im.height * scale + 0.5)
    fitted = im.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (w, h), _edge_fill(fitted))
    x = (w - nw) // 2
    y = (h - nh) // 2
    canvas.paste(fitted, (x, y))
    return canvas, (x, y, nw, nh)


def _text_width(font: ImageFont.FreeTypeFont, text: str) -> int:
    bbox = font.getbbox(text)
    return int(bbox[2] - bbox[0])


def _fit_line(text: str, max_width: int, start: int, index: int, minimum: int) -> ImageFont.FreeTypeFont:
    size = start
    while size > minimum:
        font = _font(size, index)
        if _text_width(font, text) <= max_width:
            return font
        size -= 2
    return _font(minimum, index)


def _draw_centered(
    overlay: Image.Image,
    text: str,
    y: int,
    font: ImageFont.FreeTypeFont,
    fill: Tuple[int, int, int, int],
    opacity: float,
) -> None:
    if opacity <= 0:
        return
    w, h = overlay.size
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    tw = _text_width(font, text)
    x = (w - tw) // 2
    rgba = (fill[0], fill[1], fill[2], int(255 * max(0.0, min(1.0, opacity))))
    draw.text((x, y), text, font=font, fill=rgba)
    overlay.alpha_composite(layer)


def _appear(t: float, start: float, fade: float = 0.32) -> float:
    if t < start:
        return 0.0
    return min(1.0, (t - start) / fade)


def _type_frame(base: Image.Image, t: float, profile_id: str) -> Image.Image:
    spec = profile(profile_id)
    w, h = int(spec["width"]), int(spec["height"])
    picture_box = (0, 0, w, h)
    if profile_id == "feed":
        fitted, picture_box = _fit_feed(base, w, h)
        canvas = fitted.convert("RGBA")
    else:
        canvas = _fit_vertical(base, w, h).convert("RGBA")
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pic_x, pic_y, pic_w, pic_h = picture_box
    max_w = int(pic_w * 0.86)
    if profile_id == "vertical":
        headline_size, fact_size, contact_size = 58, 32, 26
        headline_y, fact_y, contact_y = int(h * 0.66), int(h * 0.84), int(h * 0.935)
        line_gap = 64
    else:
        headline_size, fact_size, contact_size = 34, 22, 20
        headline_y = pic_y + int(pic_h * 0.66)
        fact_y = pic_y + int(pic_h * 0.84)
        contact_y = pic_y + int(pic_h * 0.935)
        line_gap = 40
    head_op = _appear(t, HEADLINE_AT)
    for i, line in enumerate(HEADLINE):
        font = _fit_line(line, max_w, headline_size, 8, 32)
        _draw_centered(overlay, line, headline_y + i * line_gap, font, GOLD, head_op)
    fact_op = _appear(t, FACTS_AT)
    today = _fit_line("TODAY  ·  SUNDAY, JANUARY 24", max_w, fact_size - 4, 2, 22)
    janel = _fit_line("DIVINE INSIGHT WITH JANEL  ·  1–5", max_w, fact_size, 0, 22)
    workshop = _fit_line("SELENITE WAND WORKSHOP  ·  3–5", max_w, fact_size, 0, 22)
    _draw_centered(overlay, "TODAY  ·  SUNDAY, JANUARY 24", fact_y, today, GOLD, fact_op)
    _draw_centered(overlay, "DIVINE INSIGHT WITH JANEL  ·  1–5", fact_y + int(line_gap * 0.62), janel, GOLD, fact_op)
    _draw_centered(overlay, "SELENITE WAND WORKSHOP  ·  3–5", fact_y + int(line_gap * 1.24), workshop, GOLD, fact_op)
    contact_op = _appear(t, CONTACT_AT, 0.40)
    contact = _fit_line("shopsacredground.com  ·  847-749-3922", max_w, contact_size, 5, 18)
    _draw_centered(
        overlay,
        "shopsacredground.com  ·  847-749-3922",
        contact_y,
        contact,
        GOLD,
        contact_op,
    )
    canvas = Image.alpha_composite(canvas, overlay)
    if t >= 0.40:
        if profile_id == "feed":
            canvas = _paste_logo_in_box(canvas, LOGO, picture_box)
        else:
            canvas = paste_logo(canvas, LOGO)
    return canvas.convert("RGB")


def _extract_all(src: str, dest_dir: str) -> List[str]:
    os.makedirs(dest_dir, exist_ok=True)
    run_ffmpeg(
        ["-i", src, "-vf", f"fps={FPS}", "-q:v", "2", os.path.join(dest_dir, "r%04d.jpg")],
        timeout=120,
    )
    return [
        os.path.join(dest_dir, name)
        for name in sorted(os.listdir(dest_dir))
        if name.endswith(".jpg")
    ]


def _assemble(profile_id: str, raw_frames: List[str]) -> Dict[str, Any]:
    spec = profile(profile_id)
    work = os.path.join(OUT, f"frames-{profile_id}")
    if os.path.isdir(work):
        shutil.rmtree(work)
    os.makedirs(work, exist_ok=True)
    picture = [Image.open(path) for path in raw_frames]
    if not picture:
        raise RuntimeError("bird_raw_frames_missing")
    hold_src = picture[-1]
    hold_n = int(HOLD_S * FPS)
    frames: List[Image.Image] = []
    for i, im in enumerate(picture):
        frames.append(_type_frame(im, i / FPS, profile_id))
    picture_dur = len(picture) / float(FPS)
    for i in range(hold_n):
        frames.append(_type_frame(hold_src, picture_dur + i / FPS, profile_id))
    for i, im in enumerate(frames):
        im.save(os.path.join(work, f"f{i:04d}.jpg"), quality=93)
    dest = os.path.join(OUT, f"jan24-crystalline-bird-{profile_id}.mp4")
    encode_frames_to_mp4(os.path.join(work, "f%04d.jpg"), dest, fps=FPS, width=int(spec["width"]), height=int(spec["height"]))
    info = inspect_video(dest)
    return {
        "video": dest,
        "frames": len(frames),
        "inspect": {
            "width": info.get("width"),
            "height": info.get("height"),
            "duration_s": info.get("duration_s"),
            "has_audio": info.get("has_audio"),
            "instagram_feed_safe": info.get("instagram_feed_safe"),
        },
    }


def build_bird_cut() -> Dict[str, Any]:
    if not os.path.isfile(SRC):
        raise FileNotFoundError("premium_bird_source_missing")
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(SEE, exist_ok=True)
    raw_dir = os.path.join(OUT, "src-raw")
    if os.path.isdir(raw_dir):
        shutil.rmtree(raw_dir)
    raw_frames = _extract_all(SRC, raw_dir)
    vertical = _assemble("vertical", raw_frames)
    feed = _assemble("feed", raw_frames)
    thumbs = {}
    duration = float(vertical["inspect"]["duration_s"] or 8.8)
    for key, src, at in (
        ("bird-wand", vertical["video"], 0.20),
        ("bird-formed", vertical["video"], 2.20),
        ("bird-flight", vertical["video"], 4.40),
        ("bird-headline", vertical["video"], 5.80),
        ("bird-facts", vertical["video"], max(0.2, duration - 0.25)),
        ("bird-feed-flight", feed["video"], 4.40),
        ("bird-feed-facts", feed["video"], max(0.2, float(feed["inspect"]["duration_s"] or duration) - 0.25)),
    ):
        dest = os.path.join(SEE, f"jan24-crystalline-bird-{key}.jpg")
        extract_frame(src, dest, at_s=at)
        thumbs[key] = dest
    mobile = os.path.join(SEE, "jan24-crystalline-bird-facts-mobile.jpg")
    mobile_preview(Image.open(thumbs["bird-facts"]), mobile)
    report = {
        "ok": True,
        "built_at": datetime.now(CHICAGO).isoformat(),
        "label": "FOUNDER REVIEW — NOT FOR PUBLISH",
        "audio": "silent",
        "paid_generation_usd": 0.0,
        "source": SRC,
        "source_media_id": 37169,
        "headline": "NOT EVERYTHING MADE OF STONE IS MEANT TO STAND STILL.",
        "vertical": vertical,
        "feed": feed,
        "thumbs": thumbs,
        "mobile": mobile,
        "note": "Existing premium CMP-B footage. Local type and logo only. Not scheduled. Not published. Not Founder-approved.",
    }
    with open(os.path.join(OUT, "build-report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    return report


if __name__ == "__main__":
    print(json.dumps(build_bird_cut(), indent=2))
