"""January 4 Reiki looping review cut. Paid source already generated. Not publishable."""

from __future__ import annotations

import json
import os
import shutil
from datetime import datetime
from typing import Any, Dict
from zoneinfo import ZoneInfo

from PIL import Image, ImageDraw, ImageFont

from marketing.paths import ROOT

from .compose import paste_logo
from .jan6_v2 import LOGO
from .loop_build import assemble_loop, extract_all, frame_mae, three_cycle_joins
from .profiles import profile
from .render import extract_frame
from .typography import mobile_preview

CHICAGO = ZoneInfo("America/Chicago")
SRC = os.path.join(ROOT, "assets/_look/january-2027/cinematic-jan4-reiki/jan4-room-source.mp4")
OUT = os.path.join(ROOT, "assets/_look/january-2027/cinematic-jan4-reiki")
SEE = os.path.join(ROOT, "assets/_look/january-2027/SEE-THESE/cinematic-jan4-reiki")
AVENIR = "/System/Library/Fonts/Avenir Next.ttc"
GOLD = (238, 191, 42, 255)
FEED_TOP = 540
HEADLINE = (
    "THE ROOM HOLDS",
    "ITS BREATH.",
)
FACTS = (
    "TODAY  ·  MONDAY, JANUARY 4",
    "LITA  ·  REIKI  ·  1–4",
    "ARLINGTON HEIGHTS",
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


def _draw_centered(overlay, text, y, font, fill, opacity) -> None:
    if opacity <= 0:
        return
    layer = Image.new("RGBA", overlay.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    tw = _text_width(font, text)
    x = (overlay.size[0] - tw) // 2
    rgba = (fill[0], fill[1], fill[2], int(255 * max(0.0, min(1.0, opacity))))
    draw.text((x, y), text, font=font, fill=rgba)
    overlay.alpha_composite(layer)


def _fit_vertical(im: Image.Image, w: int, h: int) -> Image.Image:
    im = im.convert("RGB")
    scale = h / im.height
    nw, nh = int(im.width * scale + 0.5), h
    fitted = im.resize((nw, nh), Image.Resampling.LANCZOS)
    if nw == w:
        return fitted
    if nw > w:
        left = (nw - w) // 2
        return fitted.crop((left, 0, left + w, h))
    canvas = Image.new("RGB", (w, h), fitted.getpixel((0, 0)))
    canvas.paste(fitted, ((w - nw) // 2, 0))
    return canvas


def _fit_feed(im: Image.Image, w: int, h: int) -> Image.Image:
    """Fill 4:5. Keep the window, the current, the table, and the dark floor."""
    im = im.convert("RGB")
    src_w, src_h = im.size
    crop_h = int(src_w / (w / float(h)) + 0.5)
    top = min(FEED_TOP, max(0, src_h - crop_h))
    cropped = im.crop((0, top, src_w, top + crop_h))
    return cropped.resize((w, h), Image.Resampling.LANCZOS)


def _type_frame(base: Image.Image, profile_id: str, card_op: float) -> Image.Image:
    spec = profile(profile_id)
    w, h = int(spec["width"]), int(spec["height"])
    if profile_id == "feed":
        canvas = _fit_feed(base, w, h).convert("RGBA")
        headline_size, fact_size, contact_size = 36, 20, 17
        headline_y, fact_y, contact_y = 1048, 1136, 1248
        line_gap, fact_gap = 38, 26
    else:
        canvas = _fit_vertical(base, w, h).convert("RGBA")
        headline_size, fact_size, contact_size = 52, 28, 24
        headline_y, fact_y, contact_y = 1488, 1624, 1796
        line_gap, fact_gap = 58, 38
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    max_w = int(w * 0.86)
    fill = GOLD
    for i, line in enumerate(HEADLINE):
        font = _fit_line(line, max_w, headline_size, 8, 26)
        _draw_centered(overlay, line, headline_y + i * line_gap, font, fill, card_op)
    for i, line in enumerate(FACTS):
        font = _fit_line(line, max_w, fact_size if i else fact_size - 2, 0, 16)
        _draw_centered(overlay, line, fact_y + i * fact_gap, font, fill, card_op)
    contact = _fit_line("shopsacredground.com  ·  847-749-3922", max_w, contact_size, 5, 15)
    _draw_centered(overlay, "shopsacredground.com  ·  847-749-3922", contact_y, contact, fill, card_op)
    canvas = Image.alpha_composite(canvas, overlay)
    canvas = paste_logo(canvas, LOGO)
    return canvas.convert("RGB")


def build_reiki_loop() -> Dict[str, Any]:
    if not os.path.isfile(SRC):
        raise FileNotFoundError("jan4_source_missing")
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(SEE, exist_ok=True)
    raw_dir = os.path.join(OUT, "src-loop")
    if os.path.isdir(raw_dir):
        shutil.rmtree(raw_dir)
    raw_frames = extract_all(SRC, raw_dir)
    picture = [Image.open(path).convert("RGB") for path in raw_frames]
    built = {}
    for profile_id in ("vertical", "feed"):
        dest = os.path.join(OUT, f"jan4-room-holds-breath-loop-{profile_id}.mp4")
        built[profile_id] = assemble_loop(
            profile_id=profile_id,
            picture=picture,
            type_frame=_type_frame,
            dest=dest,
            work=os.path.join(OUT, f"frames-loop-{profile_id}"),
            bloom_return=False,
        )
    thumbs = {}
    vertical = built["vertical"]["video"]
    feed = built["feed"]["video"]
    v_dur = float(built["vertical"]["inspect"]["duration_s"] or 15.0)
    f_dur = float(built["feed"]["inspect"]["duration_s"] or v_dur)
    picture_end = len(picture) / 30.0
    type_at = picture_end + 1.6
    return_at = picture_end + 3.6 + 1.2
    for key, src, at in (
        ("loop-open", vertical, 0.12),
        ("loop-still", vertical, 1.60),
        ("loop-current", vertical, 3.20),
        ("loop-type", vertical, type_at),
        ("loop-return", vertical, return_at),
        ("loop-final", vertical, max(0.2, v_dur - 0.08)),
        ("loop-feed-open", feed, 0.12),
        ("loop-feed-current", feed, 3.20),
        ("loop-feed-type", feed, type_at),
        ("loop-feed-final", feed, max(0.2, f_dur - 0.08)),
    ):
        dest = os.path.join(SEE, f"jan4-reiki-{key}.jpg")
        extract_frame(src, dest, at_s=at)
        thumbs[key] = dest
    mobile = os.path.join(SEE, "jan4-reiki-loop-facts-mobile.jpg")
    mobile_preview(Image.open(thumbs["loop-type"]), mobile)
    qa = {}
    for profile_id, src, dur in (("vertical", vertical, v_dur), ("feed", feed, f_dur)):
        open_path = os.path.join(SEE, f"jan4-loop-{profile_id}-open-compare.jpg")
        final_path = os.path.join(SEE, f"jan4-loop-{profile_id}-final-compare.jpg")
        extract_frame(src, open_path, at_s=0.04)
        extract_frame(src, final_path, at_s=max(0.08, dur - 0.04))
        qa[profile_id] = {
            "open_final_mae": frame_mae(open_path, final_path),
            "three_cycle": three_cycle_joins(src, os.path.join(OUT, f"qa-loop-{profile_id}"), dur),
        }
    report = {
        "ok": True,
        "built_at": datetime.now(CHICAGO).isoformat(),
        "label": "FOUNDER REVIEW — LOOP CUT — NOT FOR PUBLISH",
        "audio": "silent",
        "paid_generation_usd": 1.59,
        "source": SRC,
        "headline": "THE ROOM HOLDS ITS BREATH.",
        "loop": {
            "opening_frame": "Quiet Reiki room. Empty table. Dust in the window light.",
            "visual_transformation": "The dust stops. The room holds its breath.",
            "creative_payoff": "One warm current crosses the empty table.",
            "promotional_reveal": "THE ROOM HOLDS ITS BREATH. Lita, Reiki, 1–4.",
            "typography_exit": "Type fades out before the return.",
            "return_mechanism": "The take plays in reverse. The current withdraws and the opening room returns.",
            "final_frame": "The opening table, light, and framing.",
            "opening_final_relationship": "Same room, table, camera, and winter light.",
        },
        "vertical": built["vertical"],
        "feed": built["feed"],
        "thumbs": thumbs,
        "mobile": mobile,
        "qa": qa,
        "note": "Review cut. Not scheduled. Not published. Not Founder-approved.",
    }
    with open(os.path.join(OUT, "loop-build-report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    return report


if __name__ == "__main__":
    print(json.dumps(build_reiki_loop(), indent=2))
