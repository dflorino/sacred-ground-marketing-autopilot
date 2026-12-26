"""Local proof-of-concept mornings. No paid generation. Not publishable."""

from __future__ import annotations

import json
import os
import shutil
from datetime import datetime
from typing import Any, Dict, List, Optional
from zoneinfo import ZoneInfo

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

from marketing.paths import ROOT

from .compose import paste_logo
from .ffmpeg_runtime import run_ffmpeg
from .profiles import profile
from .render import extract_frame
from .typography import fit_font, mobile_preview

CHICAGO = ZoneInfo("America/Chicago")
SRC = os.path.join(ROOT, "assets/_look/january-2027/cinematic-jan6")
OUT = os.path.join(ROOT, "assets/_look/january-2027/cinematic-poc")
SEE = os.path.join(ROOT, "assets/_look/january-2027/SEE-THESE/cinematic-poc")
LOGO = os.path.join(ROOT, "config/brand/sacred-ground-logo-circle-transparent.png")
FPS = 30

CARD_FACE = os.path.join(SRC, "stills/shot-c-last-37131-1080.jpg")
CARD_WORLD = os.path.join(SRC, "shots/c-lf-mid.jpg")
EYE_RUNES = os.path.join(SRC, "stills/shot-a-37128.jpg")
GALAXY_EYE = os.path.join(SRC, "v2-select/shot-b-2p4.jpg")


def _fit(im: Image.Image, w: int, h: int) -> Image.Image:
    im = im.convert("RGB")
    scale = max(w / im.width, h / im.height)
    nw, nh = int(im.width * scale + 0.5), int(im.height * scale + 0.5)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - w) // 2
    top = max(0, (nh - h) // 2)
    return im.crop((left, top, left + w, top + h))


def _text(
    draw: ImageDraw.ImageDraw,
    text: str,
    y: int,
    w: int,
    size: int,
    fill=(255, 236, 186, 255),
    align: str = "center",
    x: Optional[int] = None,
) -> None:
    font = fit_font(text, int(w * 0.88), size)
    bbox = font.getbbox(text)
    tw = bbox[2] - bbox[0]
    if x is None:
        x = 36 if align == "left" else (w - tw) // 2
    draw.text((x, y), text, font=font, fill=fill)


def _rounded(im: Image.Image, radius: int = 18) -> Image.Image:
    im = im.convert("RGBA")
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.size[0] - 1, im.size[1] - 1), radius=radius, fill=255)
    im.putalpha(mask)
    return im


