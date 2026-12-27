"""January 24 crystalline-bird looping review cut. Existing footage only. Not publishable."""

from __future__ import annotations

import json
import os
import shutil
from datetime import datetime
from typing import Any, Dict, List
from zoneinfo import ZoneInfo

from PIL import Image

from marketing.paths import ROOT

from .jan24_bird import (
    GOLD,
    HEADLINE,
    SRC,
    _draw_centered,
    _fit_feed,
    _fit_line,
    _fit_vertical,
    _paste_logo_in_box,
)
from .compose import paste_logo
from .jan6_v2 import LOGO
from .campaign_files import refuse_locked_rebuild
from .loop_build import assemble_loop, extract_all, frame_mae, three_cycle_joins
from .profiles import profile
from .render import extract_frame
from .typography import mobile_preview

CHICAGO = ZoneInfo("America/Chicago")
OUT = os.path.join(ROOT, "assets/_look/january-2027/cinematic-jan24-bird")
SEE = os.path.join(ROOT, "assets/_look/january-2027/SEE-THESE/cinematic-jan24-bird")
FACTS = (
    "TODAY  ·  SUNDAY, JANUARY 24",
    "DIVINE INSIGHT WITH JANEL  ·  1–5",
    "SELENITE WAND WORKSHOP  ·  3–5",
)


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
        headline_size, fact_size, contact_size = 52, 30, 24
        headline_y, fact_y, contact_y = int(h * 0.56), int(h * 0.78), int(h * 0.92)
        line_gap, fact_gap = 58, 40
    else:
        headline_size, fact_size, contact_size = 32, 20, 18
        headline_y = pic_y + int(pic_h * 0.56)
        fact_y = pic_y + int(pic_h * 0.78)
        contact_y = pic_y + int(pic_h * 0.92)
        line_gap, fact_gap = 36, 28
    for i, line in enumerate(HEADLINE):
        font = _fit_line(line, max_w, headline_size, 8, 28)
        _draw_centered(overlay, line, headline_y + i * line_gap, font, GOLD, card_op)
    for i, line in enumerate(FACTS):
        font = _fit_line(line, max_w, fact_size if i else fact_size - 2, 0, 18)
        _draw_centered(overlay, line, fact_y + i * fact_gap, font, GOLD, card_op)
    contact = _fit_line("shopsacredground.com  ·  847-749-3922", max_w, contact_size, 5, 16)
    _draw_centered(
        overlay,
        "shopsacredground.com  ·  847-749-3922",
        contact_y,
        contact,
        GOLD,
        card_op,
    )
    canvas = Image.alpha_composite(canvas, overlay)
    if profile_id == "feed":
        canvas = _paste_logo_in_box(canvas, LOGO, picture_box)
    else:
        canvas = paste_logo(canvas, LOGO)
    return canvas.convert("RGB")


def build_bird_loop() -> Dict[str, Any]:
    refuse_locked_rebuild("2027-01-24")
    if not os.path.isfile(SRC):
        raise FileNotFoundError("premium_bird_source_missing")
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(SEE, exist_ok=True)
    raw_dir = os.path.join(OUT, "src-loop")
    if os.path.isdir(raw_dir):
        shutil.rmtree(raw_dir)
    raw_frames = extract_all(SRC, raw_dir)
    picture = [Image.open(path).convert("RGB") for path in raw_frames]
    built = {}
    for profile_id in ("vertical", "feed"):
        dest = os.path.join(OUT, f"jan24-crystalline-bird-loop-{profile_id}.mp4")
        built[profile_id] = assemble_loop(
            profile_id=profile_id,
            picture=picture,
            type_frame=_type_frame,
            dest=dest,
            work=os.path.join(OUT, f"frames-loop-{profile_id}"),
            bloom_return=True,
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
        ("loop-formed", vertical, 2.20),
        ("loop-flight", vertical, 4.60),
        ("loop-type", vertical, type_at),
        ("loop-return", vertical, return_at),
        ("loop-final", vertical, max(0.2, v_dur - 0.08)),
        ("loop-feed-open", feed, 0.12),
        ("loop-feed-type", feed, type_at),
        ("loop-feed-final", feed, max(0.2, f_dur - 0.08)),
    ):
        dest = os.path.join(SEE, f"jan24-crystalline-bird-{key}.jpg")
        extract_frame(src, dest, at_s=at)
        thumbs[key] = dest
    mobile = os.path.join(SEE, "jan24-crystalline-bird-loop-facts-mobile.jpg")
    mobile_preview(Image.open(thumbs["loop-type"]), mobile)
    qa = {}
    for profile_id, src, dur in (("vertical", vertical, v_dur), ("feed", feed, f_dur)):
        open_path = os.path.join(SEE, f"jan24-loop-{profile_id}-open-compare.jpg")
        final_path = os.path.join(SEE, f"jan24-loop-{profile_id}-final-compare.jpg")
        extract_frame(src, open_path, at_s=0.04)
        extract_frame(src, final_path, at_s=max(0.08, dur - 0.04))
        qa[profile_id] = {
            "open_final_mae": frame_mae(open_path, final_path),
            "three_cycle": three_cycle_joins(
                src,
                os.path.join(OUT, f"qa-loop-{profile_id}"),
                dur,
            ),
        }
    report = {
        "ok": True,
        "built_at": datetime.now(CHICAGO).isoformat(),
        "label": "FOUNDER REVIEW — LOOP CUT — NOT FOR PUBLISH",
        "audio": "silent",
        "paid_generation_usd": 0.0,
        "source": SRC,
        "source_media_id": 37169,
        "preserved": {
            "vertical": os.path.join(OUT, "preserved/jan24-crystalline-bird-v2-vertical.mp4"),
            "feed": os.path.join(OUT, "preserved/jan24-crystalline-bird-v2-feed.mp4"),
        },
        "loop": {
            "opening_frame": "Original selenite wand on walnut.",
            "visual_transformation": "The wand opens and becomes a crystalline bird.",
            "creative_payoff": "The bird takes flight.",
            "promotional_reveal": "Headline and January 24 facts fade in after the flight.",
            "typography_exit": "The gold type fades out completely before the return.",
            "return_mechanism": "Existing flight played in reverse. The bird faces the camera throughout, so the reverse reads as a return to the walnut, wings folding, wand reforming. A brief crystal bloom covers the first beat of the return.",
            "final_frame": "Original selenite wand, matching the opening.",
            "opening_final_relationship": "Same subject, framing, lighting, and scale.",
        },
        "vertical": built["vertical"],
        "feed": built["feed"],
        "thumbs": thumbs,
        "mobile": mobile,
        "qa": qa,
        "note": "Separately versioned looping cut. Kept January 24 v2 files were preserved. Not scheduled. Not published. Not Founder-approved.",
    }
    with open(os.path.join(OUT, "loop-build-report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    return report


if __name__ == "__main__":
    print(json.dumps(build_bird_loop(), indent=2))
