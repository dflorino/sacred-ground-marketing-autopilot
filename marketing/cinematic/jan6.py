"""January 6 experimental animatic. Not a finished commercial. Not publishable."""

from __future__ import annotations

import json
import os
from datetime import datetime
from typing import Any, Dict, List
from zoneinfo import ZoneInfo

from PIL import Image, ImageDraw, ImageFont

from marketing.paths import ROOT

from .compose import paste_logo, pulse_inner_glow
from .manifest import empty_manifest, save_manifest
from .profiles import engine_config, profile
from .render import encode_frames_to_mp4, extract_frame
from .shots import empty_shot
from .typography import GOLD, mobile_preview, title_sequence_frame
from .validate import classify_resolution, inspect_image

CHICAGO = ZoneInfo("America/Chicago")
SOURCE = os.path.join(
    ROOT, "assets/_look/january-2027/mornings/proof/jan06-future-blinked-first-frame-916.jpg"
)
OUT_DIR = os.path.join(ROOT, "assets/_look/january-2027/cinematic-jan6")
LOGO = os.path.join(ROOT, "config/brand/sacred-ground-logo-circle-transparent.png")

SHOTS_SPEC = [
    {
        "shot_id": "A",
        "name": "THE AWAKENING",
        "duration_s": 2.5,
        "requires_paid_ai": True,
        "local_completion_possible": False,
        "class": "B",
    },
    {
        "shot_id": "B",
        "name": "THE UNIVERSE WITHIN",
        "duration_s": 2.5,
        "requires_paid_ai": True,
        "local_completion_possible": False,
        "class": "B",
    },
    {
        "shot_id": "C",
        "name": "THE TAROT REVEAL",
        "duration_s": 2.5,
        "requires_paid_ai": True,
        "local_completion_possible": False,
        "class": "C",
    },
    {
        "shot_id": "D",
        "name": "THE ENERGY TRANSITION",
        "duration_s": 1.5,
        "requires_paid_ai": False,
        "local_completion_possible": True,
        "class": "A",
    },
    {
        "shot_id": "E",
        "name": "KINETIC TYPOGRAPHY AND PRACTITIONER REVEAL",
        "duration_s": 3.5,
        "requires_paid_ai": False,
        "local_completion_possible": True,
        "class": "A",
    },
]


def inspect_source() -> Dict[str, Any]:
    info = inspect_image(SOURCE)
    resolution = classify_resolution(
        (int(info.get("width") or 0), int(info.get("height") or 0)),
        (1080, 1920),
    )
    deficiencies = [
        "Native size is not 1080x1920.",
        "Runes read as gold marks sitting on the skin rather than light under a translucent surface.",
        "Opening frame is a still. Runes do not yet move toward the eyelid.",
        "Upscaling this still would not make it native 1080p source.",
    ]
    suitable = False
    return {
        "source": SOURCE,
        "inspection": info,
        "resolution": resolution,
        "suitable_for_final_opening_shot": suitable,
        "usable_for_experimental_animatic": bool(info.get("ok")),
        "deficiencies": deficiencies,
        "flag_for_replacement": True,
    }


def storyboard() -> List[Dict[str, Any]]:
    return [
        {
            "shot": "A",
            "open": "Closed eye already extraordinary, gold runes visible.",
            "action": "Runes drift toward the eyelid under the skin.",
        },
        {
            "shot": "B",
            "open": "Eye opens.",
            "action": "Iris is a rotating universe with a rune ring. Camera approaches the pupil.",
        },
        {
            "shot": "C",
            "open": "Camera enters the pupil.",
            "action": "Three cards emerge. One turns. The figure inside begins to move.",
        },
        {
            "shot": "D",
            "open": "Figure raises a hand.",
            "action": "Radiant energy fills the frame and becomes the title transition.",
        },
        {
            "shot": "E",
            "open": "Light field.",
            "action": "Independent type: YOUR FUTURE JUST BLINKED / Tina / Tarot · Runes · Reiki / Today 12–5 / Sacred Ground. Light returns toward the eye.",
        },
    ]


