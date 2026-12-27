"""Place the latecomer from t2-latecomer onto the frozen street of t1-slow."""
from __future__ import annotations

import os

import cv2
import numpy as np

from .jan7_rush_hour_takes import TAKES_DIR

FREEZE = 36
MAN_IN, MAN_OUT = 19, 66
SCALE = 0.8


def read(name):
    cap = cv2.VideoCapture(os.path.join(TAKES_DIR, f"jan7-rush-{name}.mp4"))
    frames = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        frames.append(f)
    if not frames:
        raise RuntimeError(f"unreadable_take:{name}")
    return frames


def man_layer(frame, i, slide=0.0):
    crop = frame[300:1500, 600:1088].astype(np.float32)
    m = cv2.imread(os.path.join(TAKES_DIR, "latecomer-masks", f"{i:03d}.png"), 0).astype(np.float32) / 255
    m = cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3), np.uint8)), (0, 0), 1.0)
    M = np.float32([[SCALE, 0, 1088 - 488 * SCALE + slide], [0, SCALE, 1340 - 1124 * SCALE]])
    rgb = cv2.warpAffine(crop, M, (1088, 1920))
    a = cv2.warpAffine(m, M, (1088, 1920))
    return rgb, a


def composite(plate, frame, i, slide=None, gain=None):
    if slide is None:
        t = min(1.0, max(0.0, (i - 28) / 30))
        slide = 80 * t * t * (3 - 2 * t)
    rgb, a = man_layer(frame, i, slide)
    if gain is not None:
        rgb = rgb * gain
    base = plate.astype(np.float32)
    ys, xs = np.where(a > 0.5)
    if len(xs):
        sh = np.zeros((1920, 1088), np.float32)
        cv2.ellipse(sh, (int(xs.mean()) + 30, 1336), (120, 16), 0, 0, 360, 0.45, -1)
        sh = cv2.GaussianBlur(sh, (0, 0), 10)[..., None]
        base = base * (1 - sh)
    a = a[..., None]
    return np.clip(base * (1 - a) + rgb * a, 0, 255).astype(np.uint8)


def color_gain(plate, first):
    p = plate[:500].reshape(-1, 3).astype(np.float32).mean(0)
    f = first[:500].reshape(-1, 3).astype(np.float32).mean(0)
    return p / f


MASK_SWIFT = r'''
import Foundation
import Vision
import CoreImage
let a = CommandLine.arguments
let ctx = CIContext()
for f in try! FileManager.default.contentsOfDirectory(atPath: a[1]).filter({ $0.hasSuffix(".png") }).sorted() {
  let h = VNImageRequestHandler(url: URL(fileURLWithPath: a[1] + "/" + f))
  let r = VNGenerateForegroundInstanceMaskRequest()
  try! h.perform([r])
  guard let o = r.results?.first else { continue }
  let pb = try! o.generateScaledMaskForImage(forInstances: o.allInstances, from: h)
  try! ctx.writePNGRepresentation(of: CIImage(cvPixelBuffer: pb), to: URL(fileURLWithPath: a[2] + "/" + f),
                                  format: .L8, colorSpace: CGColorSpaceCreateDeviceGray())
}
'''


def ensure_masks(frames):
    import shutil
    import subprocess
    import tempfile
    dst = os.path.join(TAKES_DIR, "latecomer-masks")
    os.makedirs(dst, exist_ok=True)
    missing = [i for i in range(MAN_IN, MAN_OUT + 1) if not os.path.exists(os.path.join(dst, f"{i:03d}.png"))]
    if not missing:
        return
    tmp = tempfile.mkdtemp()
    try:
        src = os.path.join(tmp, "in")
        os.makedirs(src)
        for i in missing:
            cv2.imwrite(os.path.join(src, f"{i:03d}.png"), frames[i][300:1500, 600:1088])
        exe = os.path.join(tmp, "fg")
        with open(exe + ".swift", "w") as fh:
            fh.write(MASK_SWIFT)
        subprocess.run(["swiftc", "-O", exe + ".swift", "-o", exe], check=True)
        subprocess.run([exe, src, dst], check=True)
    finally:
        shutil.rmtree(tmp)
