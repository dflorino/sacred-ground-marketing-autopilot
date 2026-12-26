"""Independent kinetic typography. Models do not paint business-critical type."""

from __future__ import annotations

import os
from typing import Any, Dict, List, Sequence, Tuple

from PIL import Image, ImageDraw, ImageFont

from .profiles import engine_config, profile

GOLD = (238, 191, 42, 255)
WHITE = (255, 255, 255, 255)
INK = (18, 14, 12, 255)


def _font(size: int) -> ImageFont.FreeTypeFont:
    cfg = engine_config().get("fonts") or {}
    path = cfg.get("helvetica_neue") or "/System/Library/Fonts/HelveticaNeue.ttc"
    index = int(cfg.get("helvetica_neue_bold_index") or 1)
    return ImageFont.truetype(path, size, index=index)


def fit_font(text: str, max_width: int, start: int, minimum: int = 28) -> ImageFont.FreeTypeFont:
    size = start
    while size > minimum:
        font = _font(size)
        bbox = font.getbbox(text)
        if bbox[2] - bbox[0] <= max_width:
            return font
        size -= 2
    return _font(minimum)


def _center_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    y: int,
    font: ImageFont.FreeTypeFont,
    fill: Tuple[int, int, int, int],
    canvas_w: int,
    opacity: float = 1.0,
) -> None:
    bbox = font.getbbox(text)
    w = bbox[2] - bbox[0]
    x = (canvas_w - w) // 2
    color = (fill[0], fill[1], fill[2], int(fill[3] * max(0.0, min(1.0, opacity))))
    draw.text((x, y), text, font=font, fill=color)


def title_sequence_frame(
    *,
    profile_id: str,
    t: float,
    duration: float,
    lines: Sequence[Dict[str, Any]],
    background: Tuple[int, int, int, int] = (8, 6, 10, 255),
) -> Image.Image:
    spec = profile(profile_id)
    w, h = int(spec["width"]), int(spec["height"])
    canvas = Image.new("RGBA", (w, h), background)
    draw = ImageDraw.Draw(canvas)
    progress = 0.0 if duration <= 0 else max(0.0, min(1.0, t / duration))
    max_text_w = int(w * 0.86)
    for i, line in enumerate(lines):
        appear = float(line.get("appear_at", i * 0.18))
        local = 0.0 if t < appear else min(1.0, (t - appear) / 0.35)
        if local <= 0:
            continue
        text = str(line["text"])
        font = fit_font(text, max_text_w, int(line.get("size") or 64))
        y = int(line.get("y") or (h * 0.38 + i * 90))
        fill = tuple(line.get("fill") or GOLD)
        if len(fill) == 3:
            fill = (*fill, 255)
        # Character-by-character reveal.
        visible = max(1, int(round(len(text) * local)))
        shown = text[:visible]
        _center_text(draw, shown, y, font, fill, w, opacity=local)
    # Safe-area guides are not burned into production frames.
    _ = progress
    return canvas


def mobile_preview(frame: Image.Image, dest: str, *, width: int = 390) -> str:
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    ratio = width / frame.width
    preview = frame.resize((width, int(frame.height * ratio)), Image.Resampling.LANCZOS)
    preview.convert("RGB").save(dest, quality=90)
    return dest


def readability_ok(font_size: int, profile_id: str) -> bool:
    spec = profile(profile_id)
    # Mobile preview ~390px wide. Type smaller than 4% of canvas width fails.
    return font_size >= max(28, int(spec["width"] * 0.04))
