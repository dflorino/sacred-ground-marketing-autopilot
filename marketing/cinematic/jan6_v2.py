"""January 6 v2 experimental recut. Existing footage only. Not publishable."""

from __future__ import annotations

import json
import math
import os
import shutil
import wave
from datetime import datetime
from typing import Any, Dict, List
from zoneinfo import ZoneInfo

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from marketing.paths import ROOT

from .compose import paste_logo
from .ffmpeg_runtime import run_ffmpeg
from .profiles import profile
from .render import extract_frame, mix_audio
from .typography import fit_font, mobile_preview
from .validate import inspect_video

CHICAGO = ZoneInfo("America/Chicago")
SRC = os.path.join(ROOT, "assets/_look/january-2027/cinematic-jan6")
OUT = os.path.join(SRC, "v2")
SEE = os.path.join(ROOT, "assets/_look/january-2027/SEE-THESE/cinematic-jan6")
LOGO = os.path.join(ROOT, "config/brand/sacred-ground-logo-circle-transparent.png")
FPS = 30
ORIGINAL_VERTICAL = os.path.join(SRC, "jan06-cinematic-vertical.mp4")
ORIGINAL_FEED = os.path.join(SRC, "jan06-cinematic-feed.mp4")

SHOT_A = os.path.join(SRC, "shots/shot-a.mp4")
SHOT_B = os.path.join(SRC, "shots/shot-b.mp4")
SHOT_C = os.path.join(SRC, "shots/shot-c-lastframe.mp4")


def _fit(im: Image.Image, w: int, h: int) -> Image.Image:
    im = im.convert("RGB")
    scale = max(w / im.width, h / im.height)
    nw, nh = int(im.width * scale + 0.5), int(im.height * scale + 0.5)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - w) // 2
    top = max(0, int((nh - h) * 0.42))
    return im.crop((left, top, left + w, top + h))


def _extract_span(src: str, dest_dir: str, start: float, end: float) -> List[str]:
    os.makedirs(dest_dir, exist_ok=True)
    pattern = os.path.join(dest_dir, "f%04d.jpg")
    run_ffmpeg(
        [
            "-ss",
            f"{start:.3f}",
            "-to",
            f"{end:.3f}",
            "-i",
            src,
            "-vf",
            f"fps={FPS}",
            "-q:v",
            "2",
            pattern,
        ],
        timeout=120,
    )
    names = sorted(
        os.path.join(dest_dir, name)
        for name in os.listdir(dest_dir)
        if name.endswith(".jpg")
    )
    if not names:
        raise RuntimeError(f"no_frames:{src}:{start}-{end}")
    return names


def _blend(a: Image.Image, b: Image.Image, t: float) -> Image.Image:
    return Image.blend(a.convert("RGB"), b.convert("RGB"), max(0.0, min(1.0, t)))


def _type_frame(base: Image.Image, t: float, profile_id: str) -> Image.Image:
    spec = profile(profile_id)
    w, h = int(spec["width"]), int(spec["height"])
    canvas = _fit(base, w, h).convert("RGBA")
    # Darken only the starfield above the cards. The world stays visible.
    veil = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    vd = ImageDraw.Draw(veil)
    band_h = int(h * (0.42 if profile_id == "vertical" else 0.38))
    for y in range(band_h):
        alpha = int(150 * (1.0 - y / max(1, band_h)))
        vd.line([(0, y), (w, y)], fill=(4, 3, 10, alpha))
    canvas = Image.alpha_composite(canvas, veil)
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    lines = [
        ("YOUR FUTURE JUST BLINKED.", 0.00, 54 if profile_id == "vertical" else 42, 0.055),
        ("TINA", 0.22, 108 if profile_id == "vertical" else 82, 0.115),
        ("TAROT  ·  RUNES  ·  REIKI", 0.48, 38 if profile_id == "vertical" else 32, 0.205),
        ("TODAY  12–5", 0.70, 46 if profile_id == "vertical" else 38, 0.250),
        ("SACRED GROUND", 0.92, 32 if profile_id == "vertical" else 28, 0.300),
    ]
    for text, appear, size, y_frac in lines:
        local = 0.0 if t < appear else min(1.0, (t - appear) / 0.32)
        if local <= 0:
            continue
        font = fit_font(text, int(w * 0.88), size)
        bbox = font.getbbox(text)
        tw = bbox[2] - bbox[0]
        x = (w - tw) // 2
        y = int(h * y_frac)
        mask = Image.new("L", (w, h), 0)
        md = ImageDraw.Draw(mask)
        reveal = int(w * local)
        md.rectangle((0, 0, reveal, h), fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(10))
        layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.text((x + 1, y + 2), text, font=font, fill=(238, 191, 42, int(90 * local)))
        ld.text((x, y), text, font=font, fill=(255, 236, 186, int(255 * local)))
        layer.putalpha(
            Image.fromarray(
                np.minimum(np.array(layer.split()[-1]), np.array(mask)).astype(np.uint8)
            )
        )
        overlay = Image.alpha_composite(overlay, layer)
    canvas = Image.alpha_composite(canvas, overlay)
    if t >= 1.15:
        canvas = paste_logo(canvas, LOGO)
    return canvas.convert("RGB")


