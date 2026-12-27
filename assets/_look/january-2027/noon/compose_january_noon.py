#!/usr/bin/env python3
"""January noon event plates — TEC picture, when, time, booking link, phone.

Look matches the approved Burning Bowl plates. Moon Alchemy stays out.
Nothing here uploads or schedules a post.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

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


def text_size(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont) -> tuple[int, int]:
    box = draw.textbbox((0, 0), text, font=fnt)
    return box[2] - box[0], box[3] - box[1]


def cover(im: Image.Image, w: int, h: int, focus: tuple[float, float] = (0.5, 0.5)) -> Image.Image:
    im = im.convert("RGB")
    scale = max(w / im.width, h / im.height)
    nw, nh = int(im.width * scale + 0.5), int(im.height * scale + 0.5)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    left = int((nw - w) * focus[0])
    top = int((nh - h) * focus[1])
    left = max(0, min(left, nw - w))
    top = max(0, min(top, nh - h))
    return im.crop((left, top, left + w, top + h))


def contain_on_blur(im: Image.Image, w: int, h: int) -> Image.Image:
    im = im.convert("RGB")
    bg = cover(im, w, h).filter(ImageFilter.GaussianBlur(28))
    bg = ImageEnhance.Brightness(bg).enhance(0.72)
    scale = min(w / im.width, h / im.height)
    nw, nh = int(im.width * scale + 0.5), int(im.height * scale + 0.5)
    fitted = im.resize((nw, nh), Image.Resampling.LANCZOS)
    bg.paste(fitted, ((w - nw) // 2, (h - nh) // 2))
    return bg


def band_luma(im: Image.Image, y: int, h: int = 80) -> float:
    crop = im.crop((60, max(0, y), im.width - 60, min(im.height, y + h))).convert("L")
    hist = crop.histogram()
    total = sum(hist) or 1
    return sum(i * n for i, n in enumerate(hist)) / total


def wrap(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for word in words:
        pieces = [word]
        if text_size(draw, word, fnt)[0] > max_w and "/" in word:
            pieces = []
            bit = ""
            for part in word.split("/"):
                trial_bit = part if not bit else f"{bit}/{part}"
                if text_size(draw, trial_bit, fnt)[0] <= max_w:
                    bit = trial_bit
                else:
                    if bit:
                        pieces.append(bit)
                    bit = part
            if bit:
                pieces.append(bit)
        for piece in pieces:
            trial = piece if not cur else f"{cur} {piece}"
            if text_size(draw, trial, fnt)[0] <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = piece
    if cur:
        lines.append(cur)
    return lines or [text]


def center_lines(
    draw: ImageDraw.ImageDraw,
    lines: list[str],
    y: int,
    fnt: ImageFont.FreeTypeFont,
    fill,
    gap: int = 6,
) -> int:
    for line in lines:
        tw, th = text_size(draw, line, fnt)
        draw.text(((W - tw) / 2, y), line, font=fnt, fill=fill)
        y += th + gap
    return y


def highlight_link(draw: ImageDraw.ImageDraw, text: str, y: int, fill, size: int = 28) -> int:
    fnt = font(AVENIR, size, 0)
    lines = wrap(draw, text, fnt, 980)
    for line in lines:
        tw, th = text_size(draw, line, fnt)
        x = (W - tw) / 2
        draw.text((x, y), line, font=fnt, fill=fill)
        draw.line((x, y + th + 5, x + tw, y + th + 5), fill=fill, width=4)
        y += th + 12
    return y


def paste_logo(canvas: Image.Image, y: int) -> None:
    logo = Image.open(LOGO).convert("RGBA")
    side = int(W * 0.12)
    logo = logo.resize((side, side), Image.Resampling.LANCZOS)
    alpha = logo.getchannel("A").point(lambda a: int(a * 0.86))
    logo.putalpha(alpha)
    canvas.paste(logo, (28, y), logo)


def footer(canvas: Image.Image, photo_h: int = PHOTO_H) -> None:
    foot = ImageDraw.Draw(canvas)
    fy = photo_h + 18
    def center(text: str, y: int, fnt, fill) -> None:
        tw, _ = text_size(foot, text, fnt)
        foot.text(((W - tw) / 2, y), text, font=fnt, fill=fill)
    center("Chicagoland’s #1 Crystal Shop & Holistic Center", fy, font(AVENIR, 24, 2), INK)
    center("shopsacredground.com", fy + 46, font(AVENIR, 30, 0), INK)
    center("847-749-3922", fy + 92, font(AVENIR, 30, 0), INK)


def footer_with_booking(canvas: Image.Image, photo_h: int, spec: dict) -> None:
    """Flyer already tells the story. Booking link and phone sit in the cream band."""
    foot = ImageDraw.Draw(canvas)
    y = photo_h + 14

    def center(text: str, yy: int, fnt, fill) -> int:
        tw, th = text_size(foot, text, fnt)
        foot.text(((W - tw) / 2, yy), text, font=fnt, fill=fill)
        return th

    if spec.get("footer_when"):
        center(spec["footer_when"], y, font(AVENIR, 26, 0), INK)
        y += 34
    center(spec.get("lead", "Book online"), y, font(AVENIR, 22, 2), INK)
    y += 28
    link_font = font(AVENIR, spec.get("link_size", 24), 0)
    for line in wrap(foot, spec["link"], link_font, 1000):
        tw, th = text_size(foot, line, link_font)
        x = (W - tw) / 2
        foot.text((x, y), line, font=link_font, fill=INK)
        foot.line((x, y + th + 3, x + tw, y + th + 3), fill=INK, width=3)
        y += th + 8
    center("Or call  847-749-3922", y + 2, font(AVENIR, 24, 0), INK)


def prepare_photo(spec: dict) -> Image.Image:
    src = Image.open(REFS / spec["ref"]).convert("RGB")
    if spec.get("crop_box"):
        src = src.crop(spec["crop_box"])
    if spec.get("crop_bottom"):
        cut = int(src.height * spec["crop_bottom"])
        src = src.crop((0, 0, src.width, src.height - cut))
    if spec.get("fit") == "contain":
        photo = contain_on_blur(src, W, PHOTO_H)
    elif spec.get("fit") == "white":
        photo = Image.new("RGB", (W, PHOTO_H), (255, 255, 255))
        emblem = src.copy()
        emblem.thumbnail((760, 760), Image.Resampling.LANCZOS)
        photo.paste(emblem, ((W - emblem.width) // 2, 150))
    else:
        photo = cover(src, W, PHOTO_H, spec.get("focus", (0.5, 0.45)))
    photo = ImageEnhance.Color(photo).enhance(1.05)
    return photo


def retitle_craft(photo: Image.Image) -> Image.Image:
    """The calendar picture still says Sacred Creations. Paint Crafting with Intention."""
    # Soften the old title band, then set the new name in the same cream script area.
    band = photo.crop((140, 250, 940, 620)).filter(ImageFilter.GaussianBlur(22))
    photo.paste(band, (140, 250))
    return photo


def compose_flyer(spec: dict) -> Path:
    """Keep the calendar flyer intact. Add only the booking link and phone."""
    footer_h = spec.get("footer_h", 250)
    photo_h = H - footer_h
    src = Image.open(REFS / spec["ref"]).convert("RGB")
    if spec.get("crop_box"):
        src = src.crop(spec["crop_box"])
    if spec.get("crop_bottom"):
        cut = int(src.height * spec["crop_bottom"])
        src = src.crop((0, 0, src.width, src.height - cut))
    canvas = Image.new("RGB", (W, H), CREAM)
    header_h = 150
    fitted = src.copy()
    fitted.thumbnail((W - 48, photo_h - header_h - 16), Image.Resampling.LANCZOS)
    top = header_h + max(0, (photo_h - header_h - fitted.height) // 2)
    canvas.paste(fitted, ((W - fitted.width) // 2, top))
    paste_logo(canvas, 16)
    draw = ImageDraw.Draw(canvas)
    camp = spec["campaign"]
    camp_font = font(SNELL, 40)
    tw, _ = text_size(draw, camp, camp_font)
    draw.text((W - tw - 36, 48), camp, font=camp_font, fill=INK)
    footer_with_booking(canvas, photo_h, spec)
    dest = OUT / spec["file"]
    canvas.save(dest, "JPEG", quality=92, optimize=True)
    return dest


def compose(spec: dict) -> Path:
    if spec.get("flyer"):
        return compose_flyer(spec)
    photo = prepare_photo(spec)
    canvas = Image.new("RGB", (W, H), CREAM)
    canvas.paste(photo, (0, 0))
    draw = ImageDraw.Draw(canvas)

    title_y = spec["title_y"]
    link_y = spec["link_y"]
    title_luma = band_luma(photo, title_y, 160)
    link_luma = band_luma(photo, link_y, 140)
    force_ink = spec.get("ink", False)
    title_fill = INK if force_ink or title_luma >= 140 else WHITE
    accent = INK if force_ink or title_luma >= 140 else GOLD
    link_fill = INK if force_ink or link_luma >= 150 else GOLD
    phone_fill = INK if force_ink or link_luma >= 150 else WHITE

    draw.text((48, 28), spec["campaign"], font=font(SNELL, 56), fill=INK if force_ink or title_luma >= 140 else GOLD)

    y = title_y
    if not spec.get("hide_title"):
        title_font = font(AVENIR, spec.get("title_size", 52), 8)
        y = center_lines(draw, wrap(draw, spec["title"], title_font, 960), y, title_font, title_fill, 4)
        y += 4
    if spec.get("host"):
        y = center_lines(draw, [spec["host"]], y, font(AVENIR, 28, 0), accent, 4)
        y += 6
    y = center_lines(draw, [spec["when"]], y, font(AVENIR, 30, 0), title_fill, 4)
    center_lines(draw, [spec["time"]], y, font(AVENIR, 30, 0), title_fill, 4)

    y = link_y
    lead = spec.get("lead", "Book online")
    y = center_lines(draw, [lead], y, font(AVENIR, 26, 2), link_fill, 4) + 2
    y = highlight_link(draw, spec["link"], y, link_fill, spec.get("link_size", 26))
    center_lines(draw, ["Or call  847-749-3922"], y + 4, font(AVENIR, 28, 0), phone_fill, 4)

    paste_logo(canvas, spec.get("logo_y", 860))
    footer(canvas)
    dest = OUT / spec["file"]
    canvas.save(dest, "JPEG", quality=92, optimize=True)
    return dest


EVENTS = [
    {
        "key": "lisa",
        "ref": "lisa.jpg",
        "fit": "contain",
        "title": "Awaken Your Intuition",
        "host": "with Lisa Maria",
        "when": "Friday, January 8",
        "time": "7:00–8:30 PM",
        "link": "shopsacredground.com/book/lisa-maria-class",
        "title_y": 48,
        "link_y": 800,
        "title_size": 42,
    },
    {
        "key": "spoon",
        "ref": "spoon.jpg",
        "title": "Bend the Spoon, Bend the Mind",
        "host": "with Lita",
        "when": "Saturday, January 9",
        "time": "1:00–2:30 PM",
        "link": "shopsacredground.com/lita-bend-the-spoon",
        "title_y": 36,
        "link_y": 1040,
        "title_size": 36,
        "focus": (0.15, 0.2),
    },
    {
        "key": "sonic",
        "ref": "sonic.jpg",
        "title": "Sonic Fusion",
        "host": "Sound bath with Andre",
        "when": "Saturday, January 9",
        "time": "7:00–8:30 PM",
        "link": "shopsacredground.com/book/andre-sound-healing",
        "title_y": 88,
        "link_y": 980,
        "focus": (0.5, 0.42),
    },
    {
        "key": "spirit14",
        "ref": "spirit.jpg",
        "flyer": True,
        "footer_when": "Thursday, January 14 · Creating Your Spiritual Practice",
        "link": "shopsacredground.com/book/spirit-101",
        "footer_h": 250,
    },
    {
        "key": "craft",
        "ref": "craft.jpg",
        "flyer": True,
        "crop_box": (0, 470, 1536, 1024),
        "footer_when": "Crafting with Intentions · Friday, January 15 · 7:00–8:30 PM",
        "version": "-v2",
        "link": "shopsacredground.com/karen-creations",
        "footer_h": 250,
    },
    {
        "key": "cheryl",
        "ref": "cheryl.jpg",
        "flyer": True,
        "crop_bottom": 0.12,
        "footer_when": "Saturday, January 16 · 1:00–4:30 PM · Cheryl K",
        "link": "shopsacredground.com/book/cheryl-new-year",
        "footer_h": 250,
    },
    {
        "key": "tarot-astro",
        "ref": "tarot-astro.jpg",
        "title": "Tarot & Astrology",
        "host": "with Andre",
        "when": "Sunday, January 17",
        "time": "12:00–2:00 PM",
        "link": "shopsacredground.com/book/tarot-astrology",
        "title_y": 70,
        "link_y": 820,
        "focus": (0.5, 0.28),
    },
    {
        "key": "ednight",
        "ref": "ednight.jpg",
        "title": "Reiki Weave",
        "host": "Free Educational Night · Mary Hoyer",
        "when": "Wednesday, January 20",
        "time": "7:00–8:30 PM",
        "link": "shopsacredground.com/event/free-community-educational-night",
        "lead": "Free · event page",
        "title_y": 70,
        "link_y": 1040,
        "link_size": 22,
        "focus": (0.5, 0.35),
    },
    {
        "key": "tarotheads",
        "ref": "tarotheads.jpg",
        "fit": "white",
        "ink": True,
        "title": "TarotHeads",
        "host": "with Andre · Free",
        "when": "Thursday, January 21",
        "time": "7:00–9:00 PM",
        "link": "shopsacredground.com/event/tarotheads-with-andre-free-community-event-2",
        "lead": "Free · event page",
        "title_y": 860,
        "link_y": 1000,
        "link_size": 20,
    },
    {
        "key": "stillness",
        "ref": "stillness.jpg",
        "flyer": True,
        "footer_when": "Sacred Stillness · Saturday, January 23 · 7:00–8:00 PM · Free",
        "lead": "Free · event page",
        "link": "shopsacredground.com/event/sacred-stillness-a-womens-circle-for-meditation-reflection-connection-love-donations",
        "link_size": 18,
        "footer_h": 280,
    },
    {
        "key": "selenite",
        "ref": "selenite.jpg",
        "flyer": True,
        "footer_when": "Sunday, January 24 · 3:00–5:00 PM",
        "link": "shopsacredground.com/book/selenite-wand",
        "footer_h": 250,
    },
    {
        "key": "genekeys",
        "ref": "genekeys.jpg",
        "title": "Unlocking the Gene Keys",
        "host": "with Kristie · Free",
        "when": "Wednesday, January 27",
        "time": "7:00–8:00 PM",
        "link": "shopsacredground.com/event/unlocking-the-gene-keys-a-free-meetup-with-kristie",
        "lead": "Free · event page",
        "title_y": 70,
        "link_y": 1000,
        "link_size": 20,
        "focus": (0.42, 0.55),
    },
    {
        "key": "spirit28",
        "ref": "spirit.jpg",
        "flyer": True,
        "footer_when": "Thursday, January 28 · Connecting with Your Spirit Team",
        "link": "shopsacredground.com/book/spirit-101",
        "footer_h": 250,
    },
    {
        "key": "circle",
        "ref": "circle.jpg",
        "title": "Circle of Light",
        "host": "The Violet Flame · Tina & Lisa Maria",
        "when": "Friday, January 29",
        "time": "7:00–8:30 PM",
        "link": "shopsacredground.com/book/circle-of-light",
        "title_y": 36,
        "link_y": 1040,
        "focus": (0.08, 0.15),
    },
]


def plates() -> list[dict]:
    out = []
    n = 4
    for event in EVENTS:
        for campaign, tag in (("One week", "one-week"), ("Tomorrow", "tomorrow")):
            spec = dict(event)
            spec["campaign"] = campaign
            spec["file"] = f"{n:02d}-{event['key']}-{tag}{event.get('version', '')}.jpg"
            out.append(spec)
            n += 1
    return out


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for spec in plates():
        print(compose(spec))
