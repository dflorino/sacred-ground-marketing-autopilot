"""January 10 Endless Archive silent review film. Local assembly of the three takes."""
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

from .campaign_files import refuse_locked_rebuild
from .jan10_archive_stills import CAMPAIGN, OUT, SEE
from .jan10_archive_takes import TAKES_DIR
from .jan9_spoon_film import (
    AVENIR, CONTACT, GOLD, IVORY, LOGO, OPTIMA, _center, _finish, _pack, apply_type, encoder, font, smooth,
)
from .validate import inspect_video

W, H, FPS = 1088, 1920, 24
HEADLINE = ("AKASHIC RECORDS", "READING")
SUBHEAD = "with Janel · Today 1–5"
DATE = "TODAY AT SACRED GROUND · SUNDAY, JANUARY 10"
LAYOUT = {
    "vertical": dict(size=(1080, 1920), start=0, head_top=250, hs=86, ss=48, lift=260, top=1480,
                     date_s=34, name_s=70, sub_s=52, brand_s=46, contact_s=34),
    "feed": dict(size=(1080, 1350), start=160, head_top=50, hs=74, ss=42, lift=0, top=990,
                 date_s=30, name_s=60, sub_s=44, brand_s=36, contact_s=28),
}
FADE = 8


def read(name):
    cap = cv2.VideoCapture(os.path.join(TAKES_DIR, f"jan10-archive-{name}.mp4"))
    frames = []
    while True:
        ok, f = cap.read()
        if not ok:
            return frames
        frames.append(f)


def intro(profile):
    c = LAYOUT[profile]
    w, h = c["size"]
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    y = c["head_top"]
    for line in HEADLINE:
        _center(d, w, line, y, font(AVENIR, c["hs"], 0), GOLD)
        y += c["hs"] + 8
    y += 8
    _center(d, w, SUBHEAD, y, font(AVENIR, c["ss"], 2), IVORY)
    return _pack(*_finish(layer, [(c["head_top"], y + c["ss"] + 16, 0.72)]))


def outro(profile):
    c = LAYOUT[profile]
    w, h = c["size"]
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    y = c["top"]
    _center(d, w, DATE, y, font(AVENIR, c["date_s"], 0), GOLD)
    y += c["date_s"] + 24
    fn, fr = font(AVENIR, c["name_s"], 0), font(AVENIR, c["name_s"], 2)
    name, tail = "JANEL", " · Divine Insight · 1–5"
    wn, wr = d.textlength(name, font=fn), d.textlength(tail, font=fr)
    x = (w - (wn + wr)) / 2
    d.text((x, y), name, font=fn, fill=GOLD + (255,))
    d.text((x + wn, y), tail, font=fr, fill=IVORY + (255,))
    y += c["name_s"] + 22
    _center(d, w, "Akashic Records or Angel Cards", y, font(AVENIR, c["sub_s"], 2), IVORY)
    y += c["sub_s"] + 30
    brand_y = y
    _center(d, w, "SACRED GROUND", y, font(OPTIMA, c["brand_s"], 0), GOLD)
    y += c["brand_s"] + 12
    _center(d, w, CONTACT, y, font(AVENIR, c["contact_s"], 2), IVORY)
    text, shade = _finish(layer, [(c["top"] - 20, h + 200, 0.86)])
    logo = Image.open(LOGO).convert("RGBA")
    lw = int(w * 0.10)
    logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.Resampling.LANCZOS)
    logo.putalpha(logo.split()[-1].point(lambda p: int(p * 0.88)))
    text.alpha_composite(logo, (int(w * 0.04), min(h - logo.height - 16, brand_y - 10)))
    return _pack(text, shade)


def feed_frame(v, amount, top=270):
    """Pull back on the feed so the librarian and the reader both fit above the type."""
    w, h = 1080, 1350
    s = 1 - 0.14 * amount
    y0 = 160 + (top - 160) * amount
    x0 = (w - w * s) / 2
    M = np.float32([[s, 0, x0], [0, s, -y0 * s]])
    fg = cv2.warpAffine(v, M, (w, h), flags=cv2.INTER_LINEAR)
    if amount <= 0:
        return fg
    bg = cv2.warpAffine(v, M, (w, h), borderMode=cv2.BORDER_REPLICATE)
    bg = (cv2.GaussianBlur(bg, (0, 0), 14).astype(np.float32) * 0.45).astype(np.uint8)
    mask = np.zeros((h, w), np.float32)
    xa, xb = int(np.ceil(x0)), int(w - x0)
    yb = min(h, int((v.shape[0] - y0) * s))
    mask[:yb, xa:xb] = 1
    mask = cv2.GaussianBlur(mask, (0, 0), 1 + 14 * amount)[..., None]
    return (fg * mask + bg * (1 - mask)).astype(np.uint8)


