#!/usr/bin/env python3
"""LOOK only — ten December 5pm plates. Do not upload. Do not wire."""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))

from marketing.type_contrast import darkest_type_y, type_fill_for_band

LOOK = Path(__file__).resolve().parent
SCENES = LOOK / "scenes"
LOGO = ROOT / "config/brand/sacred-ground-logo-circle-transparent.png"
AVENIR = "/System/Library/Fonts/Avenir Next.ttc"

W, H = 1080, 1350
FOOTER_H = 188
PHOTO_H = H - FOOTER_H
CREAM = (245, 236, 214)
INK = (18, 14, 12)
SHADOW = (12, 8, 6)

JOBS = [
    {
        "src": "a-dec4.jpg",
        "dest": "a-dec4-first-flame.jpg",
        "headline": "Night one.",
        "date": "Fri Dec 4  ·  #1 Chicagoland",
        "theme": "First Night",
        "sub": "Hanukkah begins tonight",
        "crop_from_top": 0.12,
    },
    {
        "src": "a-dec6.jpg",
        "dest": "a-dec6-oil.jpg",
        "headline": "The oil is still going.",
        "date": "Sun Dec 6  ·  #1 Chicagoland",
        "theme": "The oil lasts",
        "sub": "Third night of Hanukkah",
        "crop_from_top": 0.18,
    },
    {
        "src": "a-dec8.jpg",
        "dest": "a-dec8-arrow.jpg",
        "headline": "Aim.",
        "date": "Tue Dec 8  ·  #1 Chicagoland",
        "theme": "New Moon in Sagittarius",
        "sub": "Tonight the sky goes dark",
        "crop_from_top": 0.10,
    },
    {
        "src": "a-dec11.jpg",
        "dest": "a-dec11-door.jpg",
        "headline": "Come in.",
        "date": "Fri Dec 11  ·  #1 Chicagoland",
        "theme": "12/12 Portal",
        "sub": "Eighth Night  ·  the door holds",
        "crop_from_top": 0.08,
    },
    {
        "src": "a-dec12.jpg",
        "dest": "a-dec12-portal.jpg",
        "headline": "Step through.",
        "date": "Sat Dec 12  ·  #1 Chicagoland",
        "theme": "12/12 Portal",
        "sub": "Holistic Fair  ·  Geminids night",
        "crop_from_top": 0.20,
    },
    {
        "src": "a-dec13.jpg",
        "dest": "a-dec13-geminids.jpg",
        "headline": "Don't look away.",
        "date": "Sun Dec 13  ·  #1 Chicagoland",
        "theme": "Geminids",
        "sub": "Light What Matters  ·  Lisa Maria",
        "crop_from_top": 0.05,
    },
    {
        "src": "a-dec18.jpg",
        "dest": "a-dec18-yule.jpg",
        "headline": "The wheel turns.",
        "date": "Fri Dec 18  ·  #1 Chicagoland",
        "theme": "Yule",
        "sub": "A Wheel of the Year  ·  Kate",
        "crop_from_top": 0.12,
    },
    {
        "src": "a-dec20-sunseed.jpg",
        "dest": "a-dec20-solstice.jpg",
        "headline": "Hold the longest night.",
        "date": "Sun Dec 20  ·  #1 Chicagoland",
        "theme": "Winter Solstice",
        "sub": "Reiki Share  ·  the light turns",
        "crop_from_top": 0.15,
    },
    {
        "src": "a-dec23.jpg",
        "dest": "a-dec23-moon.jpg",
        "headline": "Full. In Cancer.",
        "date": "Wed Dec 23  ·  #1 Chicagoland",
        "theme": "Full Moon in Cancer",
        "sub": "Supermoon  ·  Tina",
        "crop_from_top": 0.10,
    },
    {
        "src": "a-dec31.jpg",
        "dest": "a-dec31-fire.jpg",
        "headline": "Leave it in the fire.",
        "date": "Thu Dec 31  ·  #1 Chicagoland",
        "theme": "Year-End Release",
        "sub": "Come as you are",
        "crop_from_top": 0.18,
    },
]

