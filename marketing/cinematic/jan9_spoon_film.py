"""January 9 silent review film. Local assembly of the four approved takes. Not publishable."""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
from typing import Dict, List

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from marketing.paths import ROOT

from .campaign_files import refuse_locked_rebuild
from .ffmpeg_runtime import ffmpeg_exe
from .jan9_spoon_stills import CAMPAIGN, OUT, SEE
from .jan9_spoon_takes import TAKES_DIR
from .validate import inspect_video

W, H, FPS = 1088, 1920, 24
WORK = os.path.join(OUT, "work")
AVENIR = "/System/Library/Fonts/Avenir Next.ttc"
OPTIMA = "/System/Library/Fonts/Optima.ttc"
LOGO = os.path.join(ROOT, "config/brand/sacred-ground-logo-circle-transparent.png")
GOLD = (238, 191, 42)
IVORY = (250, 242, 224)

DATE = "TODAY  ·  SATURDAY, JANUARY 9"
OFFERINGS = (
    ("ADIE", "Cards  ·  11–3"),
    ("LITA", "Bend the Spoon  ·  1–2:30"),
    ("ROBERT", "Cards  ·  3–7:30"),
    ("LORI", "Mediumship  ·  4–7"),
    ("ANDRE", "Sonic Fusion  ·  7–8:30"),
)
CONTACT = "shopsacredground.com  ·  847-749-3922"
HEADLINE = "SPOON BENDING CLASS"
SUBHEAD = "with Lita  ·  Today 1–2:30"

SEG_SWIFT = r'''
import Foundation
import Vision
import CoreImage
let a = CommandLine.arguments
let ctx = CIContext()
for f in try! FileManager.default.contentsOfDirectory(atPath: a[1]).filter({ $0.hasSuffix(".jpg") }).sorted() {
  let ci = CIImage(contentsOf: URL(fileURLWithPath: a[1] + "/" + f))!
  let req = VNGeneratePersonSegmentationRequest()
  req.qualityLevel = .accurate
  req.outputPixelFormat = kCVPixelFormatType_OneComponent8
  try! VNImageRequestHandler(ciImage: ci, options: [:]).perform([req])
  var m = CIImage(cvPixelBuffer: req.results!.first!.pixelBuffer)
  m = m.transformed(by: CGAffineTransform(scaleX: ci.extent.width / m.extent.width, y: ci.extent.height / m.extent.height))
  try! ctx.writePNGRepresentation(of: m, to: URL(fileURLWithPath: a[2] + "/" + (f as NSString).deletingPathExtension + ".png"),
                                  format: .L8, colorSpace: CGColorSpaceCreateDeviceGray())
}
'''


def smooth(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def read(name: str) -> List[np.ndarray]:
    cap = cv2.VideoCapture(os.path.join(TAKES_DIR, f"jan9-{name}.mp4"))
    frames = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        frames.append(f)
    if not frames:
        raise RuntimeError(f"unreadable_take:{name}")
    return frames


def stabilize(frames, ref, mask, search_mask=None, radius=4):
    sift = cv2.SIFT_create(3000)
    k0, d0 = sift.detectAndCompute(cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY), mask)
    bf = cv2.BFMatcher()
    ms = []
    for f in frames:
        k, d = sift.detectAndCompute(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), search_mask)
        good = [m for m, n in bf.knnMatch(d0, d, k=2) if m.distance < 0.7 * n.distance]
        a = np.float32([k0[m.queryIdx].pt for m in good])
        b = np.float32([k[m.trainIdx].pt for m in good])
        M, _ = cv2.estimateAffinePartial2D(b, a, method=cv2.RANSAC, ransacReprojThreshold=3)
        ms.append(M)
    ms = np.array(ms)
    sm = np.array([ms[max(0, i - radius):i + radius + 1].mean(0) for i in range(len(ms))])
    return [cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
            for f, M in zip(frames, sm)]


