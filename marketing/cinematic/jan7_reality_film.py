"""January 7 review film: the locked raw take with the day's offerings. Local work only."""
from __future__ import annotations

import hashlib
import json
import os
import shutil
from typing import Dict

import cv2
import numpy as np
from PIL import Image, ImageDraw

from marketing.paths import ROOT

from .campaign_files import load_campaign
from .jan9_spoon_film import (
    AVENIR, CONTACT, GOLD, IVORY, LOGO, OPTIMA, _center, _finish, _pack, apply_type, encoder, font, interp, smooth,
)
from .validate import inspect_video

CAMPAIGN = "2027-01-07"
OUT = os.path.join(ROOT, "assets/_look/january-2027/cinematic-jan7-reality-other-plans")
SEE = os.path.join(ROOT, "assets/_look/january-2027/SEE-THESE/cinematic-jan7-reality-other-plans")
RAW_SHA = "5b8ba91a4594846aa3a19b7c9cb8259d321d12932342448353264a24d2d30344"

HEADLINE = "TODAY AT SACRED GROUND"
DATE = "THURSDAY, JANUARY 7"
OFFERINGS = (
    ("ADIE", "Cards  ·  12–5"),
    ("SHERRY", "Tai Chi Gung  ·  12–1"),
    ("LORI", "Mediumship  ·  4:30–7"),
    ("RENEE", "Free Reiki  ·  5–8"),
)
FEED_TOP = 440
LAYOUT = {
    "vertical": dict(size=(1080, 1920), hs=52, lift=300, top=1330, date_s=32, name_s=44, gap=64, brand_s=40, contact_s=30),
    "feed": dict(size=(1080, 1350), hs=40, lift=60, top=910, date_s=26, name_s=36, gap=48, brand_s=34, contact_s=26),
}


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def offerings_layer(profile):
    c = LAYOUT[profile]
    w, h = c["size"]
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    y = c["top"]
    _center(d, w, HEADLINE, y, font(AVENIR, c["hs"], 0), GOLD)
    y += c["hs"] + 14
    _center(d, w, DATE, y, font(AVENIR, c["date_s"], 2), GOLD)
    y += c["date_s"] + 22
    fn, fr = font(AVENIR, c["name_s"], 0), font(AVENIR, c["name_s"], 5)
    for name, rest in OFFERINGS:
        sep = "  ·  "
        wn, ws, wr = d.textlength(name, font=fn), d.textlength(sep, font=fr), d.textlength(rest, font=fr)
        x = (w - (wn + ws + wr)) / 2
        d.text((x, y), name, font=fn, fill=GOLD + (255,))
        d.text((x + wn, y), sep + rest, font=fr, fill=IVORY + (255,))
        y += c["gap"]
    y += 10
    brand_y = y
    _center(d, w, "SACRED GROUND", y, font(OPTIMA, c["brand_s"], 0), GOLD)
    y += c["brand_s"] + 12
    _center(d, w, CONTACT, y, font(AVENIR, c["contact_s"], 5), IVORY)
    text, shade = _finish(layer, [(c["top"], h + 200, 0.82)])
    logo = Image.open(LOGO).convert("RGBA")
    lw = int(w * 0.10)
    logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.Resampling.LANCZOS)
    logo.putalpha(logo.split()[-1].point(lambda p: int(p * 0.88)))
    text.alpha_composite(logo, (int(w * 0.04), min(h - logo.height - 16, brand_y - 10)))
    return _pack(text, shade)


def lift(v, profile, amount):
    c = LAYOUT[profile]
    w, h = c["size"]
    start = 0 if profile == "vertical" else FEED_TOP
    y0 = start + int(round(c["lift"] * amount))
    src = v[y0:y0 + h]
    if src.shape[0] == h:
        return src
    out = np.empty((h, w, 3), np.uint8)
    out[:src.shape[0]] = src
    edge = cv2.GaussianBlur(src[-12:].astype(np.float32).mean(0, keepdims=True), (0, 0), 30)
    fade = np.linspace(1, 0.4, h - src.shape[0], dtype=np.float32)[:, None, None]
    out[src.shape[0]:] = np.clip(edge * fade, 0, 255).astype(np.uint8)
    return out


def read_raw():
    path = os.path.join(OUT, "jan7-reality-locked.mp4")
    if sha(path) != RAW_SHA:
        raise SystemExit("January 7 raw take does not match the locked hash.")
    cap = cv2.VideoCapture(path)
    frames = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        frames.append(f)
    return frames


def timeline(frames):
    """Original speed through the eruption, then gently slower so the offerings can be read."""
    out, pos, last = [], 0.0, len(frames) - 1
    while pos < last:
        i = int(pos)
        out.append(interp(frames[i], frames[i + 1], pos - i))
        pos += 1 - 0.6 * smooth((pos - 60) / 24)
    out.append(frames[last])
    return out


def build() -> Dict:
    record = load_campaign(CAMPAIGN)
    if record.get("publishing_authorized") or (record.get("review_film") or {}).get("status") == "approved_and_locked":
        raise SystemExit("January 7 film is locked.")
    frames = timeline(read_raw())
    n = len(frames)
    list_in, list_out = 84, n - 6
    paths = {p: os.path.join(OUT, f"jan7-reality-review-{p}.mp4") for p in LAYOUT}
    encs = {p: encoder(paths[p], *LAYOUT[p]["size"]) for p in LAYOUT}
    layers = {p: offerings_layer(p) for p in LAYOUT}
    for k, f in enumerate(frames):
        v = f[:, 4:1084]
        b = smooth((k - list_in) / 10) * (1 - smooth((k - (list_out - 10)) / 10))
        rise = smooth((k - (list_in - 8)) / 20) * (1 - smooth((k - (list_out - 20)) / 20))
        for p in LAYOUT:
            img = apply_type(lift(v, p, rise), layers[p], b)
            encs[p].stdin.write(np.ascontiguousarray(img).tobytes())
            for tag, at in (("open", 0), ("offerings", list_in + 40)):
                if k == at:
                    cv2.imwrite(os.path.join(SEE, f"jan7-film-{p}-{tag}.jpg"), img, [cv2.IMWRITE_JPEG_QUALITY, 90])
    outputs = {}
    for p, enc in encs.items():
        enc.stdin.close()
        if enc.wait() != 0:
            raise SystemExit("encode failed")
        shutil.copy2(paths[p], os.path.join(SEE, os.path.basename(paths[p])))
        info = inspect_video(paths[p])
        outputs[p] = {"path": os.path.relpath(paths[p], ROOT), "sha256": sha(paths[p]), "width": info["width"],
                      "height": info["height"], "duration_s": info["duration_s"], "has_audio": info["has_audio"],
                      "instagram_feed_safe": info["instagram_feed_safe"]}
    report = {"frames": n, "outputs": outputs}
    with open(os.path.join(OUT, "film-build-report.json"), "w") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    return report


if __name__ == "__main__":
    print(json.dumps(build(), indent=2))
