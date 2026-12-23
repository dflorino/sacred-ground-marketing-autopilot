#!/usr/bin/env python3
"""Keep the Founder's flyer art. Replace only the schedule block with dates still ahead."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
REFS = HERE / "refs"
AVENIR = "/System/Library/Fonts/Avenir Next.ttc"
GOLD = (238, 191, 42)
CREAM = (250, 244, 232)
MUTED = (206, 186, 160)


def avenir(size, face="bold"):
    idx = {"bold": 0, "demi": 2, "medium": 5}[face]
    return ImageFont.truetype(AVENIR, size, index=idx)


def cover_schedule(im: Image.Image, top: int, bottom: int) -> Image.Image:
    """Paint the schedule zone with a darkened blur of that same band, so the cosmos stays."""
    band = im.crop((0, top, im.width, bottom)).filter(ImageFilter.GaussianBlur(28))
    dark = Image.new("RGB", band.size, (8, 4, 12))
    band = Image.blend(band, dark, 0.62)
    im.paste(band, (0, top))
    return im


def draw_rows(im, rows, top, left, right, title_size, meta_size, gap):
    d = ImageDraw.Draw(im)
    y = top
    for day, title, meta in rows:
        d.text((left, y), day, font=avenir(title_size, "bold"), fill=GOLD)
        d.text((left + int(im.width * 0.13), y), title, font=avenir(title_size, "bold"), fill=CREAM)
        d.text((left + int(im.width * 0.13), y + title_size + 4), meta, font=avenir(meta_size, "medium"), fill=MUTED)
        y += gap
    return y


def pad_4x5(src: Image.Image) -> Image.Image:
    target_w, target_h = 1080, 1350
    scale = target_h / src.height
    new_w = int(round(src.width * scale))
    resized = src.resize((new_w, target_h), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (target_w, target_h), (10, 6, 16))
    pad = (target_w - new_w) // 2
    # side fill from the flyer's own edge color
    edge = resized.crop((0, 0, 8, target_h)).resize((pad + 4, target_h))
    edge = edge.filter(ImageFilter.GaussianBlur(12))
    canvas.paste(edge, (0, 0))
    canvas.paste(edge.transpose(Image.Transpose.FLIP_LEFT_RIGHT), (pad + new_w - 4, 0))
    canvas.paste(resized, (pad, 0))
    return canvas


def special():
    im = Image.open(REFS / "special.jpg").convert("RGB")
    # Keep moon + titles. Cover from DECEMBER header through the last row, keep footer art.
    top, bottom = 560, 1888
    im = cover_schedule(im, top, bottom)
    rows = [
        ("02", "Burning Bowl Ceremony", "Karen  ·  2–4:30 PM"),
        ("04", "Moon Alchemy Masterclass", "Jeniffer  ·  7–10 PM"),
        ("09", "Bend the Spoon, Bend the Mind", "Lita  ·  1–2:30 PM"),
        ("14 + 28", "Spirit 101: Spiritual Connection", "Eve  ·  7–9 PM  ·  Five-class series"),
        ("15", "Crafting with Intention", "Karen  ·  7–8:30 PM"),
        ("16", "New Year Empowerment", "Cheryl K  ·  1–4:30 PM"),
        ("17", "Tarot & Astrology: Part 2", "Andre  ·  12–2 PM"),
        ("20", "Reiki Weave: Educational Night", "Mary Hoyer  ·  7–8:30 PM  ·  FREE"),
        ("24", "Selenite Wand Workshop", "Jill & Lauren  ·  3–5 PM"),
        ("27", "Unlocking the Gene Keys", "Kristie  ·  7–8 PM  ·  FREE"),
        ("29", "Circle of Light: The Violet Flame", "Tina & Lisa Maria  ·  7–8:30 PM"),
    ]
    d = ImageDraw.Draw(im)
    d.text((90, top + 18), "JANUARY 2027", font=avenir(28, "bold"), fill=GOLD)
    draw_rows(im, rows, top + 64, 90, im.width - 90, 30, 22, 108)
    return im


def regular():
    im = Image.open(REFS / "regular.jpg").convert("RGB")
    top, bottom = 455, 1418
    im = cover_schedule(im, top, bottom)
    d = ImageDraw.Draw(im)
    d.text((48, top + 12), "WEEKLY & REGULAR OFFERINGS", font=avenir(20, "bold"), fill=GOLD)
    rows = [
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
    y = top + 48
    for title, meta, dates, tag in rows:
        d.text((48, y), title, font=avenir(24, "bold"), fill=CREAM)
        if tag:
            tw = d.textbbox((0, 0), tag, font=avenir(16, "bold"))[2]
            d.text((im.width - 48 - tw, y + 4), tag, font=avenir(16, "bold"), fill=GOLD)
        d.text((48, y + 28), meta, font=avenir(16, "medium"), fill=MUTED)
        d.text((48, y + 48), dates, font=avenir(16, "demi"), fill=GOLD)
        y += 88
    return im


def practitioners():
    """Draw on the 4:5 plate so the list stays readable after the Instagram pad."""
    src = Image.open(REFS / "practitioners.jpg").convert("RGB")
    plate = pad_4x5(src)
    # Cover the original list, including the last original Tina row, and stop above the footer.
    top, bottom = 312, 1148
    plate = cover_schedule(plate, top, bottom)
    d = ImageDraw.Draw(plate)
    left, right = 268, 812
    d.text((left, top + 6), "Dates still ahead  ·  Dec 23 – Jan 31", font=avenir(16, "bold"), fill=GOLD)
    rows = [
        ("Robert", "Dec 29 · Jan 2, 5, 9, 12, 16, 19, 23, 26, 30", "Keeper of the Cards · Traditional 52-card readings"),
        ("Janel", "Dec 27 · Jan 3, 10, 24, 31", "Akashic Records · Angel Card Readings"),
        ("Eve", "Jan 14, 28 · private sessions", "Spirit 101 · Frequency Reset · Reiki"),
        ("Karen", "Jan 2, 15", "Reiki · Akashic · Burning Bowl · Crafting with Intention"),
        ("Lita", "Jan 9", "Bend the Spoon · Reiki"),
        ("Kate", "Call for private sessions", "Chakra · Sound · Shamanic Healing"),
        ("Lisa Maria", "Dec 28 · Jan 8, 11, 15, 18", "Intuitive Tarot · Somatic Healing"),
        ("Adie", "Dec 26 · Jan 2, 7, 9, 14, 16, 21, 23, 28, 30", "Tarot Readings"),
        ("Amber", "Dec 23, 29 · Jan 5, 12, 19, 26", "Customized Therapeutic Massage"),
        ("Andre", "Jan 9, 17, 21, 22", "Tarot · Sound Bath · TarotHeads"),
        ("Linn", "Dec 28", "Astrology · Angel Communication"),
        ("Lori", "Jan 5, 7, 8, 9", "Intuitive Mediumship"),
        ("Mary", "Dec 27 · Jan 3", "Reiki · Cranial Sacral · Intuitive Guidance"),
        ("Mary Hoyer", "Jan 20", "Reiki Weave · Educational Night"),
        ("Melissa", "Call for private sessions", "Shaman · Medium"),
        ("Renee", "Jan 7, 15, 21", "Community Reiki · Love Donations"),
        ("Rose", "Jan 3, 14, 16, 30", "Reiki with Ankh & Archangel Energies"),
        ("Tina", "Dec 23, 30 · Jan 6, 13, 22, 23, 29", "Intuitive Tarot · Runes · Reiki"),
        ("Kristie", "Jan 27", "Gene Keys"),
    ]
    y = top + 30
    name_font = avenir(16, "bold")
    date_font = avenir(13, "demi")
    craft_font = avenir(12, "medium")
    for name, dates, craft in rows:
        d.text((left, y), name, font=name_font, fill=CREAM)
        dw = d.textbbox((0, 0), dates, font=date_font)[2]
        d.text((right - dw, y + 2), dates, font=date_font, fill=GOLD)
        d.text((left, y + 18), craft, font=craft_font, fill=MUTED)
        y += 42
    return plate


def main():
    for name, fn in (("special", special), ("regular", regular), ("practitioners", practitioners)):
        art = fn()
        if art.size == (1080, 1350):
            plate = art
            art_path = HERE / f"refresh-{name}-tall.jpg"
            art.save(art_path, "JPEG", quality=93)
        else:
            art_path = HERE / f"refresh-{name}-tall.jpg"
            art.save(art_path, "JPEG", quality=93)
            plate = pad_4x5(art)
        out = HERE / f"sg-5pm-jan2027-{name}.jpg"
        plate.save(out, "JPEG", quality=93)
        print(out, plate.size)


if __name__ == "__main__":
    main()