def cached(name, fn):
    path = os.path.join(WORK, f"{name}.npy")
    if not os.path.exists(path):
        np.save(path, np.array(fn()))
    return np.load(path, mmap_mode="r")


def person_masks(name, frames, indices):
    src, dst = os.path.join(WORK, f"seg-{name}-in"), os.path.join(WORK, f"seg-{name}")
    os.makedirs(src, exist_ok=True)
    os.makedirs(dst, exist_ok=True)
    missing = [i for i in indices if not os.path.exists(os.path.join(dst, f"{i:04d}.png"))]
    if missing:
        exe = os.path.join(WORK, "seg")
        if not os.path.exists(exe):
            with open(exe + ".swift", "w") as fh:
                fh.write(SEG_SWIFT)
            subprocess.run(["swiftc", "-O", exe + ".swift", "-o", exe], check=True)
        for i in missing:
            cv2.imwrite(os.path.join(src, f"{i:04d}.jpg"), frames[i], [cv2.IMWRITE_JPEG_QUALITY, 92])
        subprocess.run([exe, src, dst], check=True)
        shutil.rmtree(src)
    return {i: cv2.imread(os.path.join(dst, f"{i:04d}.png"), 0).astype(np.float32) / 255 for i in indices}


# ---------- coffee ----------

