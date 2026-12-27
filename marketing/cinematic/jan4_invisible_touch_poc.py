"""January 4 THE INVISIBLE TOUCH local proof. Zero paid generation. Not publishable."""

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
from .jan6_v2 import FPS, LOGO
from .loop_build import frame_mae, three_cycle_joins
from .profiles import profile
from .render import encode_frames_to_mp4, extract_frame
from .typography import mobile_preview
from .validate import inspect_video

CHICAGO = ZoneInfo("America/Chicago")
OUT = os.path.join(ROOT, "assets/_look/january-2027/cinematic-jan4-invisible-touch")
SEE = os.path.join(ROOT, "assets/_look/january-2027/SEE-THESE/cinematic-jan4-invisible-touch")
AVENIR = "/System/Library/Fonts/Avenir Next.ttc"
GOLD = (232, 196, 112, 255)
IVORY = (244, 232, 206, 255)
DURATION = 12.0
LINE_A = ("Not everything that touches us", "can be seen.")
LINE_B = ("Reiki with Lita", "January 4  ·  1–4 PM", "Sacred Ground")
CONTACT = "shopsacredground.com  ·  847-749-3922"


def _smooth(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return x * x * (3.0 - 2.0 * x)


def _energy(t: float) -> float:
    if t <= 0.70:
        return 0.0
    if t < 2.0:
        return _smooth((t - 0.70) / 1.30)
    if t < 7.50:
        return 1.0
    if t < 11.35:
        return 1.0 - _smooth((t - 7.50) / 3.85)
    return 0.0


def _climax(t: float) -> float:
    if t < 4.50:
        return 0.35 + 0.65 * _energy(t)
    if t < 7.50:
        return 1.0
    return _energy(t)


def _grid(w: int, h: int) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx = (w - 1) * 0.50
    cy = (h - 1) * 0.46
    # Slight downward camera: ripples read as water ellipses, not a flat target.
    radius = np.sqrt((xx - cx) ** 2 + ((yy - cy) * 1.22) ** 2)
    return xx, yy, radius


def _still_plate(w: int, h: int, xx: np.ndarray, yy: np.ndarray, radius: np.ndarray) -> np.ndarray:
    rng = np.random.default_rng(4)
    noise = rng.normal(0.0, 1.0, (h, w)).astype(np.float32)
    # Soften noise into a quiet water grain.
    noise = (
        noise
        + np.roll(noise, 1, 0)
        + np.roll(noise, -1, 0)
        + np.roll(noise, 1, 1)
        + np.roll(noise, -1, 1)
    ) / 5.0
    plate = np.zeros((h, w, 3), dtype=np.float32)
    plate[..., 0] = 22.0 + noise * 4.2
    plate[..., 1] = 17.0 + noise * 3.2
    plate[..., 2] = 12.0 + noise * 2.2
    # Broad quiet sheen so the opening reads as water, not a black void.
    sheen = 0.62 + 0.38 * np.sin((yy / h) * np.pi)
    plate *= sheen[..., None]
    refl = np.exp(-(((xx - w * 0.50) / (w * 0.40)) ** 2 + ((yy - h * 0.27) / (h * 0.20)) ** 2))
    plate[..., 0] += refl * 52.0
    plate[..., 1] += refl * 38.0
    plate[..., 2] += refl * 16.0
    vignette = np.clip(1.05 - (radius / (max(w, h) * 0.78)) ** 2, 0.42, 1.0)
    plate *= vignette[..., None]
    return plate


def _height(radius: np.ndarray, t: float) -> np.ndarray:
    age = t - 0.70
    energy = _energy(t)
    if age <= 0.0 or energy <= 0.0:
        return np.zeros_like(radius)
    speed = 340.0
    front = speed * age
    wavelength = 48.0
    phase = (radius - front) * (2.0 * np.pi / wavelength)
    behind = np.clip((front - radius + 22.0) / 42.0, 0.0, 1.0)
    radial = 1.0 / (1.0 + radius / 260.0)
    # Broader crests, deeper troughs. Water, not grooves.
    primary = np.sin(phase) * behind * radial
    primary = np.sign(primary) * (np.abs(primary) ** 0.72)
    secondary = 0.32 * np.sin(phase * 1.13 + 0.7) * behind * radial
    late = max(0.0, age - 0.85)
    front2 = speed * 0.68 * late
    phase2 = (radius - front2) * (2.0 * np.pi / 62.0)
    behind2 = np.clip((front2 - radius + 16.0) / 34.0, 0.0, 1.0)
    tertiary = 0.26 * np.sin(phase2) * behind2 * radial
    return (primary + secondary + tertiary) * energy


def render_water(t: float, w: int, h: int, cache: Dict[str, Any]) -> Image.Image:
    if cache.get("size") != (w, h):
        xx, yy, radius = _grid(w, h)
        cache.clear()
        cache["size"] = (w, h)
        cache["xx"] = xx
        cache["yy"] = yy
        cache["radius"] = radius
        cache["still"] = _still_plate(w, h, xx, yy, radius)
    radius = cache["radius"]
    still = cache["still"]
    energy = _energy(t)
    if energy <= 0.0:
        rgb = np.clip(still, 0, 255).astype(np.uint8)
        return Image.fromarray(rgb)
    height = _height(radius, t)
    dy, dx = np.gradient(height)
    # Refract the still plate through the wave so the surface reads as water.
    shift_x = np.clip(dx * 18.0, -14.0, 14.0)
    shift_y = np.clip(dy * 18.0, -14.0, 14.0)
    src_x = np.clip(cache["xx"] + shift_x, 0, w - 1).astype(np.int32)
    src_y = np.clip(cache["yy"] + shift_y, 0, h - 1).astype(np.int32)
    rgb = still[src_y, src_x].copy()
    nx = -dx * 5.4
    ny = -dy * 5.4
    nz = np.ones_like(height)
    norm = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
    nx, ny, nz = nx / norm, ny / norm, nz / norm
    lx, ly, lz = -0.28, -0.62, 0.73
    ndotl = np.clip(nx * lx + ny * ly + nz * lz, 0.0, 1.0)
    spec = ndotl ** 18
    slope = np.clip(np.sqrt(dx * dx + dy * dy) * 3.1, 0.0, 1.0)
    trough = np.clip(-height, 0.0, 1.0)
    glow = _climax(t)
    contact = np.exp(-(radius / 42.0) ** 2) * min(1.0, max(0.0, (t - 0.70) / 0.22)) * energy
    gold = np.array([236.0, 184.0, 74.0], dtype=np.float32)
    warm = np.array([255.0, 216.0, 146.0], dtype=np.float32)
    rgb *= (1.0 - 0.38 * trough * energy)[..., None]
    rgb += spec[..., None] * gold * (0.70 + 0.85 * glow) * energy
    rgb += slope[..., None] * warm * (0.28 + 0.34 * glow) * energy
    rgb += contact[..., None] * warm * 2.10
    field = np.clip(slope * 0.55 + spec * 0.45, 0.0, 1.0) * glow * energy
    rgb = rgb * (1.0 - 0.12 * field[..., None]) + gold * (0.16 * field[..., None])
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))


