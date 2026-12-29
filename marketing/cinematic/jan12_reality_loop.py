"""January 12 Reality Has Other Plans looping review cut. Existing locked film only.

The scheduled January 12 files stay untouched. This writes a separately
versioned review cut. No paid generation. No reverse of the take. No dissolve
of the whole frame.

Return: the spilled coffee draws back into the cup, the loose cards return to
the hand, a winter flurry covers the pose change, and the final frame is the
opening street.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
from typing import Dict, List

import cv2
import numpy as np

from marketing.paths import ROOT

from .loop_build import frame_mae, three_cycle_joins
from .render import extract_frame
from .validate import inspect_video

FPS = 24
OUT = os.path.join(ROOT, "assets/_look/january-2027/cinematic-jan7-reality-other-plans")
SEE = os.path.join(ROOT, "assets/_look/january-2027/SEE-THESE/cinematic-jan7-reality-other-plans")
LOCKED = {
    "vertical": os.path.join(OUT, "jan12-reality-vertical.mp4"),
    "feed": os.path.join(OUT, "jan12-reality-feed.mp4"),
}
LOCKED_SHA = {
    "vertical": "8aa42de22e3638f9ab8eb06ecfcf7d299a18fc6da8348dd062d1b65f783f0695",
    "feed": "b91c600947a38346e032dd9a1d6f030a24d211c569c56ae603dd633bde9065af",
}
STEM = "jan12-reality-loop-v2"


def sha(path: str) -> str:
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def smooth(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return x * x * (3.0 - 2.0 * x)


def read_frames(path: str) -> List[np.ndarray]:
    cap = cv2.VideoCapture(path)
    frames = []
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frames.append(frame)
    cap.release()
    if len(frames) < 8:
        raise RuntimeError(f"too_few_frames:{path}")
    return frames


def spill_mask(frame: np.ndarray) -> np.ndarray:
    h, w = frame.shape[:2]
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    # Coffee brown on the table.
    brown = cv2.inRange(hsv, (5, 40, 30), (30, 200, 170))
    region = np.zeros((h, w), np.uint8)
    region[int(h * 0.62) :, int(w * 0.28) : int(w * 0.92)] = 255
    mask = cv2.bitwise_and(brown, region)
    mask = cv2.medianBlur(mask, 7)
    mask = cv2.dilate(mask, np.ones((5, 5), np.uint8), iterations=1)
    return mask


def table_mask(h: int, w: int) -> np.ndarray:
    mask = np.zeros((h, w), np.float32)
    mask[int(h * 0.68) :, :] = 1.0
    mask = cv2.GaussianBlur(mask, (0, 0), 10)
    return mask


def snow_layer(h: int, w: int, amount: float, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    layer = np.zeros((h, w), np.float32)
    count = int(420 + 2200 * amount)
    ys = rng.integers(0, h, size=count)
    xs = rng.integers(0, w, size=count)
    sizes = rng.integers(1, 5, size=count)
    drift = int(18 * amount)
    for y, x, s in zip(ys, xs, sizes):
        yy = int(np.clip(y + drift, 0, h - 1))
        layer[max(0, yy - s) : min(h, yy + s + 1), max(0, x - s) : min(w, x + s + 1)] = 1.0
    layer = cv2.GaussianBlur(layer, (0, 0), 0.7)
    return np.clip(layer * (0.45 + 0.55 * amount), 0, 1)


def restore_table(current: np.ndarray, opening: np.ndarray, amount: float) -> np.ndarray:
    """Draw the spill back into the cup, then restore the opening table."""
    h, w = current.shape[:2]
    table = table_mask(h, w)
    spill = spill_mask(current).astype(np.float32) / 255.0
    # Spill shrinks toward the cup instead of fading through a ghost card.
    if amount < 0.55:
        t = amount / 0.55
        k = max(1, int(3 + 22 * t))
        shrunk = cv2.erode((spill * 255).astype(np.uint8), np.ones((k, k), np.uint8), iterations=1)
        keep = (shrunk.astype(np.float32) / 255.0)[..., None]
        filled = current.astype(np.float32) * keep + opening.astype(np.float32) * (1.0 - keep)
        # Only the table changes in this beat.
        mix = table[..., None]
        out = current.astype(np.float32) * (1.0 - mix) + filled * mix
        return np.clip(out, 0, 255).astype(np.uint8)
    t = smooth((amount - 0.55) / 0.45)
    mix = (table * t)[..., None]
    out = current.astype(np.float32) * (1.0 - mix) + opening.astype(np.float32) * mix
    return np.clip(out, 0, 255).astype(np.uint8)


def flurry_to_open(current: np.ndarray, opening: np.ndarray, amount: float, seed: int) -> np.ndarray:
    """A real flurry covers the pose change. The street stays visible under the snow."""
    h, w = current.shape[:2]
    if amount < 0.50:
        t = amount / 0.50
        snow = snow_layer(h, w, t, seed)
        dens = cv2.GaussianBlur(snow, (0, 0), 3.2)
        # Flakes thicken. The street never becomes a milk sheet.
        mix = np.clip(dens * (0.35 + 0.65 * t), 0, 0.92)
        if t > 0.72:
            pose = (t - 0.72) / 0.28
            base = current.astype(np.float32) * (1.0 - pose) + opening.astype(np.float32) * pose
        else:
            base = current.astype(np.float32)
        flakes = snow[..., None]
        out = base * (1.0 - mix[..., None]) + 248.0 * mix[..., None]
        out = np.clip(out * (1.0 - 0.55 * flakes) + 255.0 * flakes, 0, 255)
        return out.astype(np.uint8)
    t = (amount - 0.50) / 0.50
    snow = snow_layer(h, w, 1.0 - t, seed)
    dens = cv2.GaussianBlur(snow, (0, 0), 3.2)
    mix = np.clip(dens * (1.0 - t) * 0.92, 0, 0.92)
    flakes = snow[..., None]
    base = opening.astype(np.float32)
    cleared = base * (1.0 - mix[..., None]) + 248.0 * mix[..., None]
    cleared = np.clip(cleared * (1.0 - 0.55 * flakes) + 255.0 * flakes, 0, 255)
    return cleared.astype(np.uint8)


def encode(frames: List[np.ndarray], dest: str) -> None:
    h, w = frames[0].shape[:2]
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    work = dest + ".frames"
    if os.path.isdir(work):
        shutil.rmtree(work)
    os.makedirs(work, exist_ok=True)
    for i, frame in enumerate(frames):
        cv2.imwrite(os.path.join(work, f"f{i:04d}.jpg"), frame, [cv2.IMWRITE_JPEG_QUALITY, 93])
    from .render import encode_frames_to_mp4

    encode_frames_to_mp4(os.path.join(work, "f%04d.jpg"), dest, fps=FPS, width=w, height=h)
    shutil.rmtree(work)


def build_profile(profile_id: str) -> Dict:
    src = LOCKED[profile_id]
    if sha(src) != LOCKED_SHA[profile_id]:
        raise SystemExit(f"January 12 locked {profile_id} hash changed. Stop.")
    frames = read_frames(src)
    opening = frames[0]
    ending = frames[-1]
    table_n = int(1.10 * FPS)
    flurry_n = int(0.90 * FPS)
    hold_n = int(0.30 * FPS)
    out_frames = list(frames)
    current = ending.copy()
    for i in range(table_n):
        amount = smooth((i + 1) / float(table_n))
        current = restore_table(ending, opening, amount)
        out_frames.append(current)
    start = current
    for i in range(flurry_n):
        amount = smooth((i + 1) / float(flurry_n))
        out_frames.append(flurry_to_open(start, opening, amount, seed=1200 + i))
    for _ in range(hold_n):
        out_frames.append(opening.copy())
    dest = os.path.join(OUT, f"{STEM}-{profile_id}.mp4")
    encode(out_frames, dest)
    shutil.copy2(dest, os.path.join(SEE, os.path.basename(dest)))
    info = inspect_video(dest)
    open_path = os.path.join(SEE, f"{STEM}-{profile_id}-open.jpg")
    mid_path = os.path.join(SEE, f"{STEM}-{profile_id}-return.jpg")
    end_path = os.path.join(SEE, f"{STEM}-{profile_id}-end.jpg")
    extract_frame(dest, open_path, at_s=0.04)
    extract_frame(dest, mid_path, at_s=float(info["duration_s"]) - 1.10)
    extract_frame(dest, end_path, at_s=max(0.05, float(info["duration_s"]) - 0.05))
    joins = three_cycle_joins(dest, os.path.join(OUT, f"{STEM}-{profile_id}-joins"), float(info["duration_s"]))
    return {
        "path": os.path.relpath(dest, ROOT),
        "sha256": sha(dest),
        "width": info["width"],
        "height": info["height"],
        "duration_s": info["duration_s"],
        "has_audio": info["has_audio"],
        "open_end_mae": frame_mae(open_path, end_path),
        "joins": joins["joins"],
        "locked_source_sha256": LOCKED_SHA[profile_id],
    }


def build() -> Dict:
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(SEE, exist_ok=True)
    report = {
        "campaign": "2027-01-12",
        "cut": "loop-v2",
        "status": "created_awaiting_review",
        "scheduled_files_unchanged": True,
        "paid_generation_usd": 0,
        "method": "local return of the locked January 12 cut",
        "outputs": {profile_id: build_profile(profile_id) for profile_id in ("vertical", "feed")},
    }
    path = os.path.join(OUT, f"{STEM}-build-report.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    return report


if __name__ == "__main__":
    print(json.dumps(build(), indent=2))
