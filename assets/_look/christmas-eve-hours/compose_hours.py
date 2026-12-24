#!/usr/bin/env python3
"""Christmas Eve hours plate. Founder pick: North Pole landing still.

Open till 3 PM. Cream footer. Nothing here uploads or publishes.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SRC = HERE / "landing.jpg"
OUT = HERE / "sg-christmas-eve-open-till-3.jpg"
LOGO = ROOT / "config/brand/sacred-ground-logo-circle-transparent.png"

W, H = 1080, 1350
FOOTER_H = 188
PHOTO_H = H - FOOTER_H
CREAM = (245, 236, 214)
INK = (18, 14, 12)
GOLD = (238, 191, 42)

AVENIR = "/System/Library/Fonts/Avenir Next.ttc"
SNELL = "/System/Library/Fonts/Supplemental/SnellRoundhand.ttc"


def font(path: str, size: int, index: int = 0) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size, index=index)


def text_size(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont) -> tuple[int, int]:
    box = draw.textbbox((0, 0), text, font=fnt)
    return box[2] - box[0], box[3] - box[1]


def cover(im: Image.Image, w: int, h: int, focus: tuple[float, float]) -> Image.Image:
    im = im.convert("RGB")
    scale = max(w / im.width, h / im.height)
    nw, nh = int(im.width * scale + 0.5), int(im.height * scale + 0.5)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    left = int((nw - w) * focus[0])
    top = int((nh - h) * focus[1])
    left = max(0, min(left, nw - w))
    top = max(0, min(top, nh - h))
    return im.crop((left, top, left + w, top + h))


def contain_full(im: Image.Image, w: int, h: int) -> tuple[Image.Image, int, int, int, int]:
    """Keep the whole landing still so Kobi stays in frame. Fill 4:5 with a blur of the same art."""
    im = im.convert("RGB")
    bg = cover(im, w, h, (0.5, 0.35)).filter(ImageFilter.GaussianBlur(28))
    bg = ImageEnhance.Brightness(bg).enhance(0.62)
    scale = min(w / im.width, h / im.height)
    nw, nh = int(im.width * scale + 0.5), int(im.height * scale + 0.5)
    fitted = im.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (w - nw) // 2
    top = (h - nh) // 2
    bg.paste(fitted, (left, top))
    return bg, left, top, nw, nh


def centered(draw: ImageDraw.ImageDraw, text: str, y: int, fnt: ImageFont.FreeTypeFont, fill) -> int:
    tw, th = text_size(draw, text, fnt)
    draw.text(((W - tw) / 2, y), text, font=fnt, fill=fill)
    return th


def paste_logo(canvas: Image.Image, y: int) -> None:
    logo = Image.open(LOGO).convert("RGBA")
    side = int(W * 0.12)
    logo = logo.resize((side, side), Image.Resampling.LANCZOS)
    alpha = logo.getchannel("A").point(lambda a: int(a * 0.86))
    logo.putalpha(alpha)
    canvas.paste(logo, (28, y), logo)


def main() -> None:
    # Whole still: Deneene, Luca, Kobi, and Santa's barn. Type sits on the night sky.
    photo, left, top, nw, nh = contain_full(Image.open(SRC), W, PHOTO_H)
    canvas = Image.new("RGB", (W, H), CREAM)
    canvas.paste(photo, (0, 0))
    draw = ImageDraw.Draw(canvas)

    y = top + 22
    draw.text((left + 28, y), "Christmas Eve", font=font(SNELL, 52), fill=GOLD)
    y += 64
    draw.text((left + 28, y), "OPEN TILL 3 PM", font=font(AVENIR, 40, index=0), fill=GOLD)
    y += 50
    draw.text((left + 28, y), "Arlington Heights", font=font(AVENIR, 22, index=5), fill=GOLD)

    paste_logo(canvas, PHOTO_H - int(W * 0.12) - 22)

    draw.rectangle((0, PHOTO_H, W, H), fill=CREAM)
    fy = PHOTO_H + 22
    fy += centered(draw, "Thu Dec 24  ·  #1 Chicagoland", fy, font(AVENIR, 24, index=5), INK) + 10
    fy += centered(draw, "Open till 3 PM", fy, font(AVENIR, 36, index=0), INK) + 10
    centered(draw, "shopsacredground.com  ·  847-749-3922", fy, font(AVENIR, 20, index=5), INK)

    canvas.save(OUT, "JPEG", quality=92, optimize=True)
    print(OUT, canvas.size)


if __name__ == "__main__":
    main()