def _iris(src: Image.Image, dest: Image.Image, progress: float, w: int, h: int) -> Image.Image:
    a = src.convert("RGBA")
    b = dest.convert("RGBA")
    mask = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(mask)
    radius = int(max(w, h) * 1.05 * progress)
    cx, cy = w // 2, int(h * 0.40)
    draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(16))
    return Image.composite(b, a, mask).convert("RGB")


def _write_video(frame_dir: str, dest: str) -> str:
    run_ffmpeg(
        [
            "-framerate",
            str(FPS),
            "-i",
            os.path.join(frame_dir, "f%04d.jpg"),
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-an",
            dest,
        ],
        timeout=180,
    )
    return dest


def _tone(freq: float, dur: float, sr: int, amp: float, decay: float = 4.0) -> np.ndarray:
    n = int(sr * dur)
    t = np.arange(n) / sr
    env = np.exp(-decay * t)
    return (amp * env * np.sin(2 * math.pi * freq * t)).astype(np.float32)


def write_original_sfx(dest: str, duration: float) -> str:
    sr = 44100
    n = int(sr * duration)
    audio = np.zeros(n, dtype=np.float32)

    def add(start: float, clip: np.ndarray) -> None:
        i = int(start * sr)
        if i >= n:
            return
        audio[i : i + len(clip)] += clip[: max(0, n - i)]

    add(0.10, _tone(52, 0.20, sr, 0.20, decay=11))
    add(0.78, _tone(48, 0.18, sr, 0.16, decay=12))
    crystal = _tone(1320, 0.48, sr, 0.08, decay=5.5) + _tone(1980, 0.48, sr, 0.045, decay=7)
    add(1.28, crystal)
    sweep_n = int(0.62 * sr)
    tt = np.arange(sweep_n) / sr
    sweep = (0.065 * np.sin(2 * math.pi * (160 + 380 * tt) * tt) * np.hanning(sweep_n)).astype(
        np.float32
    )
    add(3.55, sweep)
    add(6.05, _tone(86, 0.32, sr, 0.16, decay=8.5))
    peak = float(np.max(np.abs(audio))) or 1.0
    audio = np.clip(audio / peak * 0.52, -1, 1)
    pcm = (audio * 32767).astype(np.int16)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with wave.open(dest, "w") as fh:
        fh.setnchannels(1)
        fh.setsampwidth(2)
        fh.setframerate(sr)
        fh.writeframes(pcm.tobytes())
    return dest