def _font(size: int, index: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(AVENIR, size, index=index)


def _text_width(font: ImageFont.FreeTypeFont, text: str) -> int:
    box = font.getbbox(text)
    return int(box[2] - box[0])


def _draw_centered(overlay: Image.Image, text: str, y: int, font: ImageFont.FreeTypeFont, fill, opacity: float) -> None:
    if opacity <= 0:
        return
    layer = Image.new("RGBA", overlay.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    x = (overlay.size[0] - _text_width(font, text)) // 2
    rgba = (fill[0], fill[1], fill[2], int(255 * max(0.0, min(1.0, opacity))))
    draw.text((x, y), text, font=font, fill=rgba)
    overlay.alpha_composite(layer)


def _type_opacity(t: float, start: float, hold_end: float, fade: float = 0.35) -> float:
    if t < start or t >= hold_end:
        return 0.0
    if t < start + fade:
        return _smooth((t - start) / fade)
    if t > hold_end - fade:
        return _smooth((hold_end - t) / fade)
    return 1.0


def apply_type(picture: Image.Image, profile_id: str, t: float) -> Image.Image:
    spec = profile(profile_id)
    w, h = int(spec["width"]), int(spec["height"])
    canvas = picture.convert("RGBA")
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    a = _type_opacity(t, 4.50, 7.50)
    b = _type_opacity(t, 7.50, 10.00)
    if profile_id == "feed":
        y_a, gap_a, size_a = 1048, 44, 36
        y_b, gap_b, size_b = 1028, 38, 30
        y_c = 1176
    else:
        y_a, gap_a, size_a = 1568, 60, 48
        y_b, gap_b, size_b = 1548, 50, 38
        y_c = 1768
    if a > 0:
        for i, line in enumerate(LINE_A):
            _draw_centered(overlay, line, y_a + i * gap_a, _font(size_a, 0), IVORY, a)
    if b > 0:
        for i, line in enumerate(LINE_B):
            fill = GOLD if i == 0 else IVORY
            _draw_centered(overlay, line, y_b + i * gap_b, _font(size_b if i else size_b + 6, 0), fill, b)
        _draw_centered(overlay, CONTACT, y_c, _font(20 if profile_id == "feed" else 24, 5), GOLD, b)
    canvas = Image.alpha_composite(canvas, overlay)
    canvas = paste_logo(canvas, LOGO)
    return canvas.convert("RGB")


def _fit_feed(vertical: Image.Image) -> Image.Image:
    # Centered action. Crop the locked 9:16 proof to 4:5.
    w, h = vertical.size
    crop_h = int(w / (1080 / 1350) + 0.5)
    top = max(0, (h - crop_h) // 2)
    return vertical.crop((0, top, w, top + crop_h)).resize((1080, 1350), Image.Resampling.LANCZOS)


def build_proof() -> Dict[str, Any]:
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(SEE, exist_ok=True)
    n = int(round(DURATION * FPS))
    cache: Dict[str, Any] = {}
    vertical_frames: List[Image.Image] = []
    feed_frames: List[Image.Image] = []
    still = render_water(0.0, 1080, 1920, cache)
    for i in range(n):
        t = i / float(FPS)
        water = still if i == 0 or i == n - 1 else render_water(t, 1080, 1920, cache)
        vertical_frames.append(apply_type(water, "vertical", 0.0 if i in (0, n - 1) else t))
        feed_frames.append(apply_type(_fit_feed(water), "feed", 0.0 if i in (0, n - 1) else t))
    # Exact loop boundary: final frame is the opening frame.
    vertical_frames[-1] = vertical_frames[0].copy()
    feed_frames[-1] = feed_frames[0].copy()
    built = {}
    for profile_id, frames in (("vertical", vertical_frames), ("feed", feed_frames)):
        work = os.path.join(OUT, f"frames-poc-{profile_id}")
        if os.path.isdir(work):
            shutil.rmtree(work)
        os.makedirs(work, exist_ok=True)
        for i, im in enumerate(frames):
            im.save(os.path.join(work, f"f{i:04d}.jpg"), quality=92)
        dest = os.path.join(OUT, f"jan4-invisible-touch-poc-{profile_id}.mp4")
        spec = profile(profile_id)
        encode_frames_to_mp4(
            os.path.join(work, "f%04d.jpg"),
            dest,
            fps=FPS,
            width=int(spec["width"]),
            height=int(spec["height"]),
        )
        see_mp4 = os.path.join(SEE, os.path.basename(dest))
        shutil.copy2(dest, see_mp4)
        info = inspect_video(dest)
        built[profile_id] = {"video": dest, "see": see_mp4, "inspect": info, "frames": len(frames)}
    thumbs = {}
    samples = (
        ("open", 0.10),
        ("contact", 1.20),
        ("transform", 3.20),
        ("climax", 5.80),
        ("release", 8.60),
        ("return", 11.20),
        ("final", 11.95),
    )
    for key, at in samples:
        dest = os.path.join(SEE, f"jan4-touch-poc-{key}.jpg")
        extract_frame(built["vertical"]["video"], dest, at_s=at)
        thumbs[key] = dest
    for key, at in (("feed-open", 0.10), ("feed-climax", 5.80), ("feed-final", 11.95)):
        dest = os.path.join(SEE, f"jan4-touch-poc-{key}.jpg")
        extract_frame(built["feed"]["video"], dest, at_s=at)
        thumbs[key] = dest
    mobile = os.path.join(SEE, "jan4-touch-poc-facts-mobile.jpg")
    mobile_preview(Image.open(thumbs["release"]), mobile)
    qa = {}
    for profile_id in ("vertical", "feed"):
        src = built[profile_id]["video"]
        dur = float(built[profile_id]["inspect"].get("duration_s") or DURATION)
        open_path = os.path.join(SEE, f"jan4-touch-poc-{profile_id}-open-compare.jpg")
        final_path = os.path.join(SEE, f"jan4-touch-poc-{profile_id}-final-compare.jpg")
        extract_frame(src, open_path, at_s=0.04)
        extract_frame(src, final_path, at_s=max(0.08, dur - 0.04))
        qa[profile_id] = {
            "open_final_mae": frame_mae(open_path, final_path),
            "three_cycle": three_cycle_joins(src, os.path.join(OUT, f"qa-poc-{profile_id}"), dur),
        }
    report = {
        "ok": True,
        "built_at": datetime.now(CHICAGO).isoformat(),
        "label": "LOCAL PROOF — NOT FOR PUBLISH",
        "paid_generation_usd": 0,
        "audio": "silent",
        "duration_s": DURATION,
        "loop": "procedural return to the opening still. No reverse. No crossfade.",
        "vertical": built["vertical"],
        "feed": built["feed"],
        "thumbs": thumbs,
        "mobile": mobile,
        "qa": qa,
        "note": "Zero-cost proof. Premium generation stays closed until Founder approval.",
    }
    with open(os.path.join(OUT, "poc-report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    return report


def preview_keys() -> List[str]:
    os.makedirs(SEE, exist_ok=True)
    cache: Dict[str, Any] = {}
    paths = []
    for key, t in (("still", 0.2), ("contact", 1.2), ("transform", 3.2), ("climax", 5.8), ("release", 8.6), ("settle", 11.2)):
        im = apply_type(render_water(t, 1080, 1920, cache), "vertical", t)
        dest = os.path.join(SEE, f"jan4-touch-preview-{key}.jpg")
        im.save(dest, quality=92)
        paths.append(dest)
    return paths


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        print("\n".join(preview_keys()))
    else:
        print(json.dumps(build_proof(), indent=2))