JOBS_NEXT = [
    {
        "src": "a-dec2.jpg",
        "dest": "a-dec2-runes.jpg",
        "headline": "Walk between them.",
        "date": "Wed Dec 2  ·  #1 Chicagoland",
        "theme": "Tina  ·  Karen",
        "sub": "Runes · Reiki  ·  Soul Alignment",
        "crop_from_top": 0.12,
    },
    {
        "src": "a-dec3.jpg",
        "dest": "a-dec3-taichi.jpg",
        "headline": "This is the form.",
        "date": "Thu Dec 3  ·  #1 Chicagoland",
        "theme": "Sherry  ·  Tai Chi",
        "sub": "Adie  ·  Linn",
        "crop_from_top": 0.08,
    },
    {
        "src": "a-dec5.jpg",
        "dest": "a-dec5-two-flames.jpg",
        "headline": "Two lights.",
        "date": "Sat Dec 5  ·  #1 Chicagoland",
        "theme": "Second Night",
        "sub": "Melissa  ·  Adie  ·  Robert Cards",
        "crop_from_top": 0.06,
        "headline_y_frac": 0.72,
    },
    {
        "src": "a-dec7.jpg",
        "dest": "a-dec7-dreidel.jpg",
        "headline": "One dreidel is enough.",
        "date": "Mon Dec 7  ·  #1 Chicagoland",
        "theme": "Fourth Night",
        "sub": "Lisa Maria  ·  Karen",
        "crop_from_top": 0.10,
    },
    {
        "src": "a-dec9.jpg",
        "dest": "a-dec9-circle.jpg",
        "headline": "Sit in the dark together.",
        "date": "Wed Dec 9  ·  #1 Chicagoland",
        "theme": "Women's Circle",
        "sub": "Tina  ·  Karen",
        "crop_from_top": 0.0,
    },
    {
        "src": "a-dec10.jpg",
        "dest": "a-dec10-saturn.jpg",
        "headline": "Saturn, on her.",
        "date": "Thu Dec 10  ·  #1 Chicagoland",
        "theme": "Saturn Direct",
        "sub": "Sherry  ·  Adie  ·  Rose",
        "crop_from_top": 0.92,
    },
    {
        "src": "a-dec16.jpg",
        "dest": "a-dec16-class.jpg",
        "headline": "The sky came to class.",
        "date": "Wed Dec 16  ·  #1 Chicagoland",
        "theme": "Educational Night",
        "sub": "Tina  ·  Karen",
        "crop_from_top": 0.16,
    },
    {
        "src": "a-dec22.jpg",
        "dest": "a-dec22-mountain.jpg",
        "headline": "Capricorn. In person.",
        "date": "Tue Dec 22  ·  #1 Chicagoland",
        "theme": "Capricorn Season",
        "sub": "Robert Cards  ·  Meditation",
        "crop_from_top": 0.10,
    },
    {
        "src": "a-dec24.jpg",
        "dest": "a-dec24-bell.jpg",
        "headline": "Hear that?",
        "date": "Thu Dec 24  ·  #1 Chicagoland",
        "theme": "Christmas Eve",
        "sub": "Come as you are",
        "crop_from_top": 0.10,
    },
    {
        "src": "a-dec30.jpg",
        "dest": "a-dec30-hourglass.jpg",
        "headline": "Out it goes.",
        "date": "Wed Dec 30  ·  #1 Chicagoland",
        "theme": "Tina",
        "sub": "The year turns",
        "crop_from_top": 0.08,
    },
]

