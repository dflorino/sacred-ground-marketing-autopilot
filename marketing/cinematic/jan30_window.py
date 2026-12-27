"""January 30 winter-window review cut. Existing premium footage only. Not publishable until Founder keep."""

from __future__ import annotations

import json
import os
import shutil
from datetime import datetime
from typing import Any, Dict, List, Tuple
from zoneinfo import ZoneInfo

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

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
    "assets/_look/december-2026/model-comparison/videos/cmp-c-x-ai-grok-imagine-video-1.5.mp4",
)
OUT = os.path.join(ROOT, "assets/_look/january-2027/cinematic-jan30-window")
SEE = os.path.join(ROOT, "assets/_look/january-2027/SEE-THESE/cinematic-jan30-window")
END_CARD_S = 3.0
CARD_FADE_S = 0.36
AVENIR = "/System/Library/Fonts/Avenir Next.ttc"
GOLD = (238, 191, 42, 255)
INK = (18, 14, 12, 255)
HEADLINE = (
    "THREE READINGS.",
    "ONE WINTER WINDOW.",
)
FACTS = (
    "TODAY  ·  SATURDAY, JANUARY 30",
    "TAROT WITH ADIE  ·  11–3",
    "REIKI WITH ROSE  ·  11–3",
    "CARDS WITH ROBERT  ·  3–7:30",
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
    y = pic_y + pic_h - logo.height - int(pic_h * 0.03)
    out.alpha_composite(logo, (x, y))
    return out


def _fit_vertical(im: Image.Image, w: int, h: int) -> Image.Image:
    """Keep the full original height. Never crop the window frost or the trees."""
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
    """Fit the entire 9:16 take inside 4:5. The whole window stays in frame."""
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


def _cream_wash(
    overlay: Image.Image,
    box: Tuple[int, int, int, int],
    opacity: float,
) -> None:
    if opacity <= 0:
        return
    x0, y0, x1, y1 = box
    layer = Image.new("RGBA", overlay.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    draw.ellipse(
        (x0, y0, x1, y1),
        fill=(245, 236, 214, int(168 * max(0.0, min(1.0, opacity)))),
    )
    overlay.alpha_composite(layer.filter(ImageFilter.GaussianBlur(10)))


def _type_frame(base: Image.Image, profile_id: str, card_op: float) -> Image.Image:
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
        headline_size, pride_size, fact_size, contact_size = 52, 22, 30, 24
        headline_y, pride_y = 668, 788
        fact_y, contact_y = 968, 1144
        line_gap, headline_gap = 42, 58
        wash_pad = 22
    else:
        headline_size, pride_size, fact_size, contact_size = 34, 16, 20, 18
        headline_y = pic_y + int(pic_h * 0.348)
        pride_y = pic_y + int(pic_h * 0.410)
        fact_y = pic_y + int(pic_h * 0.500)
        contact_y = pic_y + int(pic_h * 0.592)
        line_gap, headline_gap = 30, 40
        wash_pad = 16
    head_op = card_op
    fact_op = card_op
    contact_op = card_op
    wash_x0 = pic_x + int(pic_w * 0.07)
    wash_x1 = pic_x + pic_w - int(pic_w * 0.07)
    _cream_wash(
        overlay,
        (wash_x0, headline_y - wash_pad, wash_x1, pride_y + pride_size + wash_pad),
        head_op,
    )
    facts_bottom = fact_y + 3 * line_gap + fact_size
    wash_bottom = max(facts_bottom, contact_y + contact_size) + wash_pad
    _cream_wash(
        overlay,
        (wash_x0, fact_y - wash_pad, wash_x1, wash_bottom),
        max(fact_op, contact_op),
    )
    for i, line in enumerate(HEADLINE):
        font = _fit_line(line, max_w, headline_size, 8, 28)
        _draw_centered(overlay, line, headline_y + i * headline_gap, font, INK, head_op)
    pride = _fit_line("VOTED #1 IN CHICAGOLAND", max_w, pride_size, 0, 14)
    _draw_centered(overlay, "VOTED #1 IN CHICAGOLAND", pride_y, pride, INK, head_op)
    for i, line in enumerate(FACTS):
        start = fact_size - 2 if i == 0 else fact_size
        font = _fit_line(line, max_w, start, 0, 18)
        _draw_centered(overlay, line, fact_y + i * line_gap, font, INK, fact_op)
    contact = _fit_line("shopsacredground.com  ·  847-749-3922", max_w, contact_size, 0, 16)
    _draw_centered(
        overlay,
        "shopsacredground.com  ·  847-749-3922",
        contact_y,
        contact,
        INK,
        contact_op,
    )
    canvas = Image.alpha_composite(canvas, overlay)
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
        raise RuntimeError("window_raw_frames_missing")
    hold_src = picture[-1]
    hold_n = int(END_CARD_S * FPS)
    fade_n = max(1, int(CARD_FADE_S * FPS))
    frames: List[Image.Image] = []
    for im in picture:
        frames.append(_type_frame(im, profile_id, 0.0))
    for i in range(hold_n):
        frames.append(_type_frame(hold_src, profile_id, min(1.0, (i + 1) / float(fade_n))))
    for i, im in enumerate(frames):
        im.save(os.path.join(work, f"f{i:04d}.jpg"), quality=93)
    dest = os.path.join(OUT, f"jan30-winter-window-{profile_id}.mp4")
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


def build_window_cut() -> Dict[str, Any]:
    if not os.path.isfile(SRC):
        raise FileNotFoundError("premium_window_source_missing")
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(SEE, exist_ok=True)
    raw_dir = os.path.join(OUT, "src-raw")
    if os.path.isdir(raw_dir):
        shutil.rmtree(raw_dir)
    raw_frames = _extract_all(SRC, raw_dir)
    vertical = _assemble("vertical", raw_frames)
    feed = _assemble("feed", raw_frames)
    thumbs = {}
    duration = float(vertical["inspect"]["duration_s"] or 9.4)
    for key, src, at in (
        ("window-open", vertical["video"], 0.20),
        ("window-frost", vertical["video"], 2.10),
        ("window-gold", vertical["video"], 4.40),
        ("window-headline", vertical["video"], 7.40),
        ("window-facts", vertical["video"], 8.40),
        ("window-feed-gold", feed["video"], 4.40),
        ("window-feed-facts", feed["video"], 8.40),
    ):
        dest = os.path.join(SEE, f"jan30-winter-window-{key}.jpg")
        extract_frame(src, dest, at_s=at)
        thumbs[key] = dest
    mobile = os.path.join(SEE, "jan30-winter-window-facts-mobile.jpg")
    mobile_preview(Image.open(thumbs["window-facts"]), mobile)
    report = {
        "ok": True,
        "built_at": datetime.now(CHICAGO).isoformat(),
        "label": "FOUNDER REVIEW — NOT FOR PUBLISH",
        "audio": "silent",
        "paid_generation_usd": 0.0,
        "source": SRC,
        "source_media_id": 37175,
        "headline": "THREE READINGS. ONE WINTER WINDOW.",
        "vertical": vertical,
        "feed": feed,
        "thumbs": thumbs,
        "mobile": mobile,
        "note": "Existing premium CMP-C footage. Clean picture, then the end card in the last three seconds. This pre-loop review cut is preserved. The looping cut is built separately. Not scheduled. Not published. Not Founder-approved.",
    }
    with open(os.path.join(OUT, "build-report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    return report


if __name__ == "__main__":
    print(json.dumps(build_window_cut(), indent=2))
