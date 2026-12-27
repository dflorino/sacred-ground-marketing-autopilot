#!/usr/bin/env python3
"""January list flyers with a short header, no bottom art, and larger type.

Writes review copies only. The live 5pm rotation is wired in
config/afternoon_spotlight_plates.json and must be pushed to GitHub main.
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from refresh_from_originals import CREAM, GOLD, REFS, avenir, pad_4x5

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = HERE.parent / "SEE-THESE"
LOGO = ROOT / "config/brand/sacred-ground-logo-circle-transparent.png"

INK = (250, 244, 232)
SOFT = (232, 214, 186)
DARK = (8, 5, 14)

PRACTITIONERS = [
    ("Adie", "Jan 2, 7, 9, 14, 16, 21, 23, 28, 30", "Tarot Readings"),
    ("Amber", "Dec 29 · Jan 5, 12, 19, 26", "Customized Therapeutic Massage"),
    ("Andre", "Jan 9, 17, 21, 22", "Tarot · Sound Bath · TarotHeads"),
    ("Eve", "Jan 14, 28 · private sessions", "Spirit 101 · Frequency Reset · Reiki"),
    ("Janel", "Dec 27 · Jan 3, 10, 24, 31", "Akashic Records · Angel Card Readings"),
    ("Karen", "Jan 2, 15", "Reiki · Akashic · Burning Bowl · Crafting with Intentions"),
    ("Kate", "Call for private sessions", "Chakra · Sound · Shamanic Healing"),
    ("Kristie", "Jan 27", "Gene Keys"),
    ("Linn", "Dec 28", "Astrology · Angel Communication"),
    ("Lisa Maria", "Dec 28 · Jan 8, 11, 15, 18", "Intuitive Tarot · Somatic Healing"),
    ("Lita", "Jan 4, 9", "Bend the Spoon · Reiki"),
    ("Lori", "Jan 7, 8, 9", "Intuitive Mediumship"),
    ("Mary", "Dec 27 · Jan 3", "Reiki · Cranial Sacral · Intuitive Guidance"),
    ("Mary Hoyer", "Jan 20", "Reiki Weave · Educational Night"),
    ("Melissa", "Call for private sessions", "Shaman · Medium"),
    ("Renee", "Jan 7, 15, 21", "Community Reiki · Love Donations"),
    ("Robert", "Dec 29 · Jan 2, 5, 9, 12, 16, 19, 23, 26, 30", "Keeper of the Cards · Traditional 52-card readings"),
    ("Rose", "Jan 3, 14, 16, 27, 30", "Reiki with Ankh & Archangel Energies"),
    ("Tina", "Dec 30 · Jan 6, 13, 22, 23, 29", "Intuitive Tarot · Runes · Reiki"),
]

SPECIAL = [
    ("02", "Burning Bowl Ceremony", "Karen  ·  2–4:30 PM"),
    ("09", "Bend the Spoon, Bend the Mind", "Lita  ·  1–2:30 PM"),
    ("14 + 28", "Spirit 101: Spiritual Connection", "Eve  ·  7–9 PM  ·  Five-class series"),
    ("15", "Crafting with Intentions", "Karen  ·  7–8:30 PM"),
    ("16", "New Year Empowerment", "Cheryl K  ·  1–4:30 PM"),
    ("17", "Tarot & Astrology: Part 2", "Andre  ·  12–2 PM"),
    ("20", "Reiki Weave: Educational Night", "Mary Hoyer  ·  7–8:30 PM  ·  FREE"),
    ("24", "Selenite Wand Workshop", "Jill & Lauren  ·  3–5 PM"),
    ("27", "Unlocking the Gene Keys", "Kristie  ·  7–8 PM  ·  FREE"),
    ("29", "Circle of Light: The Violet Flame", "Tina & Lisa Maria  ·  7–8:30 PM"),
]

REGULAR = [
    ("Community Meditation", "Tuesdays · 7–8 PM", "Dec 29 · Jan 5, 12, 19, 26", "FREE"),
    ("Tai Chi Gung with Sherry", "Thursdays · 12–1 PM", "Jan 7, 14, 21, 28", ""),
    ("Reiki with Renee", "Community appointments · 5–8 PM", "Jan 7, 15, 21", "LOVE DONATIONS"),
    ("TarotHeads with Andre", "7–9 PM", "Jan 21", "FREE"),
    ("Reiki Share", "3–5 PM", "Jan 17", "FREE"),
    ("Awaken Your Intuition", "Lisa Maria · 7–8:30 PM", "Jan 8", ""),
    ("Sonic Fusion Sound Bath", "Andre · 7–8:30 PM", "Jan 9", ""),
    ("Crafting with Intention", "Karen · 7–8:30 PM", "Jan 15", ""),
    ("Community Educational Night", "Mary Hoyer · Reiki Weave · 7–8:30 PM", "Jan 20", "FREE"),
    ("Sacred Stillness with Tina", "Women's circle · 7–8 PM", "Jan 23", "FREE"),
]


def text_w(draw: ImageDraw.ImageDraw, text: str, font) -> int:
    box = draw.textbbox((0, 0), text, font=font)
    return box[2] - box[0]


def text_h(draw: ImageDraw.ImageDraw, text: str, font) -> int:
    box = draw.textbbox((0, 0), text, font=font)
    return box[3] - box[1]


def wrap_keeping_time(draw: ImageDraw.ImageDraw, text: str, font, width: int) -> list[str]:
    """Keep a clock time on one line. Break before it when the full line will not fit."""
    if text_w(draw, text, font) <= width:
        return [text]
    if " · " in text:
        head, tail = text.rsplit(" · ", 1)
        if any(token in tail for token in ("PM", "AM", "pm", "am")):
            lines = wrap(draw, head, font, width)
            lines.extend(wrap(draw, tail, font, width))
            return lines
    return wrap(draw, text, font, width)


def wrap(draw: ImageDraw.ImageDraw, text: str, font, width: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if not cur or text_w(draw, trial, font) <= width:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines or [""]


def cover_from(plate: Image.Image, top: int) -> Image.Image:
    """Keep the cosmic header. Give the list a quiet dark field, with a short fade."""
    band = plate.crop((0, top, plate.width, plate.height)).filter(ImageFilter.GaussianBlur(22))
    dark = Image.new("RGB", band.size, DARK)
    covered = Image.blend(band, dark, 0.82)
    fade = 28
    for i in range(fade):
        mix = i / fade
        row = Image.blend(band.crop((0, i, band.width, i + 1)), covered.crop((0, i, covered.width, i + 1)), mix)
        covered.paste(row, (0, i))
    plate.paste(covered, (0, top))
    return plate


def paste_logo(plate: Image.Image) -> None:
    mark = Image.open(LOGO).convert("RGBA")
    size = int(plate.width * 0.11)
    mark = mark.resize((size, size), Image.Resampling.LANCZOS)
    alpha = mark.getchannel("A").point(lambda v: int(v * 0.86))
    mark.putalpha(alpha)
    plate.paste(mark, (28, plate.height - size - 22), mark)


def center(draw: ImageDraw.ImageDraw, text: str, font, y: int, fill, width: int = 1080) -> None:
    draw.text(((width - text_w(draw, text, font)) // 2, y), text, font=font, fill=fill)


def practitioner_plate(rows: list[tuple[str, str, str]], filename: str, span: str) -> Path:
    plate = cover_from(pad_4x5(Image.open(REFS / "practitioners.jpg").convert("RGB")), 202)
    draw = ImageDraw.Draw(plate)

    center(draw, "Dates still ahead", avenir(42, "bold"), 214, GOLD)
    center(draw, "Personal guidance  ·  Balance  ·  Connection", avenir(24, "medium"), 264, SOFT)
    center(draw, "January 2027", avenir(30, "bold"), 296, CREAM)
    center(draw, span, avenir(22, "demi"), 334, GOLD)
    center(draw, "Chicagoland’s #1 Crystal Shop", avenir(20, "demi"), 362, GOLD)

    rows = sorted(rows, key=lambda row: row[0].lower())
    mid = (len(rows) + 1) // 2
    columns = (rows[:mid], rows[mid:])
    name_font = avenir(46, "bold")
    craft_font = avenir(30, "demi")
    date_font = avenir(34, "bold")
    col_w = 508
    lefts = (28, 548)
    top = 396
    bottom = 1186
    name_step = 52
    craft_step = 36
    date_step = 40

    def row_height(name: str, dates: str, craft: str) -> int:
        craft_lines = wrap(draw, craft, craft_font, col_w)
        date_lines = wrap(draw, dates, date_font, col_w)
        return name_step + len(craft_lines) * craft_step + len(date_lines) * date_step + 8

    for rows_in_col, x in zip(columns, lefts):
        heights = [row_height(*row) for row in rows_in_col]
        spare = bottom - top - sum(heights)
        gap = max(6, spare // max(1, len(rows_in_col)))
        y = top
        for (name, dates, craft), height in zip(rows_in_col, heights):
            draw.text((x, y), name, font=name_font, fill=CREAM)
            cy = y + name_step
            for line in wrap(draw, craft, craft_font, col_w):
                draw.text((x, cy), line, font=craft_font, fill=INK)
                cy += craft_step
            for line in wrap(draw, dates, date_font, col_w):
                draw.text((x, cy), line, font=date_font, fill=GOLD)
                cy += date_step
            y += height + gap

    center(draw, "Find the session that speaks to you", avenir(32, "bold"), 1200, GOLD)
    center(draw, "shopsacredground.com   ·   847-749-3922", avenir(28, "demi"), 1244, CREAM)
    paste_logo(plate)
    out = OUT / filename
    plate.save(out, "JPEG", quality=93)
    return out


def event_plate(kind: str) -> Path:
    ref = "special.jpg" if kind == "special" else "regular.jpg"
    plate = cover_from(pad_4x5(Image.open(REFS / ref).convert("RGB")), 224)
    draw = ImageDraw.Draw(plate)
    if kind == "special":
        center(draw, "January 2027", avenir(40, "bold"), 236, CREAM)
        center(draw, "Special workshops and classes", avenir(26, "demi"), 286, GOLD)
        rows = SPECIAL
        title_font = avenir(32, "bold")
        meta_font = avenir(30, "bold")
        date_font = avenir(34, "bold")
        half = (len(rows) + 1) // 2
        left_rows, right_rows = rows[:half], rows[half:]
        top = 342
        bottom = 1124
        filename = "06c-special-calendar-checked.jpg"
    else:
        center(draw, "January 2027", avenir(40, "bold"), 236, CREAM)
        center(draw, "Weekly and regular offerings", avenir(26, "demi"), 286, GOLD)
        rows = REGULAR
        title_font = avenir(34, "bold")
        meta_font = avenir(32, "bold")
        date_font = avenir(34, "bold")
        left_rows, right_rows = rows[:5], rows[5:]
        top = 342
        bottom = 1184
        filename = "05d-regular-larger-times.jpg"

    center(draw, "Chicagoland’s #1 Crystal Shop", avenir(20, "demi"), 318, GOLD)

    col_w = 500
    left_x = 28
    right_x = 556
    tag_font = avenir(24, "bold")

    def block_height(item) -> int:
        if kind == "special":
            _day, title, meta = item
            return 40 + len(wrap(draw, title, title_font, col_w)) * 38 + len(wrap(draw, meta, meta_font, col_w)) * 34 + 10
        title, meta, dates, tag = item
        height = len(wrap(draw, title, title_font, col_w)) * 40
        height += len(wrap_keeping_time(draw, meta, meta_font, col_w)) * 38
        height += len(wrap(draw, dates, date_font, col_w)) * 40
        if tag:
            height += 30
        return height + 8

    def paint(items, x: int) -> None:
        heights = [block_height(item) for item in items]
        spare = bottom - top - sum(heights)
        gap = max(8, spare // max(1, len(items)))
        y = top
        for item, height in zip(items, heights):
            if kind == "special":
                day, title, meta = item
                draw.text((x, y), day, font=date_font, fill=GOLD)
                ty = y + 40
                for line in wrap(draw, title, title_font, col_w):
                    draw.text((x, ty), line, font=title_font, fill=CREAM)
                    ty += 38
                for line in wrap(draw, meta, meta_font, col_w):
                    draw.text((x, ty), line, font=meta_font, fill=GOLD)
                    ty += 34
            else:
                title, meta, dates, tag = item
                ty = y
                for line in wrap(draw, title, title_font, col_w):
                    draw.text((x, ty), line, font=title_font, fill=CREAM)
                    ty += 40
                for line in wrap_keeping_time(draw, meta, meta_font, col_w):
                    draw.text((x, ty), line, font=meta_font, fill=GOLD)
                    ty += 38
                for line in wrap(draw, dates, date_font, col_w):
                    draw.text((x, ty), line, font=date_font, fill=GOLD)
                    ty += 40
                if tag:
                    draw.text((x, ty), tag, font=tag_font, fill=GOLD)
            y += height + gap

    paint(left_rows, left_x)
    paint(right_rows, right_x)

    if kind == "special":
        center(draw, "More than 50 other events in January", avenir(30, "bold"), 1140, CREAM)
        center(draw, "shopsacredground.com/events", avenir(28, "demi"), 1178, GOLD)
        center(draw, "shopsacredground.com   ·   847-749-3922", avenir(28, "demi"), 1244, CREAM)
    else:
        center(draw, "Find the session that speaks to you", avenir(32, "bold"), 1200, GOLD)
        center(draw, "shopsacredground.com   ·   847-749-3922", avenir(28, "demi"), 1244, CREAM)

    paste_logo(plate)
    out = OUT / filename
    plate.save(out, "JPEG", quality=93)
    return out


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    first = PRACTITIONERS[:10]
    second = PRACTITIONERS[10:]
    paths = [
        practitioner_plate(first, "06a-practitioners-adie-to-lisa.jpg", "Adie  –  Lisa Maria"),
        practitioner_plate(second, "06b-practitioners-lita-to-tina.jpg", "Lita  –  Tina"),
        event_plate("special"),
        event_plate("regular"),
    ]
    for path in paths:
        print(path)


if __name__ == "__main__":
    main()