JOBS_REST = [
    {
        "src": "a-dec1.jpg",
        "dest": "a-dec1-hush.jpg",
        "headline": "Quiet enough to hear.",
        "date": "Tue Dec 1  ·  #1 Chicagoland",
        "theme": "Amber  ·  Robert Cards",
        "sub": "Meditation",
        "crop_from_top": 0.12,
        "headline_y_frac": 0.78,
    },
    {
        "src": "a-dec14.jpg",
        "dest": "a-dec14-cup.jpg",
        "headline": "A star in the cup.",
        "date": "Mon Dec 14  ·  #1 Chicagoland",
        "theme": "Lisa Maria  ·  Lori",
        "sub": "Geminids linger",
        "crop_from_top": 0.10,
    },
    {
        "src": "a-dec15.jpg",
        "dest": "a-dec15-gong.jpg",
        "headline": "Don't strike it.",
        "date": "Tue Dec 15  ·  #1 Chicagoland",
        "theme": "Amber  ·  Robert Cards",
        "sub": "Meditation",
        "crop_from_top": 0.08,
    },
    {
        "src": "a-dec17.jpg",
        "dest": "a-dec17-koi.jpg",
        "headline": "Slow is the power.",
        "date": "Thu Dec 17  ·  #1 Chicagoland",
        "theme": "Sherry  ·  Tai Chi",
        "sub": "Adie  ·  Renee",
        "crop_from_top": 0.12,
    },
    {
        "src": "a-dec19.jpg",
        "dest": "a-dec19-weathers.jpg",
        "headline": "Three weathers. One table.",
        "date": "Sat Dec 19  ·  #1 Chicagoland",
        "theme": "Melissa  ·  Adie  ·  Robert Cards",
        "sub": "Shaman · Medium",
        "crop_from_top": 0.10,
    },
    {
        "src": "a-dec26.jpg",
        "dest": "a-dec26-forest.jpg",
        "headline": "The tree went back to forest.",
        "date": "Sat Dec 26  ·  #1 Chicagoland",
        "theme": "Adie  ·  Robert Cards",
        "sub": "The day after",
        "crop_from_top": 0.12,
    },
    {
        "src": "a-dec27.jpg",
        "dest": "a-dec27-braid.jpg",
        "headline": "Climb the braid.",
        "date": "Sun Dec 27  ·  #1 Chicagoland",
        "theme": "Mary  ·  Janel",
        "sub": "Energy  ·  Insight",
        "crop_from_top": 0.10,
    },
    {
        "src": "a-dec28.jpg",
        "dest": "a-dec28-weather.jpg",
        "headline": "Weather, not wings.",
        "date": "Mon Dec 28  ·  #1 Chicagoland",
        "theme": "Lisa Maria  ·  Linn",
        "sub": "Astrology  ·  Angels",
        "crop_from_top": 0.08,
    },
    {
        "src": "a-dec29.jpg",
        "dest": "a-dec29-honey.jpg",
        "headline": "The room is honey.",
        "date": "Tue Dec 29  ·  #1 Chicagoland",
        "theme": "Amber  ·  Robert Cards",
        "sub": "Meditation",
        "crop_from_top": 0.10,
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


def footer(canvas: Image.Image, job: dict) -> None:
    draw = ImageDraw.Draw(canvas)
    y0 = PHOTO_H
    draw.rectangle((0, y0, W, H), fill=CREAM)
    y = y0 + 22
    center(draw, y, job["date"], medium(24), INK)
    y += 36
    center(draw, y, job["theme"], bold(36), INK)
    y += 44
    center(draw, y, job["sub"], bold(24), INK)
    y += 34
    center(draw, y, "shopsacredground.com  ·  847-749-3922", medium(20), INK)


def headline(canvas: Image.Image, photo: Image.Image, text: str, y_frac: float | None = None) -> None:
    draw = ImageDraw.Draw(canvas)
    fnt = bold(48)
    while text_width(draw, text, fnt) > 980 and fnt.size > 36:
        fnt = bold(fnt.size - 2)
    if y_frac is None:
        y = darkest_type_y(photo, line_h=96, bottom_pad=170)
    else:
        y = int((PHOTO_H - 96) * y_frac)
    fill = type_fill_for_band(photo, y, 96)
    center(draw, y, text, fnt, fill)


def compose(job: dict) -> Path:
    photo = fit_cover(Image.open(SCENES / job["src"]), W, PHOTO_H, job["crop_from_top"])
    canvas = Image.new("RGB", (W, H), CREAM)
    canvas.paste(photo, (0, 0))
    headline(canvas, photo, job["headline"], job.get("headline_y_frac"))
    paste_logo(canvas)
    footer(canvas, job)
    dest = LOOK / job["dest"]
    canvas.save(dest, quality=93, optimize=True)
    print(dest)
    return dest


def main() -> None:
    if "--rest" in sys.argv:
        jobs = JOBS_REST
    elif "--next" in sys.argv:
        jobs = JOBS_NEXT
    else:
        jobs = JOBS
    for job in jobs:
        compose(job)


if __name__ == "__main__":
    main()