def coffee_track(f):
    x0, y0 = 150, 560
    roi = f[y0:830, x0:330]
    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
    m = ((hsv[..., 0] >= 3) & (hsv[..., 0] <= 24) & (hsv[..., 1] > 120) & (hsv[..., 2] > 110)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n < 2:
        return None
    k = max(range(1, n), key=lambda i: st[i, 3])
    if st[k, 3] < 40:
        return None
    cm = (lab == k).astype(np.uint8)
    ys, xs = np.nonzero(cm)
    top, bot = ys.min(), ys.max()
    return cm, np.array([x0 + xs[ys < top + 6].mean(), y0 + top, x0 + xs[ys > bot - 6].mean(), y0 + bot])


def apply_coffee(frames, start, full, fade_out=False):
    tracks = [coffee_track(f) for f in frames]
    out = list(frames)
    x0, y0 = 150, 560
    for i in range(start, len(frames)):
        if tracks[i] is None:
            continue
        near = [tracks[j][1] for j in range(max(0, i - 3), min(len(frames), i + 4)) if tracks[j] is not None]
        tx, ty, bx, by = np.mean(near, 0)
        amt = smooth((i - start) / float(full - start))
        if fade_out:
            amt = 1 - amt
            if amt <= 0:
                break
        f = frames[i].copy()
        roi = f[y0:830, x0:330]
        cm = tracks[i][0]
        col = np.median(roi[cm > 0], 0) * np.array([0.9, 0.85, 0.85])
        hi = np.percentile(roi[cm > 0], 85, 0)
        clean = cv2.inpaint(roi, cv2.dilate(cm, np.ones((9, 9))) * 255, 5, cv2.INPAINT_TELEA)
        blend = min(1.0, amt * 3)
        f[y0:830, x0:330] = (roi * (1 - blend) + clean * blend).astype(np.uint8)
        L = by - ty
        p0 = np.array([tx, ty])
        end = np.array([bx + amt * 18, by])
        c1 = p0 + np.array([amt * 30, L * 0.35])
        c2 = end + np.array([amt * 95, -L * 0.45])
        t = np.linspace(0, 1, 90)[:, None]
        pts = (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * c1 + 3 * (1 - t) * t ** 2 * c2 + t ** 3 * end
        bx0, by0 = int(pts[:, 0].min()) - 20, int(pts[:, 1].min()) - 20
        bx1, by1 = int(pts[:, 0].max()) + 20, int(pts[:, 1].max()) + 20
        S = 4
        layer = np.zeros(((by1 - by0) * S, (bx1 - bx0) * S), np.uint8)
        core = layer.copy()
        for j, p in enumerate(pts):
            r = (4.6 - 1.4 * j / len(pts) + 0.4 * np.sin(j * 0.7 - i * 0.9)) * S
            q = (int((p[0] - bx0) * S), int((p[1] - by0) * S))
            cv2.circle(layer, q, int(r), 255, -1)
            cv2.circle(core, (q[0] - int(r * 0.3), q[1]), max(1, int(r * 0.35)), 255, -1)
        A = cv2.GaussianBlur(cv2.resize(layer, (bx1 - bx0, by1 - by0), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, (0, 0), 1.3) * 0.92 * blend
        C = cv2.GaussianBlur(cv2.resize(core, (bx1 - bx0, by1 - by0), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, (0, 0), 1.2)
        reg = f[by0:by1, bx0:bx1].astype(np.float32)
        colr = col * (1 - C[..., None]) + hi * C[..., None]
        f[by0:by1, bx0:bx1] = np.clip(reg * (1 - A[..., None]) + colr * A[..., None], 0, 255).astype(np.uint8)
        out[i] = f
    return out


# ---------- spoon ----------

SX0, SY0, SX1, SY1 = 420, 1440, 920, 1700


def spoon_mask(roi):
    lab = cv2.cvtColor(roi, cv2.COLOR_BGR2LAB)
    L, b = lab[..., 0].astype(np.float32), lab[..., 2].astype(np.float32)
    bgL = cv2.medianBlur(lab[..., 0], 61).astype(np.float32)
    bgb = cv2.medianBlur(lab[..., 2], 61).astype(np.float32)
    m = ((bgb - b > 7) | (bgL - L > 35) | (L - bgL > 30)).astype(np.uint8)
    m[:30] = 0
    m[150:] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7)))
    n, lab_i, st, _ = cv2.connectedComponentsWithStats(m)
    k = max(range(1, n), key=lambda i: st[i, 2] * st[i, 4])
    cnts, _ = cv2.findContours((lab_i == k).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    m = np.zeros_like(m)
    cv2.drawContours(m, cnts, -1, 1, -1)
    return m


class Spoon:
    """One stable spoon sprite, tracked per frame, so the bend does not jitter."""

    def __init__(self, ref):
        roi = ref[SY0:SY1, SX0:SX1].copy()
        self.m = spoon_mask(roi)
        ys, xs = np.nonzero(self.m)
        self.box = (xs.min(), ys.min(), xs.max(), ys.max())
        self.tmpl = cv2.cvtColor(roi[ys.min():ys.max(), xs.min():xs.max()], cv2.COLOR_BGR2GRAY)
        nx = xs.min() + 0.66 * (xs.max() - xs.min())
        self.neck = (nx, ys[np.abs(xs - nx) < 4].mean())

    def offset(self, f):
        g = cv2.cvtColor(f[SY0 - 40:SY1 + 40, SX0 - 40:SX1 + 40], cv2.COLOR_BGR2GRAY)
        r = cv2.matchTemplate(g, self.tmpl, cv2.TM_CCOEFF_NORMED)
        _, _, _, loc = cv2.minMaxLoc(r)
        return loc[0] - 40 - self.box[0], loc[1] - 40 - self.box[1]

    def bend(self, f, deg, off):
        if abs(deg) < 0.2:
            return f
        ox, oy = off
        x0, y0 = SX0 + ox, SY0 + oy
        roi = f[y0:y0 + (SY1 - SY0), x0:x0 + (SX1 - SX0)].copy()
        m = self.m
        md = cv2.dilate(m, np.ones((13, 13)))
        low = cv2.GaussianBlur(cv2.inpaint(roi, md * 255, 9, cv2.INPAINT_TELEA).astype(np.float32), (0, 0), 6)
        tex = np.roll(roi, -55, 0).astype(np.float32)
        fill = low + (tex - cv2.GaussianBlur(tex, (0, 0), 6))
        fm = cv2.GaussianBlur(md.astype(np.float32), (0, 0), 2)[..., None]
        clean = roi * (1 - fm) + fill * fm
        h, w = m.shape
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        nx, ny = self.neck
        dx, dy = xx - nx, yy - ny
        a = np.deg2rad(deg) * np.clip(-dx / 30, 0, 1)
        ca, sa = np.cos(a), np.sin(a)
        mx = (nx + ca * dx - sa * dy).astype(np.float32)
        my = (ny + sa * dx + ca * dy).astype(np.float32)
        src = cv2.remap(roi, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
        al = cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3))).astype(np.float32), (0, 0), 1.2)
        al = cv2.remap(al, mx, my, cv2.INTER_LINEAR, borderValue=0)
        sh = cv2.GaussianBlur(np.roll(al, (6, -4), (0, 1)), (0, 0), 3) * 0.35
        res = clean * (1 - sh[..., None]) * (1 - al[..., None]) + src * al[..., None]
        out = f.copy()
        out[y0:y0 + h, x0:x0 + w] = np.clip(res, 0, 255).astype(np.uint8)
        return out