def _assemble_profile(profile_id: str) -> Dict[str, Any]:
    spec = profile(profile_id)
    w, h = int(spec["width"]), int(spec["height"])
    work = os.path.join(OUT, f"frames-{profile_id}")
    if os.path.isdir(work):
        shutil.rmtree(work)
    os.makedirs(work, exist_ok=True)
    tmp_root = os.path.join(OUT, f"src-{profile_id}")
    if os.path.isdir(tmp_root):
        shutil.rmtree(tmp_root)
    spans = [
        (SHOT_A, 0.00, 1.15, "a"),
        (SHOT_B, 1.48, 3.68, "b"),
        (SHOT_C, 1.18, 3.48, "c"),
    ]
    frames: List[Image.Image] = []
    for src, start, end, prefix in spans:
        paths = _extract_span(src, os.path.join(tmp_root, prefix), start, end)
        frames.extend(_fit(Image.open(path), w, h) for path in paths)
    # Short dissolves so the galaxy punch-in and card emergence feel continuous.
    fade = 5
    if len(frames) > fade * 3:
        a_end = len(_extract_dummy_count(tmp_root, "a"))
        b_end = a_end + len(_extract_dummy_count(tmp_root, "b"))
        for i in range(fade):
            idx = a_end - fade + i
            frames[idx] = _blend(frames[idx], frames[min(len(frames) - 1, a_end + i)], (i + 1) / (fade + 1))
        for i in range(fade):
            idx = b_end - fade + i
            frames[idx] = _blend(frames[idx], frames[min(len(frames) - 1, b_end + i)], (i + 1) / (fade + 1))
    last_card = frames[-1]
    eye = frames[0]
    type_n = int(4.35 * FPS)
    type_frames = [_type_frame(last_card, i / FPS, profile_id) for i in range(type_n)]
    loop_n = int(0.55 * FPS)
    loop_frames = [
        _iris(type_frames[-1], eye, (i + 1) / loop_n, w, h) for i in range(loop_n)
    ]
    all_frames = frames + type_frames + loop_frames
    for i, im in enumerate(all_frames):
        im.save(os.path.join(work, f"f{i:04d}.jpg"), quality=92)
    silent = os.path.join(OUT, f"jan06-cinematic-v2-{profile_id}.mp4")
    _write_video(work, silent)
    info = inspect_video(silent)
    return {
        "video": silent,
        "duration_s": round(len(all_frames) / FPS, 3),
        "frames": len(all_frames),
        "inspect": {
            "width": info.get("width"),
            "height": info.get("height"),
            "duration_s": info.get("duration_s"),
            "has_audio": info.get("has_audio"),
            "video_codec": info.get("video_codec"),
        },
    }


def _extract_dummy_count(tmp_root: str, prefix: str) -> List[str]:
    folder = os.path.join(tmp_root, prefix)
    return sorted(name for name in os.listdir(folder) if name.endswith(".jpg"))


def build_v2() -> Dict[str, Any]:
    if not os.path.isfile(ORIGINAL_VERTICAL) or not os.path.isfile(ORIGINAL_FEED):
        raise FileNotFoundError("original_jan6_cut_missing")
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(SEE, exist_ok=True)
    vertical = _assemble_profile("vertical")
    feed = _assemble_profile("feed")
    sfx = write_original_sfx(os.path.join(OUT, "jan06-cinematic-v2-sfx.wav"), vertical["duration_s"])
    sounded = os.path.join(OUT, "jan06-cinematic-v2-vertical-sound.mp4")
    mix_audio(vertical["video"], sfx, sounded)
    thumbs = {}
    for key, src, at in (
        ("v2-open", vertical["video"], 0.10),
        ("v2-galaxy", vertical["video"], 1.85),
        ("v2-cards", vertical["video"], 4.40),
        ("v2-type", vertical["video"], 8.60),
        ("v2-loop", vertical["video"], max(0.2, vertical["duration_s"] - 0.18)),
        ("v2-feed-type", feed["video"], 8.60),
    ):
        dest = os.path.join(SEE, f"jan06-cinematic-{key}.jpg")
        extract_frame(src, dest, at_s=at)
        thumbs[key] = dest
    mobile = os.path.join(SEE, "jan06-cinematic-v2-type-mobile.jpg")
    mobile_preview(Image.open(thumbs["v2-type"]), mobile)
    report = {
        "ok": True,
        "label": "EXPERIMENTAL V2 RECUT — NOT FOR PUBLISH",
        "paid_generation": False,
        "original_cut_preserved": True,
        "original_vertical": ORIGINAL_VERTICAL,
        "original_feed": ORIGINAL_FEED,
        "vertical": vertical,
        "feed": feed,
        "sound_optional": sounded,
        "sfx": sfx,
        "thumbs": thumbs,
        "mobile": mobile,
        "edit_notes": [
            "Opening held briefly, then punch-in to the galaxy eye.",
            "Shot B wide opening skipped to reduce character-framing jump.",
            "Type stays on the living card world. No cosmic flyer plate.",
            "Ending irises back toward the opening eye.",
            "Silent cut remains complete. Optional original SFX is separate.",
        ],
        "built_at": datetime.now(CHICAGO).isoformat(),
    }
    with open(os.path.join(OUT, "jan06-cinematic-v2-report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    return report


if __name__ == "__main__":
    print(json.dumps(build_v2(), indent=2))