def generation_prompts() -> Dict[str, str]:
    return {
        "A": "Photoreal macro closed eye, runes glowing beneath translucent skin, no lettering, vertical 9:16.",
        "B": "Same eye opens onto a rotating universe in the iris, rune ring, dimensional pupil, no lettering.",
        "C": "Camera enters pupil, three tarot cards emerge toward camera, one begins to turn, no Death card, no lettering.",
        "D": "Radiant energy from the illustrated palm fills the frame as a light transition, no lettering.",
        "E": "Do not generate type. Composite Helvetica Neue Bold locally.",
    }


def _fit_cover(im: Image.Image, w: int, h: int) -> Image.Image:
    im = im.convert("RGB")
    scale = max(w / im.width, h / im.height)
    nw, nh = int(im.width * scale + 0.5), int(im.height * scale + 0.5)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - w) // 2
    top = max(0, (nh - h) // 2)
    return im.crop((left, top, left + w, top + h))


def _watermark(im: Image.Image) -> Image.Image:
    canvas = im.convert("RGBA")
    draw = ImageDraw.Draw(canvas)
    cfg = engine_config().get("fonts") or {}
    font = ImageFont.truetype(
        cfg.get("helvetica_neue") or "/System/Library/Fonts/HelveticaNeue.ttc",
        28,
        index=int(cfg.get("helvetica_neue_bold_index") or 1),
    )
    draw.text((36, 36), "EXPERIMENTAL ANIMATIC — NOT FOR PUBLISH", font=font, fill=(255, 220, 120, 230))
    return canvas


def _label_card(profile_id: str, title: str, body: str) -> Image.Image:
    spec = profile(profile_id)
    w, h = int(spec["width"]), int(spec["height"])
    canvas = Image.new("RGBA", (w, h), (10, 8, 12, 255))
    draw = ImageDraw.Draw(canvas)
    cfg = engine_config().get("fonts") or {}
    path = cfg.get("helvetica_neue") or "/System/Library/Fonts/HelveticaNeue.ttc"
    idx = int(cfg.get("helvetica_neue_bold_index") or 1)
    title_font = ImageFont.truetype(path, 54 if profile_id != "feed" else 48, index=idx)
    body_font = ImageFont.truetype(path, 36 if profile_id != "feed" else 32, index=idx)
    draw.text((70, int(h * 0.38)), title, font=title_font, fill=GOLD)
    draw.text((70, int(h * 0.38) + 90), body, font=body_font, fill=(255, 255, 255, 255))
    draw.text((70, int(h * 0.38) + 160), "Paid motion not generated.", font=body_font, fill=(255, 220, 120, 255))
    return canvas


def _write_frames(profile_id: str) -> str:
    spec = profile(profile_id)
    w, h, fps = int(spec["width"]), int(spec["height"]), int(spec["fps"])
    frame_dir = os.path.join(OUT_DIR, f"frames-{profile_id}")
    os.makedirs(frame_dir, exist_ok=True)
    source = Image.open(SOURCE)
    n = 0
    # Shot A
    frames_a = int(2.5 * fps)
    for i in range(frames_a):
        amount = abs(((i / max(1, frames_a - 1)) * 2) - 1)
        base = _fit_cover(pulse_inner_glow(source, amount), w, h)
        frame = _watermark(paste_logo(base, LOGO))
        frame.convert("RGB").save(os.path.join(frame_dir, f"f{n:04d}.jpg"), quality=90)
        n += 1
    placeholders = [
        ("SHOT B — THE UNIVERSE WITHIN", "Eye opens onto a universe."),
        ("SHOT C — THE TAROT REVEAL", "Cards emerge from the pupil."),
        ("SHOT D — THE ENERGY TRANSITION", "Light becomes the title field."),
    ]
    durations = [2.5, 2.5, 1.5]
    for (title, body), dur in zip(placeholders, durations):
        card = _watermark(paste_logo(_label_card(profile_id, title, body), LOGO))
        for _ in range(int(dur * fps)):
            card.convert("RGB").save(os.path.join(frame_dir, f"f{n:04d}.jpg"), quality=90)
            n += 1
    lines = [
        {"text": "YOUR FUTURE JUST BLINKED.", "size": 58 if profile_id == "vertical" else 50, "y": int(h * 0.34), "appear_at": 0.0},
        {"text": "Tina", "size": 64, "y": int(h * 0.44), "appear_at": 0.4},
        {"text": "Tarot · Runes · Reiki", "size": 42, "y": int(h * 0.52), "appear_at": 0.8},
        {"text": "Today 12–5", "size": 42, "y": int(h * 0.58), "appear_at": 1.1},
        {"text": "Sacred Ground", "size": 40, "y": int(h * 0.66), "appear_at": 1.4},
    ]
    frames_e = int(3.5 * fps)
    for i in range(frames_e):
        t = i / fps
        frame = title_sequence_frame(profile_id=profile_id, t=t, duration=3.5, lines=lines)
        frame = _watermark(paste_logo(frame, LOGO))
        frame.convert("RGB").save(os.path.join(frame_dir, f"f{n:04d}.jpg"), quality=90)
        n += 1
    return frame_dir


def build_animatic() -> Dict[str, Any]:
    os.makedirs(OUT_DIR, exist_ok=True)
    source_report = inspect_source()
    outputs = {}
    for profile_id in ("vertical", "feed"):
        frame_dir = _write_frames(profile_id)
        dest = os.path.join(OUT_DIR, f"jan06-animatic-{profile_id}.mp4")
        encode_frames_to_mp4(
            os.path.join(frame_dir, "f%04d.jpg"),
            dest,
            fps=30,
            width=int(profile(profile_id)["width"]),
            height=int(profile(profile_id)["height"]),
        )
        thumb = os.path.join(OUT_DIR, f"jan06-animatic-{profile_id}-thumb.jpg")
        extract_frame(dest, thumb, at_s=0.2)
        type_thumb = os.path.join(OUT_DIR, f"jan06-animatic-{profile_id}-type.jpg")
        extract_frame(dest, type_thumb, at_s=12.2)
        outputs[profile_id] = {"video": dest, "thumb": thumb, "type_thumb": type_thumb}

    # Mobile type preview from the vertical type frame.
    type_frame = Image.open(outputs["vertical"]["type_thumb"])
    mobile = os.path.join(OUT_DIR, "jan06-type-mobile-preview.jpg")
    mobile_preview(type_frame, mobile)

    shots = []
    for spec in SHOTS_SPEC:
        shot = empty_shot(spec["shot_id"])
        shot.update(spec)
        shot["approval_status"] = "experimental"
        shots.append(shot)

    manifest = empty_manifest("2027-01-06")
    manifest.update(
        {
            "title": "YOUR FUTURE JUST BLINKED",
            "family": "interactive-intuition",
            "practitioner": "Tina",
            "services": "Tarot · Runes · Reiki",
            "calendar_ids": [34868],
            "verified_hours": "12:00-17:00 America/Chicago",
            "storyboard": storyboard(),
            "generation_prompts": generation_prompts(),
            "source_inspection": source_report,
            "shots": shots,
            "assets": {
                "source": SOURCE,
                "vertical_video": outputs["vertical"]["video"],
                "feed_video": outputs["feed"]["video"],
                "typography": outputs["vertical"]["type_thumb"],
            },
            "audio_status": "silent",
            "status": "experimental",
            "experimental": True,
            "founder_approved": False,
            "label": "ANIMATIC — timing and architecture preview, not a finished commercial",
            "built_at": datetime.now(CHICAGO).isoformat(),
        }
    )
    manifest_path = save_manifest(manifest)
    report = {
        "ok": True,
        "label": manifest["label"],
        "publishable": False,
        "source_inspection": source_report,
        "outputs": outputs,
        "mobile_preview": mobile,
        "manifest": manifest_path,
        "paid_generation": False,
    }
    with open(os.path.join(OUT_DIR, "jan06-animatic-report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    return report
