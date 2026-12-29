"""January 4 Invisible Touch looping review cut. Existing locked footage only.

The Founder-locked scheduled files stay untouched. This writes a separately
versioned review cut. No paid generation. No reverse of the take. No dissolve
between two unrelated pictures.

Return: the gold recedes, the rings ease back to the opening water, and the
final frame is the opening frame.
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

FPS = 30
OUT = os.path.join(ROOT, "assets/_look/january-2027/cinematic-jan4-invisible-touch")
SEE = os.path.join(ROOT, "assets/_look/january-2027/SEE-THESE/cinematic-jan4-invisible-touch")
LOCKED = {
    "vertical": os.path.join(SEE, "jan4-invisible-touch-locked-vertical.mp4"),
    "feed": os.path.join(SEE, "jan4-invisible-touch-locked-feed.mp4"),
}
LOCKED_SHA = {
    "vertical": "03aa971a58e96743e64d0378539901d6ee13eb84201dee123f5e6a0c10a21f54",
    "feed": "4a79472c04f3395df181544e8c704a79f4f097b67d649d976735535c122c03aa",
}
STEM = "jan4-invisible-touch-loop-v2"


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


def ripple_center(frame: np.ndarray) -> tuple[float, float]:
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (0, 0), 7)
    # Ignore the logo corner and the darkest edges.
    mask = np.zeros_like(blur)
    h, w = blur.shape
    mask[int(h * 0.28) : int(h * 0.82), int(w * 0.12) : int(w * 0.88)] = 255
    masked = np.where(mask > 0, blur, 0)
    _, _, _, max_loc = cv2.minMaxLoc(masked)
    return float(max_loc[0]), float(max_loc[1])


def logo_mask(h: int, w: int) -> np.ndarray:
    mask = np.zeros((h, w), np.float32)
    lw = int(w * 0.16)
    mask[h - lw - 28 : h, 0 : lw + 28] = 1.0
    mask = cv2.GaussianBlur(mask, (0, 0), 6)
    return mask


def radial_field(h: int, w: int, cx: float, cy: float) -> np.ndarray:
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dist = np.hypot(xx - cx, yy - cy)
    peak = float(np.hypot(max(cx, w - cx), max(cy, h - cy)))
    return np.clip(dist / max(peak, 1.0), 0, 1)


def push_rings(frame: np.ndarray, cx: float, cy: float, pixels: float) -> np.ndarray:
    """Keep the rings traveling outward so the return does not freeze."""
    h, w = frame.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dx = xx - cx
    dy = yy - cy
    dist = np.hypot(dx, dy)
    scale = np.ones_like(dist)
    moving = dist > 1.0
    scale[moving] = (dist[moving] - pixels) / dist[moving]
    map_x = cx + dx * scale
    map_y = cy + dy * scale
    return cv2.remap(frame, map_x, map_y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def settle(ending: np.ndarray, opening: np.ndarray, amount: float) -> np.ndarray:
    """Light recedes, then the opening water returns under that light.

    The picture stays the same water surface. Gold lights the rings. It never
    becomes a flat gold card. Opening rings rise from the drop while the light
    is still on the water. This is not a reverse of the take.
    """
    h, w = ending.shape[:2]
    cx, cy = ripple_center(opening)
    field = radial_field(h, w, cx, cy)
    open_f = opening.astype(np.float32)
    gold = np.array([36.0, 150.0, 220.0], dtype=np.float32)  # BGR warm gold
    travel = 12.0 * min(1.0, amount / 0.62)
    moving = push_rings(ending, cx, cy, travel).astype(np.float32)
    if amount <= 0.40:
        t = amount / 0.40
        cool = 1.0 - 0.18 * t
        dim = 1.0 - 0.16 * t * field
        out = moving * cool * dim[..., None]
    elif amount <= 0.68:
        t = (amount - 0.40) / 0.28
        # Peak light: gold stays on the water. Rings remain readable.
        peak = np.clip((t - field * 0.22) / 0.78, 0, 1) * 0.38
        lit = moving * (1.0 - peak[..., None]) + (moving * 0.55 + gold * 0.45) * peak[..., None]
        # Hold the traveling rings, then let the opening water return quickly
        # under the remaining gold so two ring patterns do not sit together.
        rise = np.clip((t - 0.70) / 0.12, 0, 1)
        out = lit * (1.0 - rise[..., None]) + open_f * rise[..., None]
    else:
        t = (amount - 0.68) / 0.32
        remain = (1.0 - t) * 0.22
        lit_open = open_f * (1.0 - remain) + (open_f * 0.62 + gold * 0.38) * remain
        out = lit_open
    # The circular sun stays on for the whole cut.
    keep = logo_mask(h, w)[..., None]
    out = out * (1.0 - keep) + open_f * keep
    return np.clip(out, 0, 255).astype(np.uint8)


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
        raise SystemExit(f"January 4 locked {profile_id} hash changed. Stop.")
    frames = read_frames(src)
    opening = frames[0]
    ending = frames[-1]
    settle_n = int(1.40 * FPS)
    hold_n = int(0.30 * FPS)
    out_frames = list(frames)
    for i in range(settle_n):
        amount = smooth((i + 1) / float(settle_n))
        out_frames.append(settle(ending, opening, amount))
    for _ in range(hold_n):
        out_frames.append(opening.copy())
    dest = os.path.join(OUT, f"{STEM}-{profile_id}.mp4")
    encode(out_frames, dest)
    shutil.copy2(dest, os.path.join(SEE, os.path.basename(dest)))
    info = inspect_video(dest)
    open_path = os.path.join(SEE, f"{STEM}-{profile_id}-open.jpg")
    end_path = os.path.join(SEE, f"{STEM}-{profile_id}-end.jpg")
    mid_path = os.path.join(SEE, f"{STEM}-{profile_id}-return.jpg")
    extract_frame(dest, open_path, at_s=0.04)
    extract_frame(dest, mid_path, at_s=float(info["duration_s"]) - 0.90)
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
        "campaign": "2027-01-04",
        "cut": "loop-v2",
        "status": "created_awaiting_review",
        "scheduled_files_unchanged": True,
        "paid_generation_usd": 0,
        "method": "local return of the locked white-type cut",
        "outputs": {profile_id: build_profile(profile_id) for profile_id in ("vertical", "feed")},
    }
    path = os.path.join(OUT, f"{STEM}-build-report.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    return report


if __name__ == "__main__":
    print(json.dumps(build(), indent=2))