# ---------- retime ----------

def interp(a, b, t):
    if t <= 0.02:
        return a
    if t >= 0.98:
        return b
    ga = cv2.cvtColor(cv2.resize(a, (W // 2, H // 2)), cv2.COLOR_BGR2GRAY)
    gb = cv2.cvtColor(cv2.resize(b, (W // 2, H // 2)), cv2.COLOR_BGR2GRAY)
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    fab = cv2.resize(dis.calc(ga, gb, None), (W, H)) * 2
    fba = cv2.resize(dis.calc(gb, ga, None), (W, H)) * 2
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    wa = cv2.remap(a, xx - fab[..., 0] * t, yy - fab[..., 1] * t, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    wb = cv2.remap(b, xx - fba[..., 0] * (1 - t), yy - fba[..., 1] * (1 - t), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return cv2.addWeighted(wa, 1 - t, wb, t, 0)


# ---------- type ----------

def font(path, size, idx=0):
    return ImageFont.truetype(path, size, index=idx)


def type_layer(profile_id, headline=False):
    w, h = (1080, 1920) if profile_id == "vertical" else (1080, 1350)
    if profile_id == "vertical":
        top, date_s, name_s, gap, brand_s, contact_s = 520, 34, 46, 74, 44, 32
    else:
        top, date_s, name_s, gap, brand_s, contact_s = 230, 32, 44, 68, 40, 30
    if headline:
        top -= 90 if profile_id == "vertical" else 110
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    def center(text, y, f, fill):
        tw = d.textlength(text, font=f)
        d.text(((w - tw) / 2, y), text, font=f, fill=fill + (255,))

    if headline:
        hs = 64 if profile_id == "vertical" else 58
        center(HEADLINE, top, font(AVENIR, hs, 0), GOLD)
        top_date = top + hs + 22
    else:
        top_date = top
    center(DATE, top_date, font(AVENIR, date_s, 2), GOLD)
    y = top_date + date_s + 34
    fn, fr = font(AVENIR, name_s, 0), font(AVENIR, name_s, 5)
    for name, rest in OFFERINGS:
        sep = "  ·  "
        wn, ws, wr = d.textlength(name, font=fn), d.textlength(sep, font=fr), d.textlength(rest, font=fr)
        x = (w - (wn + ws + wr)) / 2
        d.text((x, y), name, font=fn, fill=GOLD + (255,))
        d.text((x + wn, y), sep + rest, font=fr, fill=IVORY + (255,))
        y += gap
    y += 18
    center("SACRED GROUND", y, font(OPTIMA, brand_s, 0), GOLD)
    y += brand_s + 16
    center(CONTACT, y, font(AVENIR, contact_s, 5), IVORY)
    bottom = y + contact_s + 20
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    shadow.putalpha(layer.split()[-1].filter(ImageFilter.GaussianBlur(6)).point(lambda p: int(p * 0.8)))
    text = Image.alpha_composite(shadow, layer)
    logo = Image.open(LOGO).convert("RGBA")
    lw = int(w * 0.10)
    logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.Resampling.LANCZOS)
    logo.putalpha(logo.split()[-1].point(lambda p: int(p * 0.88)))
    text.alpha_composite(logo, (int(w * 0.05), h - logo.height - int(h * 0.04)))
    # soft, feathered darkening behind the type only
    yy = np.arange(h, dtype=np.float32)
    mid, half = (top + bottom) / 2, (bottom - top) / 2
    dist = np.clip((np.abs(yy - mid) - half * 0.7) / (half * 0.8), 0, 1)
    shade = (1 - dist * dist * (3 - 2 * dist)) * 0.62
    arr = np.asarray(text).astype(np.float32) / 255
    return arr[..., :3][..., ::-1] * 255, arr[..., 3:4], shade[:, None, None]


def apply_type(frame, layer, op):
    if op <= 0:
        return frame
    rgb, a, shade = layer
    f = frame.astype(np.float32) * (1 - shade * op)
    al = a * op
    return np.clip(f * (1 - al) + rgb * al, 0, 255).astype(np.uint8)


def intro_layer(profile_id):
    """Early label naming the class, so the opening action reads at once."""
    w, h = (1080, 1920) if profile_id == "vertical" else (1080, 1350)
    top, hs, ss = (1020, 62, 38) if profile_id == "vertical" else (640, 56, 34)
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for text, y, f, fill in ((HEADLINE, top, font(AVENIR, hs, 0), GOLD),
                             (SUBHEAD, top + hs + 14, font(AVENIR, ss, 2), IVORY)):
        d.text(((w - d.textlength(text, font=f)) / 2, y), text, font=f, fill=fill + (255,))
    bottom = top + hs + 14 + ss + 16
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    shadow.putalpha(layer.split()[-1].filter(ImageFilter.GaussianBlur(6)).point(lambda p: int(p * 0.8)))
    text = Image.alpha_composite(shadow, layer)
    yy = np.arange(h, dtype=np.float32)
    mid, half = (top + bottom) / 2, (bottom - top) / 2
    dist = np.clip((np.abs(yy - mid) - half * 0.7) / (half * 1.2), 0, 1)
    shade = (1 - dist * dist * (3 - 2 * dist)) * 0.6
    arr = np.asarray(text).astype(np.float32) / 255
    return arr[..., :3][..., ::-1] * 255, arr[..., 3:4], shade[:, None, None]


def _finish(layer, shades):
    w, h = layer.size
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    shadow.putalpha(layer.split()[-1].filter(ImageFilter.GaussianBlur(6)).point(lambda p: int(p * 0.8)))
    text = Image.alpha_composite(shadow, layer)
    yy = np.arange(h, dtype=np.float32)
    shade = np.zeros(h, np.float32)
    for top, bottom, strength in shades:
        mid, half = (top + bottom) / 2, (bottom - top) / 2
        dist = np.clip((np.abs(yy - mid) - half * 0.8) / max(120.0, half * 0.9), 0, 1)
        shade = np.maximum(shade, (1 - dist * dist * (3 - 2 * dist)) * strength)
    return text, shade


def _pack(text, shade):
    arr = np.asarray(text).astype(np.float32) / 255
    return arr[..., :3][..., ::-1] * 255, arr[..., 3:4], shade[:, None, None]


def _center(d, w, text, y, f, fill):
    d.text(((w - d.textlength(text, font=f)) / 2, y), text, font=f, fill=fill + (255,))


V3 = {
    "vertical": dict(size=(1080, 1920), head_top=150, hs=66, ss=40, lift=330, list_top=1330, date_s=32, name_s=44, gap=64, brand_s=40, contact_s=30),
    "feed": dict(size=(1080, 1350), head_top=34, hs=56, ss=34, lift=470, list_top=890, date_s=28, name_s=38, gap=52, brand_s=34, contact_s=26),
}


def v3_intro(profile_id):
    c = V3[profile_id]
    w, h = c["size"]
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    t = c["head_top"]
    _center(d, w, HEADLINE, t, font(AVENIR, c["hs"], 0), GOLD)
    _center(d, w, SUBHEAD, t + c["hs"] + 14, font(AVENIR, c["ss"], 2), IVORY)
    return _pack(*_finish(layer, [(t, t + c["hs"] + 30 + c["ss"], 0.62)]))


def v3_outro(profile_id):
    c = V3[profile_id]
    w, h = c["size"]
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    y = c["list_top"]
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
    bottom = y + c["contact_s"] + 16
    text, shade = _finish(layer, [(c["list_top"], h + 200, 0.78)])
    logo = Image.open(LOGO).convert("RGBA")
    lw = int(w * 0.10)
    logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.Resampling.LANCZOS)
    logo.putalpha(logo.split()[-1].point(lambda p: int(p * 0.88)))
    text.alpha_composite(logo, (int(w * 0.04), min(h - logo.height - 16, brand_y - 10)))
    return _pack(text, shade)


def lift_frame(v, profile_id, amount, feed_top=300):
    """Raise the picture so the spoon stays above the offerings at the bottom."""
    c = V3[profile_id]
    w, h = c["size"]
    start = 0 if profile_id == "vertical" else feed_top
    if amount <= 0:
        return v[start:start + h]
    scale = 1 - (1 - c.get("scale", 1.0)) * amount
    y0 = start + c["lift"] * amount
    M = np.float32([[scale, 0, (w - w * scale) / 2], [0, scale, -y0 * scale]])
    out = cv2.warpAffine(v, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    valid = cv2.warpAffine(np.ones(v.shape[:2], np.float32), M, (w, h), flags=cv2.INTER_LINEAR)
    valid = cv2.GaussianBlur(cv2.erode(valid, np.ones((9, 9))), (0, 0), 6)[..., None]
    back = cv2.warpAffine(v, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    back = cv2.GaussianBlur(cv2.resize(back, (w // 8, h // 8)), (0, 0), 4)
    back = cv2.resize(back, (w, h)).astype(np.float32) * 0.6
    return np.clip(out * valid + back * (1 - valid), 0, 255).astype(np.uint8)


# ---------- build ----------

def encoder(path, w, h):
    return subprocess.Popen(
        [ffmpeg_exe(), "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
         "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264", "-preset", "slow", "-crf", "16",
         "-pix_fmt", "yuv420p", "-movflags", "+faststart", path], stdin=subprocess.PIPE)


def prepare():
    os.makedirs(WORK, exist_ok=True)

    def t1f():
        fr = read("t1-interior")
        m = np.zeros((H, W), np.uint8)
        m[0:900, 0:330] = 255
        m[1250:1900, :] = 255
        out = stabilize(fr, fr[0], m)
        out[0] = fr[0]
        return out

    t1 = cached("t1", t1f)

    def t3f():
        m = np.zeros((H, W), np.uint8)
        m[1520:, :] = 255
        return stabilize(read("t3-release")[:121], np.array(t1[-1]), m, m, 6)

    t3 = cached("t3", t3f)
    m1 = person_masks("t1", t1, range(0, len(t1), 4))
    m3 = person_masks("t3", t3, range(len(t3)))
    u1 = np.max(np.stack(list(m1.values())), 0)
    u1 = cv2.dilate((u1 > 0.2).astype(np.uint8), np.ones((25, 25)))
    region = np.zeros((H, W), np.float32)
    region[0:470, :] = 1
    region[0:1180, 640:] = 1
    region[470:800, 0:300] = 0
    region[u1 > 0] = 0
    region = cv2.GaussianBlur(region, (0, 0), 12)

    def t3c():
        out = []
        gains = []
        for i in range(len(t3)):
            b = int(round(144 * (1 - smooth((i - 30) / 70.0))))
            f, bg = t3[i].astype(np.float32), t1[b].astype(np.float32)
            p = m3[i].copy()
            p[:, :250] = 0
            p[1400:] = 0
            p = cv2.GaussianBlur(cv2.dilate(p, np.ones((5, 5))), (0, 0), 2)
            sel = (region > 0.9) & (p < 0.05)
            gains.append(np.clip((f[sel].mean(0) + 1) / (bg[sel].mean(0) + 1), 0.85, 1.2))
            out.append((b, p))
        gains = np.array(gains)
        res = []
        for i, (b, p) in enumerate(out):
            g = gains[max(0, i - 6):i + 7].mean(0)
            a = (region * (1 - p))[..., None]
            res.append(np.clip(t3[i] * (1 - a) + t1[b] * g * a, 0, 255).astype(np.uint8))
        return res

    t3 = cached("t3c", t3c)

    def t4f():
        fr = [cv2.resize(f, (W, H), interpolation=cv2.INTER_LANCZOS4) for f in read("t4-return")]
        g0 = t3[-1].reshape(-1, 3).mean(0) / fr[0].reshape(-1, 3).mean(0)
        g1 = t1[0].reshape(-1, 3).mean(0) / fr[-1].reshape(-1, 3).mean(0)
        res = []
        for i, f in enumerate(fr):
            g = g0 + (g1 - g0) * i / (len(fr) - 1)
            x = f.astype(np.float32) * g
            x = x + 0.6 * (x - cv2.GaussianBlur(x, (0, 0), 1.4))
            res.append(np.clip(x, 0, 255).astype(np.uint8))
        return res

    t4 = cached("t4", t4f)
    return t1, t3, t4


def build(version: int = 1) -> Dict:
    refuse_locked_rebuild(CAMPAIGN)
    t1, t3, t4 = prepare()
    t2 = read("t2-town")
    interior = apply_coffee([np.array(f) for f in t1], 60, 100)

    # timeline entries: (frame, shot, spoon_deg, type_op)
    timeline = []
    for f in interior:
        timeline.append((f, "in", 0.0, 0.0))
    for f in reversed(t2):
        timeline.append((f, "out", 0.0, 0.0))
    for _ in range(8):
        timeline.append((t2[0], "out", 0.0, 0.0))

    # second half as one continuous sequence
    release = apply_coffee([np.array(f) for f in t3], 28, 70, fade_out=True)
    seq = release[28:]
    join = len(seq)
    seq += [np.array(f) for f in t4[1:]]
    # ease the join between the two takes
    for k in range(6):
        t = (k + 1) / 7
        seq[join + k] = cv2.addWeighted(seq[join - 1], 1 - t, seq[join + k], t, 0)

    spoon = Spoon(seq[join - 1])
    offs = np.array([spoon.offset(f) for f in seq], np.float32)
    offs = np.array([offs[max(0, i - 5):i + 6].mean(0) for i in range(len(offs))])

    away0 = 80 - 28
    away1 = join + 40
    slow = 1.9
    pos = []
    p = 0.0
    while p < len(seq) - 1:
        pos.append(p)
        if away0 - 12 <= p < away1 + 12:
            ramp = smooth((p - (away0 - 12)) / 12) * (1 - smooth((p - away1) / 12))
            p += 1.0 / (1 + (slow - 1) * ramp)
        else:
            p += 1.0
    pos.append(float(len(seq) - 1))
    n_away = [i for i, q in enumerate(pos) if away0 <= q <= away1]
    a0, a1 = n_away[0], n_away[-1]
    bend_in0, bend_in1 = a0 + 4, a0 + 22
    type0, type1 = bend_in1 + 4, a1 + 2
    bend_out0, bend_out1 = a1 + 2, a1 + 14
    for i, q in enumerate(pos):
        j = int(q)
        fr = seq[j] if j >= len(seq) - 1 else interp(seq[j], seq[j + 1], q - j)
        deg = 18 * smooth((i - bend_in0) / (bend_in1 - bend_in0)) * (1 - smooth((i - bend_out0) / (bend_out1 - bend_out0)))
        off = tuple(int(round(v)) for v in offs[j])
        fr = spoon.bend(fr, deg, off)
        op = smooth((i - type0) / 12) * (1 - smooth((i - (type1 - 12)) / 12))
        timeline.append((fr, "in", deg, op))
    # settle the last frames exactly onto the opening frame
    opening = np.array(t1[0])
    tail = 8
    for k in range(tail):
        idx = len(timeline) - tail + k
        f, s, dg, op = timeline[idx]
        t = smooth((k + 1) / tail)
        timeline[idx] = (cv2.addWeighted(f, 1 - t, opening, t, 0), s, dg, op)
    timeline.pop()  # the final frame equals the opening frame

    base = len(interior) + len(t2) + 8
    tag = "" if version == 1 else f"-v{version}"
    vpath = os.path.join(OUT, f"jan9-spoon-review{tag}-vertical.mp4")
    fpath = os.path.join(OUT, f"jan9-spoon-review{tag}-feed.mp4")
    ev, ef = encoder(vpath, 1080, 1920), encoder(fpath, 1080, 1350)
    if version >= 3:
        lv, lf, iv, ifd = v3_outro("vertical"), v3_outro("feed"), v3_intro("vertical"), v3_intro("feed")
    else:
        lv, lf = type_layer("vertical", version >= 2), type_layer("feed", version >= 2)
        iv, ifd = intro_layer("vertical"), intro_layer("feed")
    for n, (f, shot, _, op) in enumerate(timeline):
        v = cv2.resize(f, (1080, 1920), interpolation=cv2.INTER_LANCZOS4)
        top = 380 if shot == "in" else 140
        fd = v[top:top + 1350]
        if version >= 3:
            k = n - base
            lift = smooth((k - (type0 - 10)) / 22) * (1 - smooth((k - (type1 - 14)) / 22))
            if shot == "in":
                fd = lift_frame(v, "feed", lift)
                v = lift_frame(v, "vertical", lift)
        if version >= 2:
            io = smooth((n - 18) / 10) * (1 - smooth((n - 84) / 10))
            v, fd = apply_type(v, iv, io), apply_type(fd, ifd, io)
        ev.stdin.write(apply_type(v, lv, op).tobytes())
        ef.stdin.write(apply_type(fd, lf, op).tobytes())
    for e in (ev, ef):
        e.stdin.close()
        if e.wait() != 0:
            raise RuntimeError("encode_failed")
    marks = {
        "town": len(interior) / FPS,
        "release": (len(interior) + len(t2) + 8) / FPS,
    }
    marks.update({"spoon_bend": (base + bend_in0) / FPS, "type_in": (base + type0) / FPS,
                  "type_out": (base + type1) / FPS, "spoon_straight": (base + bend_out1) / FPS})
    report = {"frames": len(timeline), "fps": FPS, "marks_s": marks, "outputs": {}}
    for key, path in (("vertical", vpath), ("feed", fpath)):
        shutil.copy2(path, os.path.join(SEE, os.path.basename(path)))
        info = inspect_video(path)
        with open(path, "rb") as fh:
            digest = hashlib.sha256(fh.read()).hexdigest()
        report["outputs"][key] = {"path": os.path.relpath(path, ROOT), "sha256": digest,
                                  **{k: info.get(k) for k in ("width", "height", "duration_s", "has_audio", "instagram_feed_safe")}}
    with open(os.path.join(OUT, f"film-build-report{tag}.json"), "w") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    return report


if __name__ == "__main__":
    import sys
    print(json.dumps(build(int(sys.argv[1]) if len(sys.argv) > 1 else 1), indent=2))
