"""January 25 visit-day local loop. Locked storefront 21718 only. Not publishable."""

from __future__ import annotations

import json
import math
import os
import shutil
from datetime import datetime
from typing import Any, Dict, List, Tuple
from zoneinfo import ZoneInfo

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from marketing.paths import ROOT

from .compose import paste_logo
from .jan6_v2 import FPS, LOGO
from .loop_build import frame_mae, three_cycle_joins
from .profiles import profile
from .render import encode_frames_to_mp4, extract_frame
from .typography import mobile_preview
from .validate import inspect_video

CHICAGO = ZoneInfo("America/Chicago")
SRC = os.path.join(ROOT, "assets/refs/sacred-ground-storefront-lock.png")
OUT = os.path.join(ROOT, "assets/_look/january-2027/cinematic-jan25-storefront")
SEE = os.path.join(ROOT, "assets/_look/january-2027/SEE-THESE/cinematic-jan25-storefront")
AVENIR = "/System/Library/Fonts/Avenir Next.ttc"
GOLD = (238, 191, 42, 255)
INK = (18, 14, 12, 255)
DURATION_S = 12.0
HEADLINE = "COME IN ANYWAY."
FACTS = (
    "TODAY  ·  MONDAY, JANUARY 25",
    "ARLINGTON HEIGHTS",
    "VOTED #1 IN CHICAGOLAND",
)


