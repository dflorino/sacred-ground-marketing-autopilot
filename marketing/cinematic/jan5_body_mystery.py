"""January 5 THE BODY. THE MYSTERY. Local finish from the one approved take.

No paid generation. Silent. Typography is local and leaves before the return.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
from typing import Dict, List, Sequence, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from marketing.paths import ROOT

from .compose import paste_logo
from .ffmpeg_runtime import run_ffmpeg
from .jan6_v2 import FPS, LOGO
from .loop_build import frame_mae, three_cycle_joins
from .render import encode_frames_to_mp4, extract_frame
from .validate import inspect_video

OUT = os.path.join(ROOT, "assets/_look/january-2027/cinematic-jan5-body-mystery")
SEE = os.path.join(ROOT, "assets/_look/january-2027/SEE-THESE/cinematic-jan5-body-mystery")
SRC = os.path.join(OUT, "jan5-body-mystery-source.mp4")
SOURCE_SHA = "71a8372c9a038d77606458ef616e06e8627547d62eab8d160daf4aa29a74bd31"
AVENIR = "/System/Library/Fonts/Avenir Next.ttc"
OPTIMA = "/System/Library/Fonts/Optima.ttc"
GOLD = (255, 198, 63, 255)
HOLD_AT_S = 3.20
OPEN_HOLD_S = 0.25
TYPE_IN_S = 0.25
TYPE_READ_S = 1.00
TYPE_OUT_S = 0.30
SETTLE_S = 0.50
END_HOLD_S = 0.40
VERTICAL = "jan5-body-mystery-review-vertical.mp4"
FEED = "jan5-body-mystery-review-feed.mp4"
LOCKED_VERTICAL = "jan5-body-mystery-locked-vertical.mp4"
LOCKED_FEED = "jan5-body-mystery-locked-feed.mp4"

HEADLINE = ("THE BODY.", "THE MYSTERY.")
AMBER = "Therapeutic Massage with Amber"
AMBER_TIME = "12–5 PM"
ROBERT = "Keeper of the Cards: Robert"
ROBERT_TIME = "3–8 PM"
SHOP = "SACRED GROUND"
CONTACT = "shopsacredground.com  ·  847-749-3922"


def _sha256(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _smooth(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return x * x * (3.0 - 2.0 * x)


def _font(path: str, size: int, index: int = 0) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size, index=index)


def _draw_centered(
    overlay: Image.Image,
    text: str,
    y: int,
    font: ImageFont.FreeTypeFont,
    opacity: float,
) -> Tuple[int, int, int, int]:
    if opacity <= 0:
        return (0, 0, 0, 0)
    layer = Image.new("RGBA", overlay.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    box = font.getbbox(text)
    x = (overlay.size[0] - (box[2] - box[0])) // 2
    draw.text((x, y), text, font=font, fill=(GOLD[0], GOLD[1], GOLD[2], int(255 * opacity)))
    overlay.alpha_composite(layer)
    return (x, y, x + (box[2] - box[0]), y + (box[3] - box[1]))


def _bbox(im: Image.Image, thr: int = 42) -> Tuple[int, int, int, int]:
    arr = np.asarray(im.convert("RGB"))
    mask = arr.max(axis=2) > thr
    ys, xs = np.where(mask)
    if len(xs) == 0:
        return (0, 0, im.size[0] - 1, im.size[1] - 1)
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())


def _match_stone(src: Image.Image, target: Image.Image) -> Image.Image:
    sx0, sy0, sx1, sy1 = _bbox(src)
    tx0, ty0, tx1, ty1 = _bbox(target)
    sw = max(1, sx1 - sx0)
    sh = max(1, sy1 - sy0)
    tw = max(1, tx1 - tx0)
    th = max(1, ty1 - ty0)
    scale = ((tw / sw) + (th / sh)) / 2.0
    scx = (sx0 + sx1) / 2.0
    scy = (sy0 + sy1) / 2.0
    tcx = (tx0 + tx1) / 2.0
    tcy = (ty0 + ty1) / 2.0
    nw = max(1, int(round(src.size[0] * scale)))
    nh = max(1, int(round(src.size[1] * scale)))
    scaled = src.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", src.size, (0, 0, 0))
    px = int(round(tcx - scx * scale))
    py = int(round(tcy - scy * scale))
    canvas.paste(scaled, (px, py))
    return canvas


def _amber_bloom(im: Image.Image, amount: float) -> Image.Image:
    if amount <= 0:
        return im
    arr = np.asarray(im.convert("RGB")).astype(np.float32)
    lift = np.array([255.0, 198.0, 63.0], dtype=np.float32)
    mix = min(0.42, 0.42 * amount)
    out = arr * (1.0 - mix) + np.maximum(arr, lift) * mix
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB")


def _resolve(start: Image.Image, opening: Image.Image, t: float) -> Image.Image:
    eased = _smooth(t)
    mixed = Image.blend(start, opening, eased)
    bloom = np.sin(eased * np.pi)
    return _amber_bloom(mixed, float(bloom))


def _fit_vertical(src: Image.Image) -> Image.Image:
    return src.convert("RGB").resize((1080, 1920), Image.Resampling.LANCZOS)


def _fit_feed(vertical: Image.Image) -> Image.Image:
    """Compose 4:5 so the Ace stays whole and both type bands stay clear."""
    scale = 0.676
    nw = max(1, int(round(vertical.size[0] * scale)))
    nh = max(1, int(round(vertical.size[1] * scale)))
    scaled = vertical.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (1080, 1350), (0, 0, 0))
    x = (1080 - nw) // 2
    # Card top on the 1080 master is about 336. Place that top near y=168.
    y = 168 - int(round(336 * scale))
    canvas.paste(scaled, (x, y))
    return canvas


def apply_type(picture: Image.Image, profile_id: str, opacity: float) -> Image.Image:
    canvas = picture.convert("RGBA")
    if opacity <= 0:
        return canvas.convert("RGB")
    overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    if profile_id == "feed":
        head_y, head_gap, head_size = 28, 52, 46
        amber_y, time_gap, name_size, time_size = 1008, 34, 30, 22
        robert_y = 1078
        shop_y, shop_size = 1168, 26
        contact_y, contact_size = 1226, 20
    else:
        head_y, head_gap, head_size = 78, 70, 58
        amber_y, time_gap, name_size, time_size = 1552, 40, 38, 26
        robert_y = 1636
        shop_y, shop_size = 1718, 30
        contact_y, contact_size = 1764, 22
    bold = _font(AVENIR, head_size, 0)
    name = _font(AVENIR, name_size, 0)
    time = _font(AVENIR, time_size, 5)
    shop = _font(OPTIMA, shop_size, 0)
    contact = _font(AVENIR, contact_size, 5)
    _draw_centered(overlay, HEADLINE[0], head_y, bold, opacity)
    _draw_centered(overlay, HEADLINE[1], head_y + head_gap, bold, opacity)
    _draw_centered(overlay, AMBER, amber_y, name, opacity)
    _draw_centered(overlay, AMBER_TIME, amber_y + time_gap, time, opacity)
    _draw_centered(overlay, ROBERT, robert_y, name, opacity)
    _draw_centered(overlay, ROBERT_TIME, robert_y + time_gap, time, opacity)
    _draw_centered(overlay, SHOP, shop_y, shop, opacity)
    _draw_centered(overlay, CONTACT, contact_y, contact, opacity)
    canvas = Image.alpha_composite(canvas, overlay)
    faded = paste_logo(canvas, LOGO, opacity=0.85 * opacity)
    return faded.convert("RGB")


def _extract_source() -> List[Image.Image]:
    raw_dir = os.path.join(OUT, "frames-src")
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
    return [Image.open(os.path.join(raw_dir, name)).convert("RGB") for name in names]


def _hold_index(frames: Sequence[Image.Image]) -> int:
    target = int(round(HOLD_AT_S * FPS))
    return max(1, min(len(frames) - 2, target))


def _picture_timeline(frames: Sequence[Image.Image]) -> List[Image.Image]:
    opening = frames[0]
    hold_i = _hold_index(frames)
    hold = frames[hold_i]
    timeline: List[Image.Image] = []
    timeline.extend([opening] * max(1, int(round(OPEN_HOLD_S * FPS))))
    timeline.extend(frames[: hold_i + 1])
    # Hold the Ace only for a short readable beat after the words land.
    # The card starts turning back as the words leave, so the cut does not stall.
    still_frames = max(1, int(round((TYPE_IN_S + TYPE_READ_S) * FPS)))
    timeline.extend([hold] * still_frames)
    timeline.extend(frames[hold_i + 1 :])
    matched = _match_stone(frames[-1], opening)
    settle_n = max(2, int(round(SETTLE_S * FPS)))
    for i in range(settle_n):
        timeline.append(_resolve(matched, opening, (i + 1) / float(settle_n)))
    timeline.extend([opening] * max(1, int(round(END_HOLD_S * FPS))))
    return timeline


def _type_opacity(index: int, hold_start: int, hold_count: int) -> float:
    if index < hold_start or index >= hold_start + hold_count:
        return 0.0
    local = index - hold_start
    fade_in = max(1, int(round(TYPE_IN_S * FPS)))
    fade_out = max(1, int(round(TYPE_OUT_S * FPS)))
    if local < fade_in:
        return _smooth((local + 1) / float(fade_in))
    if local >= hold_count - fade_out:
        return _smooth((hold_count - local) / float(fade_out))
    return 1.0


def _render_profile(pictures: Sequence[Image.Image], profile_id: str, hold_start: int, hold_count: int) -> str:
    work = os.path.join(OUT, f"frames-review-{profile_id}")
    if os.path.isdir(work):
        shutil.rmtree(work)
    os.makedirs(work, exist_ok=True)
    height = 1920 if profile_id == "vertical" else 1350
    for i, picture in enumerate(pictures):
        framed = _fit_vertical(picture) if profile_id == "vertical" else _fit_feed(_fit_vertical(picture))
        opacity = _type_opacity(i, hold_start, hold_count)
        apply_type(framed, profile_id, opacity).save(os.path.join(work, f"f{i:04d}.jpg"), quality=93)
    dest = os.path.join(OUT, VERTICAL if profile_id == "vertical" else FEED)
    encode_frames_to_mp4(os.path.join(work, "f%04d.jpg"), dest, fps=FPS, width=1080, height=height)
    shutil.copy2(dest, os.path.join(SEE, os.path.basename(dest)))
    return dest


def _write_watch() -> str:
    path = os.path.join(SEE, "WATCH.html")
    html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Watch January 5 — The Body. The Mystery.</title>
  <style>
    html, body { margin: 0; min-height: 100%; background: #120e0c; color: #f4e8ce; font-family: "Avenir Next", sans-serif; }
    main { max-width: 760px; margin: 0 auto; padding: 22px 18px 48px; }
    h1 { font-size: 26px; margin: 0 0 8px; }
    h2 { font-size: 20px; margin: 28px 0 8px; }
    p { margin: 0 0 16px; color: #e8c470; }
    button { display: block; width: 100%; padding: 18px; font: 700 28px "Avenir Next", sans-serif; color: #120e0c; background: #FFC63F; border: 0; cursor: pointer; }
    video { display: block; width: auto; height: min(68vh, 740px); max-width: 100%; margin: 14px auto 0; background: #000; }
    .feed video { height: min(58vh, 620px); }
  </style>
</head>
<body>
  <main>
    <h1>January 5 — The Body. The Mystery.</h1>
    <p>Press Play. Nothing starts until you do. These cuts are for review. They are not scheduled and not published.</p>
    <h2>Vertical 9:16</h2>
    <button type="button" data-video="vertical">Play vertical</button>
    <video id="vertical" controls playsinline muted preload="none" poster="jan5-review-vertical-facts.jpg" src="jan5-body-mystery-review-vertical.mp4"></video>
    <div class="feed">
      <h2>Feed 4:5</h2>
      <button type="button" data-video="feed">Play feed</button>
      <video id="feed" controls playsinline muted preload="none" poster="jan5-review-feed-facts.jpg" src="jan5-body-mystery-review-feed.mp4"></video>
    </div>
  </main>
  <script>
    function holdStill(video, button, label) {
      video.pause();
      video.currentTime = 0;
      button.textContent = label;
    }
    document.querySelectorAll("button[data-video]").forEach(function (button) {
      var video = document.getElementById(button.getAttribute("data-video"));
      var label = button.textContent;
      holdStill(video, button, label);
      window.addEventListener("pageshow", function () { holdStill(video, button, label); });
      video.addEventListener("play", function () { button.textContent = "Pause"; });
      video.addEventListener("pause", function () { button.textContent = label; });
      video.addEventListener("ended", function () { button.textContent = label; });
      button.addEventListener("click", function () {
        if (video.paused) {
          if (video.ended || video.currentTime > 0) video.currentTime = 0;
          var started = video.play();
          if (started && started.catch) started.catch(function () { button.textContent = label; });
        } else {
          video.pause();
        }
      });
    });
  </script>
</body>
</html>
"""
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(html)
    return path