def lift(v, profile, amount, top=270):
    if profile == "feed":
        return feed_frame(v, amount, top)
    c = LAYOUT[profile]
    w, h = c["size"]
    y0 = c["start"] + int(round(c["lift"] * amount))
    src = v[y0:y0 + h]
    if src.shape[0] == h:
        return src
    out = np.empty((h, w, 3), np.uint8)
    out[:src.shape[0]] = src
    edge = cv2.GaussianBlur(src[-12:].astype(np.float32).mean(0, keepdims=True), (0, 0), 30)
    fade = np.linspace(1, 0.4, h - src.shape[0], dtype=np.float32)[:, None, None]
    out[src.shape[0]:] = np.clip(edge * fade, 0, 255).astype(np.uint8)
    return out


def upscale(frames, g0, g1):
    out = []
    for i, f in enumerate(frames):
        x = cv2.resize(f, (W, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
        x *= g0 + (g1 - g0) * i / (len(frames) - 1)
        x = x + 0.6 * (x - cv2.GaussianBlur(x, (0, 0), 1.4))
        out.append(np.clip(x, 0, 255).astype(np.uint8))
    return out


def mean(f):
    return f.reshape(-1, 3).mean(0)


def join(prev, nxt, n=8):
    for k in range(n):
        t = smooth((k + 1) / (n + 1))
        nxt[k] = cv2.addWeighted(prev, 1 - t, nxt[k], t, 0)
    return nxt


def timeline():
    t1, t2, t3 = read("t1-rise"), read("t2-book"), read("t3-return")
    one = np.ones(3)
    a = upscale(t1, one, mean(t2[0]) / mean(t1[-1]))
    b = join(a[-1], list(t2[1:]))
    c = upscale(t3, mean(t2[-1]) / mean(t3[0]), mean(t1[0]) / mean(t3[-1]))
    c = join(b[-1], c[1:])
    for k in range(10):
        t = smooth((k + 1) / 10)
        c[-10 + k] = cv2.addWeighted(c[-10 + k], 1 - t, a[0], t, 0)
    frames = a + b + c[:-1]
    list_in = len(a) + 40
    list_out = len(a) + len(b) + 70
    return frames, list_in, list_out


def build() -> Dict:
    refuse_locked_rebuild(CAMPAIGN)
    frames, list_in, list_out = timeline()
    paths = {p: os.path.join(OUT, f"jan10-archive-review-{p}.mp4") for p in LAYOUT}
    encs = {p: encoder(paths[p], *LAYOUT[p]["size"]) for p in LAYOUT}
    ins = {p: intro(p) for p in LAYOUT}
    outs = {p: outro(p) for p in LAYOUT}
    for k, f in enumerate(frames):
        v = f[:, 4:1084]
        a = smooth((k - 4) / 8) * (1 - smooth((k - 62) / 10))
        b = smooth((k - list_in) / FADE) * (1 - smooth((k - (list_out - FADE)) / FADE))
        rise = smooth((k - (list_in - 30)) / 36) * (1 - smooth((k - (list_out - 16)) / 36))
        wide = smooth((k - 60) / 50) * (1 - smooth((k - 360) / 50))
        for p in LAYOUT:
            img = apply_type(apply_type(lift(v, p, wide if p == "feed" else rise, 110 + 160 * smooth((k - 150) / 50)), ins[p], a), outs[p], b)
            encs[p].stdin.write(np.ascontiguousarray(img).tobytes())
            for tag, at in (("open", 0), ("title", 24), ("offerings", list_in + 60)):
                if k == at:
                    cv2.imwrite(os.path.join(SEE, f"jan10-film-{p}-{tag}.jpg"), img, [cv2.IMWRITE_JPEG_QUALITY, 90])
    outputs = {}
    for p, enc in encs.items():
        enc.stdin.close()
        if enc.wait() != 0:
            raise SystemExit("encode failed")
        shutil.copy2(paths[p], os.path.join(SEE, os.path.basename(paths[p])))
        info = inspect_video(paths[p])
        with open(paths[p], "rb") as fh:
            digest = hashlib.sha256(fh.read()).hexdigest()
        outputs[p] = {"path": os.path.relpath(paths[p], ROOT), "sha256": digest,
                      **{k: info.get(k) for k in ("width", "height", "duration_s", "has_audio", "instagram_feed_safe")}}
    report = {"frames": len(frames), "type_in_s": list_in / FPS, "type_out_s": list_out / FPS,
              "offerings_readable_s": (list_out - list_in - 2 * FADE) / FPS, "outputs": outputs}
    with open(os.path.join(OUT, "film-build-report.json"), "w") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    return report


if __name__ == "__main__":
    print(json.dumps(build(), indent=2))