def _perspective_card(face: Image.Image, progress: float, w: int, h: int) -> Image.Image:
    """Turn a card by squeezing width. Local illusion, not a paid generation."""
    face = face.convert("RGBA")
    squeeze = abs(1.0 - 2.0 * progress)
    nw = max(8, int(w * max(0.08, squeeze)))
    turned = face.resize((nw, h), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    canvas.paste(turned, ((w - nw) // 2, 0), turned)
    if progress < 0.5:
        shade = Image.new("RGBA", canvas.size, (0, 0, 0, int(90 * (1 - squeeze))))
        canvas = Image.alpha_composite(canvas, shade)
    return canvas


def _write_frames(frames: List[Image.Image], dest: str) -> str:
    tmp = dest + ".frames"
    if os.path.isdir(tmp):
        shutil.rmtree(tmp)
    os.makedirs(tmp, exist_ok=True)
    for i, frame in enumerate(frames):
        frame.convert("RGB").save(os.path.join(tmp, f"f{i:04d}.jpg"), quality=92)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    run_ffmpeg(
        [
            "-framerate",
            str(FPS),
            "-i",
            os.path.join(tmp, "f%04d.jpg"),
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-an",
            dest,
        ],
        timeout=180,
    )
    shutil.rmtree(tmp)
    return dest


def build_choose_card(profile_id: str = "vertical") -> Dict[str, Any]:
    spec = profile(profile_id)
    w, h = int(spec["width"]), int(spec["height"])
    world = _fit(Image.open(CARD_WORLD), w, h)
    face_src = Image.open(CARD_FACE).convert("RGB")
    moon = face_src.crop((int(face_src.width * 0.04), int(face_src.height * 0.40), int(face_src.width * 0.42), int(face_src.height * 0.82)))
    face = face_src.crop((int(face_src.width * 0.42), int(face_src.height * 0.38), int(face_src.width * 0.92), int(face_src.height * 0.86)))
    cw, ch = int(w * 0.28), int(h * 0.30)
    back = _rounded(moon.resize((cw, ch), Image.Resampling.LANCZOS))
    face = _rounded(face.resize((cw, ch), Image.Resampling.LANCZOS))
    frames: List[Image.Image] = []
    n = int(8.0 * FPS)
    for i in range(n):
        t = i / FPS
        canvas = ImageEnhance.Brightness(world).enhance(0.55).convert("RGBA")
        overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        positions = [int(w * 0.12), int(w * 0.36), int(w * 0.60)]
        y = int(h * 0.38)
        chosen = 1
        for idx, x in enumerate(positions):
            if t < 4.4:
                card = back
            elif idx == chosen:
                progress = min(1.0, max(0.0, (t - 4.4) / 1.1))
                if progress < 0.5:
                    card = _perspective_card(back, progress, cw, ch)
                else:
                    card = _perspective_card(face, progress, cw, ch)
            else:
                card = back
            overlay.alpha_composite(card, (x, y))
        if t < 4.2:
            _text(draw, "CHOOSE A CARD", int(h * 0.12), w, 64)
            _text(draw, "BEFORE IT TURNS", int(h * 0.18), w, 42)
            _text(draw, "LEFT    MIDDLE    RIGHT", int(h * 0.74), w, 34)
        else:
            _text(draw, "YOU WAITED.", int(h * 0.12), w, 56)
            _text(draw, "THE MIDDLE ONE TURNED.", int(h * 0.18), w, 36)
            _text(draw, "WATCH AGAIN. CHOOSE FIRST.", int(h * 0.74), w, 32)
        canvas = Image.alpha_composite(canvas, overlay)
        if t > 6.4:
            canvas = paste_logo(canvas, LOGO)
        frames.append(canvas.convert("RGB"))
    dest = os.path.join(OUT, f"poc-choose-card-{profile_id}.mp4")
    _write_frames(frames, dest)
    thumb = os.path.join(SEE, f"poc-choose-card-{profile_id}.jpg")
    extract_frame(dest, thumb, at_s=6.2)
    return {"video": dest, "thumb": thumb, "concept": "Choose a card before the reveal"}


def build_fourth_wall(profile_id: str = "feed") -> Dict[str, Any]:
    spec = profile(profile_id)
    w, h = int(spec["width"]), int(spec["height"])
    world = _fit(Image.open(CARD_FACE), w, h)
    frames: List[Image.Image] = []
    n = int(7.0 * FPS)
    for i in range(n):
        t = i / FPS
        canvas = world.convert("RGBA")
        overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        emerge = min(1.0, max(0.0, (t - 1.2) / 2.0))
        if emerge > 0:
            card = world.crop((int(w * 0.46), int(h * 0.40), int(w * 0.94), int(h * 0.88))).convert("RGBA")
            scale = 1.0 + 0.55 * emerge
            nw, nh = int(card.width * scale), int(card.height * scale)
            card = _rounded(card.resize((nw, nh), Image.Resampling.LANCZOS), radius=22)
            card = card.rotate(-11 * emerge, expand=True, resample=Image.Resampling.BICUBIC)
            # Shadow so the card feels in front of the photograph, not pasted on it.
            shadow = Image.new("RGBA", card.size, (0, 0, 0, 0))
            sd = ImageDraw.Draw(shadow)
            sd.rounded_rectangle((10, 14, card.size[0] - 4, card.size[1] - 2), radius=22, fill=(0, 0, 0, int(120 * emerge)))
            shadow = shadow.filter(ImageFilter.GaussianBlur(12))
            x = int(w * 0.42 + 70 * emerge)
            y = int(h * 0.34 - 40 * emerge)
            overlay.alpha_composite(shadow, (x, y))
            overlay.alpha_composite(card, (x, y))
        if t < 1.2:
            _text(draw, "THIS WAS SUPPOSED TO STAY INSIDE", int(h * 0.08), w, 34)
        elif t > 3.4:
            _text(draw, "IT DID NOT.", int(h * 0.08), w, 56)
            _text(draw, "SACRED GROUND", int(h * 0.90), w, 28)
        canvas = Image.alpha_composite(canvas, overlay)
        if t > 5.2:
            canvas = paste_logo(canvas, LOGO)
        frames.append(canvas.convert("RGB"))
    dest = os.path.join(OUT, f"poc-fourth-wall-{profile_id}.mp4")
    _write_frames(frames, dest)
    thumb = os.path.join(SEE, f"poc-fourth-wall-{profile_id}.jpg")
    extract_frame(dest, thumb, at_s=4.4)
    return {"video": dest, "thumb": thumb, "concept": "A tarot card breaks the feed frame"}


def build_notice_first(profile_id: str = "vertical") -> Dict[str, Any]:
    spec = profile(profile_id)
    w, h = int(spec["width"]), int(spec["height"])
    eye = _fit(Image.open(EYE_RUNES), w, h)
    frames: List[Image.Image] = []
    n = int(7.5 * FPS)
    for i in range(n):
        t = i / FPS
        canvas = eye.convert("RGBA")
        overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        # Dark hair holds the type. No cream flyer band.
        gold = (245, 226, 168, 255)
        if t < 2.4:
            _text(draw, "WHAT DID YOU", int(h * 0.10), w, 46, fill=gold, align="left")
            _text(draw, "NOTICE FIRST?", int(h * 0.145), w, 46, fill=gold, align="left")
        elif t < 5.0:
            pulse = 0.5 + 0.5 * np.sin(t * 8)
            r = int(42 + 8 * pulse)
            cx, cy = int(w * 0.46), int(h * 0.62)
            draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=gold, width=4)
            _text(draw, "THE LOWER", int(h * 0.10), w, 50, fill=gold, align="left")
            _text(draw, "RUNE.", int(h * 0.145), w, 50, fill=gold, align="left")
        else:
            _text(draw, "WATCH AGAIN.", int(h * 0.10), w, 46, fill=gold, align="left")
            _text(draw, "MOST PEOPLE", int(h * 0.145), w, 34, fill=gold, align="left")
            _text(draw, "SEE THE EYE FIRST.", int(h * 0.180), w, 34, fill=gold, align="left")
        canvas = Image.alpha_composite(canvas, overlay)
        if t > 5.8:
            canvas = paste_logo(canvas, LOGO)
        frames.append(canvas.convert("RGB"))
    dest = os.path.join(OUT, f"poc-notice-first-{profile_id}.mp4")
    _write_frames(frames, dest)
    thumb = os.path.join(SEE, f"poc-notice-first-{profile_id}.jpg")
    extract_frame(dest, thumb, at_s=3.4)
    mobile = os.path.join(SEE, f"poc-notice-first-{profile_id}-mobile.jpg")
    mobile_preview(Image.open(thumb), mobile)
    return {"video": dest, "thumb": thumb, "mobile": mobile, "concept": "What did you notice first?"}


def build_all() -> Dict[str, Any]:
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(SEE, exist_ok=True)
    report = {
        "ok": True,
        "label": "LOCAL PROOF OF CONCEPT — NOT FOR PUBLISH",
        "paid_generation": False,
        "choose_card": build_choose_card("vertical"),
        "fourth_wall": build_fourth_wall("feed"),
        "notice_first": build_notice_first("vertical"),
        "built_at": datetime.now(CHICAGO).isoformat(),
        "note": "These reuse January 6 components to prove local methods. They are not daily templates.",
    }
    with open(os.path.join(OUT, "poc-local-report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    return report


if __name__ == "__main__":
    print(json.dumps(build_all(), indent=2))