def locked_paths() -> tuple:
    return tuple(
        os.path.join(folder, name)
        for folder in (OUT, SEE)
        for name in (LOCKED_VERTICAL, LOCKED_FEED)
    )


def founder_locked() -> bool:
    return any(os.path.isfile(path) for path in locked_paths())


def build() -> Dict[str, object]:
    if founder_locked():
        raise SystemExit(
            "January 5 Body Mystery cut is Founder-locked. Do not rebuild. "
            "Locked files: jan5-body-mystery-locked-vertical.mp4 and "
            "jan5-body-mystery-locked-feed.mp4."
        )
    if not os.path.isfile(SRC):
        raise SystemExit("missing January 5 source take")
    actual = _sha256(SRC)
    if actual != SOURCE_SHA:
        raise SystemExit(f"source take changed: {actual}")
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(SEE, exist_ok=True)
    frames = _extract_source()
    pictures = _picture_timeline(frames)
    hold_count = max(1, int(round((TYPE_IN_S + TYPE_READ_S + TYPE_OUT_S) * FPS)))
    hold_start = int(round(OPEN_HOLD_S * FPS)) + _hold_index(frames) + 1
    built = {
        "vertical": _render_profile(pictures, "vertical", hold_start, hold_count),
        "feed": _render_profile(pictures, "feed", hold_start, hold_count),
    }
    report: Dict[str, object] = {"source_sha256": actual, "frames": len(pictures)}
    for profile_id, path in built.items():
        info = inspect_video(path)
        duration = float(info.get("duration_s") or 0)
        open_jpg = os.path.join(SEE, f"jan5-review-{profile_id}-open.jpg")
        facts_jpg = os.path.join(SEE, f"jan5-review-{profile_id}-facts.jpg")
        end_jpg = os.path.join(SEE, f"jan5-review-{profile_id}-end.jpg")
        extract_frame(path, open_jpg, at_s=0.05)
        facts_at = (
            OPEN_HOLD_S
            + HOLD_AT_S
            + TYPE_IN_S
            + (TYPE_READ_S * 0.55)
        )
        extract_frame(path, facts_jpg, at_s=min(duration - 0.2, facts_at))
        extract_frame(path, end_jpg, at_s=max(0.05, duration - 0.05))
        qa_dir = os.path.join(OUT, f"qa-{profile_id}")
        joins = three_cycle_joins(path, qa_dir, duration)
        report[profile_id] = {
            "path": path,
            "sha256": _sha256(path),
            "bytes": os.path.getsize(path),
            "width": info.get("width"),
            "height": info.get("height"),
            "duration_s": duration,
            "has_audio": info.get("has_audio"),
            "instagram_feed_safe": info.get("instagram_feed_safe"),
            "open_end_mae": frame_mae(open_jpg, end_jpg),
            "joins": joins["joins"],
        }
    report["watch"] = _write_watch()
    qa_path = os.path.join(OUT, "jan5-review-qa.json")
    with open(qa_path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
    return report


if __name__ == "__main__":
    print(json.dumps(build(), indent=2))
