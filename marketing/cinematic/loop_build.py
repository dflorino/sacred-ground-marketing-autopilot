"""Local cinematic loop assembly. Existing frames only. No paid generation."""

from __future__ import annotations

import os
import shutil
from typing import Any, Callable, Dict, List, Optional

import numpy as np
from PIL import Image

from .ffmpeg_runtime import run_ffmpeg
from .jan6_v2 import FPS
from .profiles import profile
from .render import encode_frames_to_mp4, extract_frame
from .validate import inspect_video

TypeFn = Callable[[Image.Image, str, float], Image.Image]


def extract_all(src: str, dest_dir: str) -> List[str]:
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


def crystal_bloom(im: Image.Image, amount: float) -> Image.Image:
    if amount <= 0:
        return im
    arr = np.asarray(im.convert("RGB")).astype(np.float32)
    lift = np.array([214.0, 232.0, 255.0], dtype=np.float32)
    mix = min(0.34, 0.34 * amount)
    out = arr * (1.0 - mix) + lift * mix
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB")


def assemble_loop(
    *,
    profile_id: str,
    picture: List[Image.Image],
    type_frame: TypeFn,
    dest: str,
    work: str,
    bloom_return: bool = False,
    type_in_s: float = 0.40,
    read_s: float = 2.60,
    type_out_s: float = 0.45,
    open_hold_s: float = 0.30,
) -> Dict[str, Any]:
    spec = profile(profile_id)
    if os.path.isdir(work):
        shutil.rmtree(work)
    os.makedirs(work, exist_ok=True)
    if len(picture) < 2:
        raise RuntimeError("loop_picture_too_short")
    hold_src = picture[-1]
    opening = picture[0]
    frames: List[Image.Image] = []
    for im in picture:
        frames.append(type_frame(im, profile_id, 0.0))
    fade_in = max(1, int(type_in_s * FPS))
    read_n = max(1, int(read_s * FPS))
    fade_out = max(1, int(type_out_s * FPS))
    for i in range(fade_in):
        frames.append(type_frame(hold_src, profile_id, (i + 1) / float(fade_in)))
    for _ in range(read_n):
        frames.append(type_frame(hold_src, profile_id, 1.0))
    for i in range(fade_out):
        frames.append(type_frame(hold_src, profile_id, 1.0 - ((i + 1) / float(fade_out))))
    bloom_n = max(1, int(0.40 * FPS)) if bloom_return else 0
    reverse = list(reversed(picture[:-1]))
    for i, im in enumerate(reverse):
        shown = im
        if bloom_return and i < bloom_n:
            shown = crystal_bloom(im, 1.0 - (i / float(bloom_n)))
        frames.append(type_frame(shown, profile_id, 0.0))
    hold_n = max(1, int(open_hold_s * FPS))
    for _ in range(hold_n):
        frames.append(type_frame(opening, profile_id, 0.0))
    for i, im in enumerate(frames):
        im.save(os.path.join(work, f"f{i:04d}.jpg"), quality=93)
    encode_frames_to_mp4(
        os.path.join(work, "f%04d.jpg"),
        dest,
        fps=FPS,
        width=int(spec["width"]),
        height=int(spec["height"]),
    )
    info = inspect_video(dest)
    first = np.asarray(frames[0].convert("RGB"), dtype=np.float32)
    last = np.asarray(frames[-1].convert("RGB"), dtype=np.float32)
    mae = float(np.mean(np.abs(first - last)))
    return {
        "video": dest,
        "frames": len(frames),
        "raw_first_last_mae": round(mae, 4),
        "inspect": {
            "width": info.get("width"),
            "height": info.get("height"),
            "duration_s": info.get("duration_s"),
            "has_audio": info.get("has_audio"),
            "instagram_feed_safe": info.get("instagram_feed_safe"),
        },
    }


def three_cycle_joins(src: str, dest_dir: str, duration_s: float) -> Dict[str, Any]:
    """Sample the join between consecutive cycles without starting playback."""
    os.makedirs(dest_dir, exist_ok=True)
    concat = os.path.join(dest_dir, "three-cycles.mp4")
    listing = os.path.join(dest_dir, "concat.txt")
    with open(listing, "w", encoding="utf-8") as fh:
        for _ in range(3):
            fh.write(f"file '{os.path.abspath(src)}'\n")
    run_ffmpeg(
        ["-f", "concat", "-safe", "0", "-i", listing, "-c", "copy", concat],
        timeout=120,
    )
    samples = {}
    for cycle in (1, 2):
        at = duration_s * cycle
        before = os.path.join(dest_dir, f"join-{cycle}-before.jpg")
        after = os.path.join(dest_dir, f"join-{cycle}-after.jpg")
        extract_frame(concat, before, at_s=max(0.04, at - 0.04))
        extract_frame(concat, after, at_s=at + 0.04)
        a = np.asarray(Image.open(before).convert("RGB"), dtype=np.float32)
        b = np.asarray(Image.open(after).convert("RGB"), dtype=np.float32)
        samples[f"cycle_{cycle}"] = {
            "before": before,
            "after": after,
            "mae": round(float(np.mean(np.abs(a - b))), 3),
        }
    return {"concat": concat, "joins": samples}


def frame_mae(path_a: str, path_b: str) -> float:
    a = np.asarray(Image.open(path_a).convert("RGB"), dtype=np.float32)
    b = np.asarray(Image.open(path_b).convert("RGB"), dtype=np.float32)
    if a.shape != b.shape:
        return 999.0
    return round(float(np.mean(np.abs(a - b))), 3)
