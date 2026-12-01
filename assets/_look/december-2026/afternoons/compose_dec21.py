#!/usr/bin/env python3
"""LOOK only — Dec 21 5pm World Meditation Day, three takes."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

LOOK = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[4]
LOGO = ROOT / "config/brand/sacred-ground-logo-circle-transparent.png"
AVENIR = "/System/Library/Fonts/Avenir Next.ttc"

W, H = 1080, 1350
FOOTER_H = 188
PHOTO_H = H - FOOTER_H
CREAM = (245, 236, 214)
INK = (18, 14, 12)
WHITE = (255, 255, 255)
SHADOW = (12, 8, 6)

JOBS = [
    {
        "src": "scenes/a1-dec21-world-sit.jpg",
        "dest": "a-dec21-01-street.jpg",
        "crop_from_top": 0.72,
        "title_y": PHOTO_H - 92,
    },
    {
        "src": "scenes/a2-dec21-earth-sit.jpg",
        "dest": "a-dec21-02-earth.jpg",
        "crop_from_top": 0.35,
        "title_y": PHOTO_H - 88,
    },
    {
        "src": "scenes/a3-dec21-world-room.jpg",
        "dest": "a-dec21-03-room.jpg",
        "crop_from_top": 0.58,
        "title_y": PHOTO_H - 90,
    },
]


def bold(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(AVENIR, size, index=0)


def medium(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(AVENIR, size, index=5)


def fit_cover(im: Image.Image, w: int, h: int, crop_from_top: float) -> Image.Image:
    im = im.convert("RGB")
    scale = max(w / im.width, h / im.height)
    nw, nh = int(im.width * scale + 0.5), int(im.height * scale + 0.5)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - w) // 2
    extra = max(0, nh - h)
    top = int(extra * crop_from_top)
    if top + h > nh:
        top = nh - h
    return im.crop((left, top, left + w, top + h))


def text_width(draw: ImageDraw.ImageDraw, text: str, fnt) -> int:
    box = draw.textbbox((0, 0), text, font=fnt)
    return box[2] - box[0]


def center(draw, y, text, fnt, fill, width=W, stroke=None):
    box = draw.textbbox((0, 0), text, font=fnt)
    x = (width - (box[2] - box[0])) / 2
    y = y - box[1]
    if stroke:
        draw.text((x, y), text, font=fnt, fill=fill, stroke_width=stroke, stroke_fill=SHADOW)
    else:
        draw.text((x, y), text, font=fnt, fill=fill)


def paste_logo(canvas: Image.Image) -> None:
    logo = Image.open(LOGO).convert("RGBA")
    lw = int(W * 0.12)
    logo = logo.resize((lw, lw), Image.Resampling.LANCZOS)
    logo.putalpha(logo.split()[3].point(lambda p: int(p * 0.85)))
    canvas.paste(logo, (18, PHOTO_H - lw - 16), logo)


def footer(canvas: Image.Image) -> None:
    draw = ImageDraw.Draw(canvas)
    y0 = PHOTO_H
    draw.rectangle((0, y0, W, H), fill=CREAM)
    y = y0 + 22
    center(draw, y, "Mon Dec 21  ·  #1 Chicagoland", medium(24), INK)
    y += 36
    center(draw, y, "World Meditation Day", bold(36), INK)
    y += 44
    center(draw, y, "The whole planet takes one breath", bold(24), INK)
    y += 34
    center(draw, y, "shopsacredground.com  ·  847-749-3922", medium(20), INK)


def headline(canvas: Image.Image, title_y: int) -> None:
    draw = ImageDraw.Draw(canvas)
    text = "The whole world sits down."
    fnt = bold(48)
    while text_width(draw, text, fnt) > 980 and fnt.size > 36:
        fnt = bold(fnt.size - 2)
    center(draw, title_y, text, fnt, WHITE, stroke=2)


def compose(job: dict) -> Path:
    src = LOOK / job["src"]
    dest = LOOK / job["dest"]
    photo = fit_cover(Image.open(src), W, PHOTO_H, job["crop_from_top"])
    canvas = Image.new("RGB", (W, H), CREAM)
    canvas.paste(photo, (0, 0))
    headline(canvas, job["title_y"])
    paste_logo(canvas)
    footer(canvas)
    canvas.save(dest, quality=93, optimize=True)
    print(dest.name, dest.stat().st_size)
    return dest


def main() -> None:
    for job in JOBS:
        compose(job)


if __name__ == "__main__":
    main()
