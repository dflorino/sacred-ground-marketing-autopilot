"""January 30 winter-window looping review cut. Existing footage only. Not publishable."""

from __future__ import annotations

import json
import os
import shutil
from datetime import datetime
from typing import Any, Dict
from zoneinfo import ZoneInfo

from PIL import Image

from marketing.paths import ROOT

from .jan30_window import SRC, _type_frame
from .campaign_files import refuse_locked_rebuild
from .loop_build import assemble_loop, extract_all, frame_mae, three_cycle_joins
from .render import extract_frame
from .typography import mobile_preview

CHICAGO = ZoneInfo("America/Chicago")
OUT = os.path.join(ROOT, "assets/_look/january-2027/cinematic-jan30-window")
SEE = os.path.join(ROOT, "assets/_look/january-2027/SEE-THESE/cinematic-jan30-window")


def build_window_loop() -> Dict[str, Any]:
    refuse_locked_rebuild("2027-01-30")
    if not os.path.isfile(SRC):
        raise FileNotFoundError("premium_window_source_missing")
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(SEE, exist_ok=True)
    raw_dir = os.path.join(OUT, "src-loop")
    if os.path.isdir(raw_dir):
        shutil.rmtree(raw_dir)
    raw_frames = extract_all(SRC, raw_dir)
    picture = [Image.open(path).convert("RGB") for path in raw_frames]
    built = {}
    for profile_id in ("vertical", "feed"):
        dest = os.path.join(OUT, f"jan30-winter-window-loop-{profile_id}.mp4")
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
    return_at = picture_end + 3.6 + 1.4
    for key, src, at in (
        ("loop-open", vertical, 0.12),
        ("loop-frost", vertical, 2.10),
        ("loop-gold", vertical, 4.40),
        ("loop-type", vertical, type_at),
        ("loop-return", vertical, return_at),
        ("loop-final", vertical, max(0.2, v_dur - 0.08)),
        ("loop-feed-open", feed, 0.12),
        ("loop-feed-type", feed, type_at),
        ("loop-feed-final", feed, max(0.2, f_dur - 0.08)),
    ):
        dest = os.path.join(SEE, f"jan30-winter-window-{key}.jpg")
        extract_frame(src, dest, at_s=at)
        thumbs[key] = dest
    mobile = os.path.join(SEE, "jan30-winter-window-loop-facts-mobile.jpg")
    mobile_preview(Image.open(thumbs["loop-type"]), mobile)
    qa = {}
    for profile_id, src, dur in (("vertical", vertical, v_dur), ("feed", feed, f_dur)):
        open_path = os.path.join(SEE, f"jan30-loop-{profile_id}-open-compare.jpg")
        final_path = os.path.join(SEE, f"jan30-loop-{profile_id}-final-compare.jpg")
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
        "source_media_id": 37175,
        "preserved": {
            "vertical": os.path.join(OUT, "preserved/jan30-winter-window-preloop-vertical.mp4"),
            "feed": os.path.join(OUT, "preserved/jan30-winter-window-preloop-feed.mp4"),
        },
        "loop": {
            "opening_frame": "Ordinary frosted window and neighborhood.",
            "visual_transformation": "The miniature winter landscape comes alive.",
            "creative_payoff": "The trees illuminate.",
            "promotional_reveal": "THREE READINGS. ONE WINTER WINDOW. fades in after the illumination.",
            "typography_exit": "The type fades out completely before the landscape returns.",
            "return_mechanism": "Existing take played in reverse. The locked window crystallizes the illuminated landscape back into frost.",
            "final_frame": "Original frosted window, matching the opening.",
            "opening_final_relationship": "Same framing, lighting, window geometry, and exterior view.",
        },
        "vertical": built["vertical"],
        "feed": built["feed"],
        "thumbs": thumbs,
        "mobile": mobile,
        "qa": qa,
        "note": "Separately versioned looping cut. Earlier January 30 review files were preserved. Not scheduled. Not published. Not Founder-approved.",
    }
    with open(os.path.join(OUT, "loop-build-report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    return report


if __name__ == "__main__":
    print(json.dumps(build_window_loop(), indent=2))
