#!/usr/bin/env python3
"""Noon event plates — TEC picture plus when, time, booking link, and phone."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
REFS = HERE / "refs"
OUT = HERE / "SEE-THESE"
LOGO = ROOT / "config/brand/sacred-ground-logo-circle-transparent.png"

W, H = 1080, 1350
FOOTER_H = 200
PHOTO_H = H - FOOTER_H
CREAM = (245, 236, 214)
INK = (18, 14, 12)
GOLD = (238, 191, 42)
WHITE = (255, 252, 245)

AVENIR = "/System/Library/Fonts/Avenir Next.ttc"
SNELL = "/System/Library/Fonts/Supplemental/SnellRoundhand.ttc"


def font(path: str, size: int, index: int = 0) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size, index=index)


def cover(im: Image.Image, w: int, h: int) -> Image.Image:
    im = im.convert("RGB")
    scale = max(w / im.width, h / im.height)
    nw, nh = int(im.width * scale + 0.5), int(im.height * scale + 0.5)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - w) // 2
    top = (nh - h) // 2
    return im.crop((left, top, left + w, top + h))


def text_size(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont) -> tuple[int, int]:
    box = draw.textbbox((0, 0), text, font=fnt)
    return box[2] - box[0], box[3] - box[1]


def center(draw: ImageDraw.ImageDraw, text: str, y: int, fnt: ImageFont.FreeTypeFont, fill) -> int:
    tw, th = text_size(draw, text, fnt)
    draw.text(((W - tw) / 2, y), text, font=fnt, fill=fill)
    return th


def highlight_link(draw: ImageDraw.ImageDraw, text: str, y: int, fill) -> int:
    fnt = font(AVENIR, 30, 0)
    tw, th = text_size(draw, text, fnt)
    x = (W - tw) / 2
    draw.text((x, y), text, font=fnt, fill=fill)
    draw.line((x, y + th + 6, x + tw, y + th + 6), fill=fill, width=4)
    return th + 10


def paste_logo(canvas: Image.Image) -> None:
    logo = Image.open(LOGO).convert("RGBA")
    side = int(W * 0.12)
    logo = logo.resize((side, side), Image.Resampling.LANCZOS)
    alpha = logo.getchannel("A").point(lambda a: int(a * 0.86))
    logo.putalpha(alpha)
    canvas.paste(logo, (28, PHOTO_H - side - 18), logo)


def footer(canvas: Image.Image) -> None:
    foot = ImageDraw.Draw(canvas)
    fy = PHOTO_H + 22
    center(foot, "Chicagoland’s #1 Crystal Shop & Holistic Center", fy, font(AVENIR, 26, 2), INK)
    center(foot, "shopsacredground.com", fy + 52, font(AVENIR, 32, 0), INK)
    center(foot, "847-749-3922", fy + 104, font(AVENIR, 32, 0), INK)


def compose_burning(spec: dict) -> Path:
    photo = cover(Image.open(REFS / "burning-bowl.jpg"), W, PHOTO_H)
    photo = ImageEnhance.Color(photo).enhance(1.06)
    canvas = Image.new("RGB", (W, H), CREAM)
    canvas.paste(photo, (0, 0))
    draw = ImageDraw.Draw(canvas)

    draw.text((48, 28), spec["campaign"], font=font(SNELL, 58), fill=GOLD)
    y = 96
    y += center(draw, "Burning Bowl", y, font(AVENIR, 64, 8), WHITE) + 6
    y += center(draw, "with Karen", y, font(AVENIR, 34, 0), GOLD) + 16
    y += center(draw, "Saturday, January 2", y, font(AVENIR, 36, 0), WHITE) + 8
    center(draw, "2:00–4:30 PM", y, font(AVENIR, 36, 0), WHITE)

    y = 996
    y += center(draw, "Book online", y, font(AVENIR, 28, 2), GOLD) + 4
    y += highlight_link(draw, "shopsacredground.com/karen-burning-bowl", y, GOLD) + 8
    center(draw, "Or call  847-749-3922", y, font(AVENIR, 30, 0), WHITE)

    logo = Image.open(LOGO).convert("RGBA")
    side = int(W * 0.12)
    logo = logo.resize((side, side), Image.Resampling.LANCZOS)
    alpha = logo.getchannel("A").point(lambda a: int(a * 0.86))
    logo.putalpha(alpha)
    canvas.paste(logo, (28, 860), logo)
    footer(canvas)
    dest = OUT / spec["file"]
    canvas.save(dest, "JPEG", quality=92, optimize=True)
    return dest


def compose_moon(spec: dict) -> Path:
    photo = cover(Image.open(REFS / "moon-alchemy.jpg"), W, PHOTO_H)
    photo = ImageEnhance.Color(photo).enhance(1.06)
    canvas = Image.new("RGB", (W, H), CREAM)
    canvas.paste(photo, (0, 0))
    draw = ImageDraw.Draw(canvas)

    y = 8
    y += center(draw, "Book online", y, font(AVENIR, 28, 2), GOLD) + 4
    highlight_link(draw, "shopsacredground.com/book/jeniffer-moon-masterclass", y, GOLD)

    y = 186
    y += center(draw, "One week", y, font(SNELL, 52), GOLD) + 2
    y += center(draw, "Moon Alchemy", y, font(AVENIR, 56, 8), WHITE) + 2
    y += center(draw, "with Jeniffer", y, font(AVENIR, 30, 0), GOLD) + 8
    center(draw, "Monday, January 4  ·  7:00–10:00 PM", y, font(AVENIR, 30, 0), WHITE)

    paste_logo(canvas)
    footer(canvas)
    dest = OUT / spec["file"]
    canvas.save(dest, "JPEG", quality=92, optimize=True)
    return dest


PLATES = [
    {"file": "01-burning-bowl-one-week.jpg", "campaign": "One week", "kind": "burning"},
    {"file": "02-moon-alchemy-one-week.jpg", "campaign": "One week", "kind": "moon"},
    {"file": "03-burning-bowl-tomorrow.jpg", "campaign": "Tomorrow", "kind": "burning"},
]


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for spec in PLATES:
        dest = compose_burning(spec) if spec["kind"] == "burning" else compose_moon(spec)
        print(dest)