def _font(size: int, index: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(AVENIR, size, index=index)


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


def _draw_centered(overlay: Image.Image, text: str, y: int, font: ImageFont.FreeTypeFont, fill, opacity: float) -> None:
    if opacity <= 0:
        return
    layer = Image.new("RGBA", overlay.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    tw = _text_width(font, text)
    x = (overlay.size[0] - tw) // 2
    rgba = (fill[0], fill[1], fill[2], int(255 * max(0.0, min(1.0, opacity))))
    draw.text((x, y), text, font=font, fill=rgba)
    overlay.alpha_composite(layer)


def _envelope(t: float) -> float:
    """Winter arrives, holds through the type, then leaves so the loop can close."""
    if t < 1.6:
        return 0.0
    if t < 4.4:
        return (t - 1.6) / 2.8
    if t < 8.6:
        return 1.0
    if t < 11.5:
        return 1.0 - ((t - 8.6) / 2.9)
    return 0.0


def _type_opacity(t: float) -> float:
    if t < 5.15:
        return 0.0
    if t < 5.55:
        return (t - 5.15) / 0.40
    if t < 8.15:
        return 1.0
    if t < 8.55:
        return 1.0 - ((t - 8.15) / 0.40)
    return 0.0


def _place_store(profile_id: str) -> Tuple[Image.Image, Tuple[int, int, int, int]]:
    """Keep the whole locked facade. Extend sky and brick. Never stretch a thin strip."""
    spec = profile(profile_id)
    w, h = int(spec["width"]), int(spec["height"])
    src = Image.open(SRC).convert("RGB")
    if profile_id == "feed":
        scale = max(w / src.width, h / src.height)
        nw, nh = int(src.width * scale + 0.5), int(src.height * scale + 0.5)
        fitted = src.resize((nw, nh), Image.Resampling.LANCZOS)
        left = max(0, (nw - w) // 2)
        top = max(0, (nh - h) // 2)
        canvas = fitted.crop((left, top, left + w, top + h))
        return canvas, (0, 0, w, h)
    scale = w / src.width
    nw, nh = w, int(src.height * scale + 0.5)
    fitted = src.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (w, h))
    y = 150
    canvas.paste(fitted, (0, y))
    sky = fitted.crop((0, 0, nw, 28)).resize((w, y), Image.Resampling.BICUBIC)
    canvas.paste(sky, (0, 0))
    bottom = y + nh
    # Continue the sidewalk from brick only. Do not repeat the garden bed.
    brick = fitted.crop((int(nw * 0.28), nh - 150, int(nw * 0.78), nh - 36))
    brick = brick.resize((w, 160), Image.Resampling.BICUBIC)
    cursor = bottom
    flip = False
    while cursor < h:
        tile = brick.transpose(Image.Transpose.FLIP_TOP_BOTTOM) if flip else brick
        canvas.paste(tile, (0, cursor))
        cursor += tile.height - 18
        flip = not flip
    return canvas.crop((0, 0, w, h)), (0, y, nw, nh)


def _winter(base: Image.Image, amount: float, t: float, flakes: List[Tuple[float, float, float, float]]) -> Image.Image:
    if amount <= 0:
        return base
    arr = np.asarray(base).astype(np.float32)
    cool = arr.copy()
    cool[..., 0] *= 1.0 - 0.16 * amount
    cool[..., 1] *= 1.0 - 0.08 * amount
    cool[..., 2] = np.clip(cool[..., 2] * (1.0 + 0.12 * amount) + 14.0 * amount, 0, 255)
    # Warm the window band without inventing a new building.
    h, w = cool.shape[:2]
    yy = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    window = np.clip(1.0 - np.abs(yy - 0.46) / 0.16, 0, 1)
    cool[..., 0] = np.clip(cool[..., 0] + 18.0 * amount * window, 0, 255)
    cool[..., 1] = np.clip(cool[..., 1] + 10.0 * amount * window, 0, 255)
    out = Image.fromarray(cool.astype(np.uint8), "RGB").convert("RGBA")
    snow = Image.new("RGBA", out.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(snow)
    for x0, y0, speed, size in flakes:
        x = (x0 + 18.0 * math.sin(t * 1.7 + y0)) % w
        y = (y0 + speed * t * 70.0) % h
        alpha = int(210 * amount)
        draw.ellipse((x, y, x + size, y + size * 1.4), fill=(248, 250, 255, alpha))
    out.alpha_composite(snow)
    # Light snow on the sidewalk and cart edge, same building.
    drift = Image.new("RGBA", out.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(drift)
    d.rectangle((0, int(h * 0.74), w, h), fill=(236, 242, 250, int(36 * amount)))
    out.alpha_composite(drift)
    return out.convert("RGB")


def _compose(base: Image.Image, profile_id: str, picture_box: Tuple[int, int, int, int], t: float, flakes) -> Image.Image:
    amount = _envelope(t)
    frame = _winter(base, amount, t, flakes).convert("RGBA")
    card = _type_opacity(t)
    if card > 0:
        overlay = Image.new("RGBA", frame.size, (0, 0, 0, 0))
        w, h = frame.size
        max_w = int(w * 0.86)
        if profile_id == "vertical":
            headline_y, fact_y, contact_y = 1468, 1560, 1748
            headline_size, fact_size, contact_size = 64, 30, 26
            gap = 40
        else:
            pic_y = picture_box[1]
            headline_y = int(h * 0.70)
            fact_y = headline_y + 72
            contact_y = fact_y + 124
            headline_size, fact_size, contact_size = 42, 22, 20
            gap = 30
        fill = GOLD if amount > 0.45 else INK
        head = _fit_line(HEADLINE, max_w, headline_size, 8, 32)
        _draw_centered(overlay, HEADLINE, headline_y, head, fill, card)
        for i, line in enumerate(FACTS):
            font = _fit_line(line, max_w, fact_size, 0, 18)
            _draw_centered(overlay, line, fact_y + i * gap, font, fill, card)
        contact = _fit_line("shopsacredground.com  ·  847-749-3922", max_w, contact_size, 5, 16)
        _draw_centered(overlay, "shopsacredground.com  ·  847-749-3922", contact_y, contact, fill, card)
        frame = Image.alpha_composite(frame, overlay)
    frame = paste_logo(frame, LOGO)
    return frame.convert("RGB")


def _flakes(w: int, h: int) -> List[Tuple[float, float, float, float]]:
    rng = np.random.default_rng(25)
    flakes = []
    for _ in range(220):
        flakes.append((
            float(rng.uniform(0, w)),
            float(rng.uniform(0, h)),
            float(rng.uniform(0.55, 1.35)),
            float(rng.uniform(2.0, 5.0)),
        ))
    return flakes


def _build_profile(profile_id: str) -> Dict[str, Any]:
    spec = profile(profile_id)
    w, h = int(spec["width"]), int(spec["height"])
    base, box = _place_store(profile_id)
    flakes = _flakes(w, h)
    work = os.path.join(OUT, f"frames-{profile_id}")
    if os.path.isdir(work):
        shutil.rmtree(work)
    os.makedirs(work, exist_ok=True)
    n = int(DURATION_S * FPS)
    frames = []
    for i in range(n):
        t = i / float(FPS)
        im = _compose(base, profile_id, box, t, flakes)
        frames.append(im)
        im.save(os.path.join(work, f"f{i:04d}.jpg"), quality=93)
    dest = os.path.join(OUT, f"jan25-come-in-anyway-loop-{profile_id}.mp4")
    encode_frames_to_mp4(os.path.join(work, "f%04d.jpg"), dest, fps=FPS, width=w, height=h)
    info = inspect_video(dest)
    first = np.asarray(frames[0], dtype=np.float32)
    last = np.asarray(frames[-1], dtype=np.float32)
    return {
        "video": dest,
        "frames": n,
        "raw_first_last_mae": round(float(np.mean(np.abs(first - last))), 4),
        "inspect": {
            "width": info.get("width"),
            "height": info.get("height"),
            "duration_s": info.get("duration_s"),
            "has_audio": info.get("has_audio"),
            "instagram_feed_safe": info.get("instagram_feed_safe"),
        },
    }


def build_storefront_loop() -> Dict[str, Any]:
    if not os.path.isfile(SRC):
        raise FileNotFoundError("storefront_lock_missing")
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(SEE, exist_ok=True)
    vertical = _build_profile("vertical")
    feed = _build_profile("feed")
    thumbs = {}
    for key, src, at in (
        ("open", vertical["video"], 0.20),
        ("winter", vertical["video"], 4.80),
        ("type", vertical["video"], 6.80),
        ("type-gone", vertical["video"], 8.70),
        ("return", vertical["video"], 10.40),
        ("final", vertical["video"], 11.85),
        ("feed-open", feed["video"], 0.20),
        ("feed-type", feed["video"], 6.80),
        ("feed-final", feed["video"], 11.85),
    ):
        dest = os.path.join(SEE, f"jan25-come-in-anyway-{key}.jpg")
        extract_frame(src, dest, at_s=at)
        thumbs[key] = dest
    mobile = os.path.join(SEE, "jan25-come-in-anyway-facts-mobile.jpg")
    mobile_preview(Image.open(thumbs["type"]), mobile)
    qa = {}
    for profile_id, built in (("vertical", vertical), ("feed", feed)):
        dur = float(built["inspect"]["duration_s"] or DURATION_S)
        open_path = os.path.join(SEE, f"jan25-loop-{profile_id}-open-compare.jpg")
        final_path = os.path.join(SEE, f"jan25-loop-{profile_id}-final-compare.jpg")
        extract_frame(built["video"], open_path, at_s=0.04)
        extract_frame(built["video"], final_path, at_s=max(0.08, dur - 0.04))
        qa[profile_id] = {
            "open_final_mae": frame_mae(open_path, final_path),
            "three_cycle": three_cycle_joins(built["video"], os.path.join(OUT, f"qa-loop-{profile_id}"), dur),
        }
    report = {
        "ok": True,
        "built_at": datetime.now(CHICAGO).isoformat(),
        "label": "FOUNDER REVIEW — NOT FOR PUBLISH",
        "audio": "silent",
        "paid_generation_usd": 0.0,
        "source": SRC,
        "source_media_id": 21718,
        "headline": HEADLINE,
        "loop": {
            "opening_frame": "Locked Sacred Ground storefront, door 160.",
            "visual_transformation": "Winter light and snow arrive on the same building.",
            "creative_payoff": "The windows warm. The door is the invitation.",
            "promotional_reveal": "COME IN ANYWAY.",
            "typography_exit": "Type fades out before the winter leaves.",
            "return_mechanism": "Snow and winter light withdraw until the opening storefront returns.",
            "final_frame": "The same locked storefront as the opening.",
            "opening_final_relationship": "Same building, framing, door 160, and awning.",
        },
        "vertical": vertical,
        "feed": feed,
        "thumbs": thumbs,
        "mobile": mobile,
        "qa": qa,
        "note": "Local loop from media 21718. No paid generation. Not scheduled. Not published. Not Founder-approved.",
    }
    with open(os.path.join(OUT, "build-report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    return report


if __name__ == "__main__":
    print(json.dumps(build_storefront_loop(), indent=2))
