"""January 7 Rush Hour silent review film. Local assembly of the three takes."""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
from typing import Dict

import cv2
import numpy as np
from PIL import Image, ImageDraw

from marketing.paths import ROOT

from .campaign_files import refuse_locked_rebuild
from .jan7_rush_hour_comp import FREEZE, MAN_IN, MAN_OUT, color_gain, composite, ensure_masks, read
from .jan7_rush_hour_stills import CAMPAIGN, OUT, SEE
from .jan9_spoon_film import (
    AVENIR, CONTACT, GOLD, IVORY, LOGO, OPTIMA, _center, _finish, _pack, apply_type, encoder, font, interp, smooth,
)
from .validate import inspect_video

W, H, FPS = 1088, 1920, 24
HEADLINE = "TAI CHI GUNG"
SUBHEAD = "with Sherry · Today 12–1"
DATE = "TODAY AT SACRED GROUND · THURSDAY, JANUARY 7"
OFFERINGS = (
    ("ADIE", "Tarot · 12–5"),
    ("SHERRY", "Tai Chi Gung · 12–1"),
    ("LORI", "Mediumship · 4:30–7"),
    ("RENEE", "Free Reiki · 5–8"),
)
FEED_TOP = 330
LAYOUT = {
    "vertical": dict(size=(1080, 1920), head_top=300, hs=84, ss=46, lift=150, top=1240, date_s=34, name_s=66, gap=88, brand_s=46, contact_s=34),
    "feed": dict(size=(1080, 1350), head_top=40, hs=72, ss=40, lift=150, top=872, date_s=30, name_s=56, gap=66, brand_s=38, contact_s=30),
}
FADE, HOLD = 12, 240


def intro(profile):
    c = LAYOUT[profile]
    w, h = c["size"]
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    t = c["head_top"]
    _center(d, w, HEADLINE, t, font(AVENIR, c["hs"], 0), GOLD)
    _center(d, w, SUBHEAD, t + c["hs"] + 14, font(AVENIR, c["ss"], 2), IVORY)
    return _pack(*_finish(layer, [(t, t + c["hs"] + 30 + c["ss"], 0.72)]))


def outro(profile):
    c = LAYOUT[profile]
    w, h = c["size"]
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    y = c["top"]
    _center(d, w, DATE, y, font(AVENIR, c["date_s"], 0), GOLD)
    y += c["date_s"] + 24
    fn, fr = font(AVENIR, c["name_s"], 0), font(AVENIR, c["name_s"], 2)
    for name, rest in OFFERINGS:
        tail = " · " + rest
        wn, wr = d.textlength(name, font=fn), d.textlength(tail, font=fr)
        x = (w - (wn + wr)) / 2
        d.text((x, y), name, font=fn, fill=GOLD + (255,))
        d.text((x + wn, y), tail, font=fr, fill=IVORY + (255,))
        y += c["gap"]
    y += 10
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


def timeline(version="v1"):
    t1, t2, t3 = read("t1-slow"), read("t2-latecomer"), read("t3-return")
    ensure_masks(t2)
    plate = t1[FREEZE]
    frames = []
    v2 = version in ("v2", "v3")
    # The street decelerates into the freeze.
    n = 60 if v2 else 96
    for k in range(n):
        p = FREEZE * (1 - (1 - k / n) ** (1.8 if v2 else 2.4))
        i = int(p)
        frames.append(interp(t1[i], t1[i + 1], p - i))
    frames += [plate] * (8 if v2 else 14)
    gain = color_gain(plate, t2[0])
    enter = 4 if v2 else 6
    man_in = len(frames)
    for k in range(enter):
        frames.append(composite(plate, t2[MAN_IN], MAN_IN, slide=150 * (1 - k / enter), gain=gain))
    man = [composite(plate, t2[i], i, gain=gain) for i in range(MAN_IN, MAN_OUT + 1)]
    m = 60 if v2 else 84
    for k in range(m):
        p = (len(man) - 1) * (1 - (1 - k / m) ** (1.3 if v2 else 1.6))
        i = int(p)
        frames.append(interp(man[i], man[i + 1], p - i))
    held = man[-1]
    if v2:
        frames += [held] * (42 if version == "v3" else 18)
        list_in = man_in + 6
        list_out = len(frames) + len(t3) - 16
    else:
        frames += [held] * 16
        list_in = len(frames)
        list_out = list_in + FADE + HOLD + FADE
        frames += [held] * (list_out - list_in + 20)
    ret = [cv2.resize(f, (W, H), interpolation=cv2.INTER_LANCZOS4) for f in t3]
    g0 = held.reshape(-1, 3).mean(0) / ret[0].reshape(-1, 3).mean(0)
    g1 = t1[0].reshape(-1, 3).mean(0) / ret[-1].reshape(-1, 3).mean(0)
    out = []
    for i, f in enumerate(ret):
        x = f.astype(np.float32) * (g0 + (g1 - g0) * i / (len(ret) - 1))
        x = x + 0.6 * (x - cv2.GaussianBlur(x, (0, 0), 1.4))
        out.append(np.clip(x, 0, 255).astype(np.uint8))
    for k in range(8):
        t = smooth((k + 1) / 9)
        out[k] = cv2.addWeighted(held, 1 - t, out[k], t, 0)
    for k in range(10):
        t = smooth((k + 1) / 10)
        out[-10 + k] = cv2.addWeighted(out[-10 + k], 1 - t, t1[0], t, 0)
    frames += out[:-1]
    return frames, list_in, list_out


def build(version="v1") -> Dict:
    refuse_locked_rebuild(CAMPAIGN)
    frames, list_in, list_out = timeline(version)
    tag_v = "" if version == "v1" else f"{version}-"
    fade = FADE if version == "v1" else 8
    head_out = 96 if version == "v1" else 52
    paths = {p: os.path.join(OUT, f"jan7-rush-hour-review-{tag_v}{p}.mp4") for p in LAYOUT}
    encs = {p: encoder(paths[p], *LAYOUT[p]["size"]) for p in LAYOUT}
    ins = {p: intro(p) for p in LAYOUT}
    outs = {p: outro(p) for p in LAYOUT}
    for k, f in enumerate(frames):
        v = f[:, 4:1084]
        a = smooth((k - 6) / 10) * (1 - smooth((k - head_out) / 12))
        b = smooth((k - list_in) / fade) * (1 - smooth((k - (list_out - fade)) / fade))
        if version == "v1":
            rise = smooth((k - (list_in - 16)) / 28) * (1 - smooth((k - (list_out - 12)) / 30))
        else:
            rise = smooth((k - (list_in - 14)) / 22) * (1 - smooth((k - (list_out - 12)) / 24))
        for p in LAYOUT:
            img = apply_type(apply_type(lift(v, p, rise), ins[p], a), outs[p], b)
            encs[p].stdin.write(np.ascontiguousarray(img).tobytes())
            for tag, at in (("open", 0), ("title", 40), ("offerings", list_in + 40)):
                if k == at:
                    cv2.imwrite(os.path.join(SEE, f"jan7-rush-film-{tag_v}{p}-{tag}.jpg"), img, [cv2.IMWRITE_JPEG_QUALITY, 90])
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
              "offerings_readable_s": (list_out - list_in - 2 * fade) / FPS, "outputs": outputs}
    with open(os.path.join(OUT, "film-build-report.json" if version == "v1" else f"film-build-report-{version}.json"), "w") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    return report


if __name__ == "__main__":
    print(json.dumps(build(*sys.argv[1:2]), indent=2))
