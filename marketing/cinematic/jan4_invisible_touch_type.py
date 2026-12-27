"""January 4 Invisible Touch local type. White on the dark band. No paid generation."""

from __future__ import annotations

import os
import shutil
from typing import Tuple

from PIL import Image, ImageDraw, ImageFont

from marketing.paths import ROOT

from .compose import paste_logo
from .ffmpeg_runtime import run_ffmpeg
from .jan6_v2 import LOGO
from .render import encode_frames_to_mp4, extract_frame

OUT = os.path.join(ROOT, "assets/_look/january-2027/cinematic-jan4-invisible-touch")
SEE = os.path.join(ROOT, "assets/_look/january-2027/SEE-THESE/cinematic-jan4-invisible-touch")
SRC = os.path.join(OUT, "jan4-invisible-touch-source.mp4")
AVENIR = "/System/Library/Fonts/Avenir Next.ttc"
WHITE = (255, 255, 255, 255)
FPS = 30
LINE_A = ("Not everything that touches us", "can be seen.")
LINE_B = ("Reiki with Lita", "January 4  ·  1–4 PM", "Sacred Ground")
CONTACT = "shopsacredground.com  ·  847-749-3922"
LOCKED_VERTICAL = "jan4-invisible-touch-locked-vertical.mp4"
LOCKED_FEED = "jan4-invisible-touch-locked-feed.mp4"


def locked_paths() -> Tuple[str, ...]:
    return tuple(
        os.path.join(folder, name)
        for folder in (OUT, SEE)
        for name in (LOCKED_VERTICAL, LOCKED_FEED)
    )


def founder_locked() -> bool:
    return any(os.path.isfile(path) for path in locked_paths())


def _smooth(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return x * x * (3.0 - 2.0 * x)


def _opacity(t: float, start: float, hold_end: float, fade: float = 0.28) -> float:
    if t < start or t >= hold_end:
        return 0.0
    if t < start + fade:
        return _smooth((t - start) / fade)
    if t > hold_end - fade:
        return _smooth((hold_end - t) / fade)
    return 1.0


def _font(size: int, index: int = 0) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(AVENIR, size, index=index)


def _draw_centered(overlay: Image.Image, text: str, y: int, font: ImageFont.FreeTypeFont, opacity: float) -> None:
    if opacity <= 0:
        return
    layer = Image.new("RGBA", overlay.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    box = font.getbbox(text)
    x = (overlay.size[0] - (box[2] - box[0])) // 2
    draw.text((x, y), text, font=font, fill=(255, 255, 255, int(255 * opacity)))
    overlay.alpha_composite(layer)


def _fit_vertical(src: Image.Image) -> Image.Image:
    return src.convert("RGB").resize((1080, 1920), Image.Resampling.LANCZOS)


def _fit_feed(vertical: Image.Image) -> Image.Image:
    w, h = vertical.size
    crop_h = int(round(w / (1080 / 1350)))
    top = max(0, (h - crop_h) // 2)
    return vertical.crop((0, top, w, top + crop_h)).resize((1080, 1350), Image.Resampling.LANCZOS)


def apply_type(picture: Image.Image, profile_id: str, t: float) -> Image.Image:
    canvas = picture.convert("RGBA")
    overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    a = _opacity(t, 3.40, 4.72)
    b = _opacity(t, 4.72, 5.70)
    if profile_id == "feed":
        # Feed crop loses the dark vertical top. White sits on the quieter lower rings.
        y_a, gap_a, size_a = 980, 46, 40
        y_b, gap_b, size_b = 960, 48, 42
        y_c, size_c = 1128, 28
    else:
        # Vertical top is the dark band on this plate.
        y_a, gap_a, size_a = 150, 58, 48
        y_b, gap_b, size_b = 128, 58, 52
        y_c, size_c = 310, 28
    if a > 0:
        for i, line in enumerate(LINE_A):
            _draw_centered(overlay, line, y_a + i * gap_a, _font(size_a, 0), a)
    if b > 0:
        _draw_centered(overlay, LINE_B[0], y_b, _font(size_b, 0), b)
        _draw_centered(overlay, LINE_B[1], y_b + gap_b, _font(size_b - 8, 0), b)
        _draw_centered(overlay, LINE_B[2], y_b + gap_b * 2, _font(size_b - 10, 0), b)
        _draw_centered(overlay, CONTACT, y_c, _font(size_c, 5), b)
    canvas = Image.alpha_composite(canvas, overlay)
    return paste_logo(canvas, LOGO).convert("RGB")


def _preserve(name: str) -> None:
    for folder in (OUT, SEE):
        src = os.path.join(folder, name)
        dest = os.path.join(folder, name.replace(".mp4", "-gold.mp4"))
        if os.path.isfile(src) and not os.path.isfile(dest):
            shutil.copy2(src, dest)


def build() -> Tuple[str, str]:
    if founder_locked():
        raise SystemExit(
            "January 4 white cut is Founder-locked. Do not rebuild. "
            "Locked files: jan4-invisible-touch-locked-vertical.mp4 and "
            "jan4-invisible-touch-locked-feed.mp4."
        )
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(SEE, exist_ok=True)
    _preserve("jan4-invisible-touch-type-review-vertical.mp4")
    _preserve("jan4-invisible-touch-type-review-feed.mp4")
    raw_dir = os.path.join(OUT, "frames-src-white")
    if os.path.isdir(raw_dir):
        shutil.rmtree(raw_dir)
    os.makedirs(raw_dir, exist_ok=True)
    run_ffmpeg(
        [
            "-i",
            SRC,
            "-vf",
            f"fps={FPS},scale=1080:1920:flags=lanczos",
            os.path.join(raw_dir, "f%04d.jpg"),
        ],
        timeout=180,
    )
    names = sorted(n for n in os.listdir(raw_dir) if n.endswith(".jpg"))
    built = {}
    for profile_id in ("vertical", "feed"):
        work = os.path.join(OUT, f"frames-type-white-{profile_id}")
        if os.path.isdir(work):
            shutil.rmtree(work)
        os.makedirs(work, exist_ok=True)
        for i, name in enumerate(names):
            t = i / float(FPS)
            frame = Image.open(os.path.join(raw_dir, name)).convert("RGB")
            if profile_id == "feed":
                frame = _fit_feed(frame)
            else:
                frame = _fit_vertical(frame)
            apply_type(frame, profile_id, t).save(os.path.join(work, f"f{i:04d}.jpg"), quality=92)
        dest = os.path.join(OUT, f"jan4-invisible-touch-type-review-{profile_id}.mp4")
        encode_frames_to_mp4(os.path.join(work, "f%04d.jpg"), dest, fps=FPS, width=1080, height=1920 if profile_id == "vertical" else 1350)
        shutil.copy2(dest, os.path.join(SEE, os.path.basename(dest)))
        built[profile_id] = dest
    extract_frame(built["vertical"], os.path.join(SEE, "jan4-type-open.jpg"), at_s=0.08)
    extract_frame(built["vertical"], os.path.join(SEE, "jan4-type-climax.jpg"), at_s=4.10)
    extract_frame(built["vertical"], os.path.join(SEE, "jan4-type-facts.jpg"), at_s=5.20)
    extract_frame(built["vertical"], os.path.join(SEE, "jan4-type-end.jpg"), at_s=5.90)
    extract_frame(built["feed"], os.path.join(SEE, "jan4-type-feed-facts.jpg"), at_s=5.20)
    return built["vertical"], built["feed"]


if __name__ == "__main__":
    print("\n".join(build()))
