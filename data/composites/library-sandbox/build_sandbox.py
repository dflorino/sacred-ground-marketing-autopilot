#!/usr/bin/env python3
"""Build local Library sandbox pages from saved live HTML + beige CSS."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CSS = "library-beige.css"
ART_MAP = ROOT / "art-map.json"
LIVE = "https://shopsacredground.com"

PAGES = {
    "live-library.html": "library.html",
    "live-library-books.html": "library-books.html",
    "live-library-movies.html": "library-movies.html",
    "live-library-articles.html": "library-articles.html",
    "live-library-podcasts.html": "library-podcasts.html",
    "live-library-sacred-sounds.html": "library-sacred-sounds.html",
    "live-library-adventures.html": "library-adventures.html",
    "live-library-guides.html": "library-guides.html",
    "live-guide-how-to-use-the-library.html": "library-guide-how-to-use-the-library.html",
    "live-sound-ambient.html": "library-sacred-sounds-ambient-atmospheric.html",
}

LINK_MAP = {
    "https://shopsacredground.com/library/": "library.html",
    "https://shopsacredground.com/library-books/": "library-books.html",
    "https://shopsacredground.com/library-movies/": "library-movies.html",
    "https://shopsacredground.com/library-articles/": "library-articles.html",
    "https://shopsacredground.com/library-podcasts/": "library-podcasts.html",
    "https://shopsacredground.com/library-sacred-sounds/": "library-sacred-sounds.html",
    "https://shopsacredground.com/library-adventures/": "library-adventures.html",
    "https://shopsacredground.com/library/guides/": "library-guides.html",
    "https://shopsacredground.com/library/guides/how-to-use-the-library/": "library-guide-how-to-use-the-library.html",
    "https://shopsacredground.com/library-sacred-sounds-ambient-atmospheric/": "library-sacred-sounds-ambient-atmospheric.html",
    "/library/": "library.html",
    "/library-books/": "library-books.html",
    "/library-movies/": "library-movies.html",
    "/library-articles/": "library-articles.html",
    "/library-podcasts/": "library-podcasts.html",
    "/library-sacred-sounds/": "library-sacred-sounds.html",
    "/library-adventures/": "library-adventures.html",
    "/library/guides/": "library-guides.html",
    "/library/guides/how-to-use-the-library/": "library-guide-how-to-use-the-library.html",
    "/library-sacred-sounds-ambient-atmospheric/": "library-sacred-sounds-ambient-atmospheric.html",
}

BANNER = (
    '<div class="sg-lib-sandbox-banner">Library sandbox — beige cards, black type. '
    "Live Library is unchanged until she says go.</div>"
)


def unlazy(html: str) -> str:
    html = re.sub(
        r'<img([^>]*?)src="//[^"]*lazy_placeholder[^"]*"([^>]*?)data-src="([^"]+)"([^>]*)>',
        r'<img\1src="\3"\2data-src="\3"\4>',
        html,
        flags=re.I,
    )
    html = re.sub(
        r'<img([^>]*?)data-src="([^"]+)"([^>]*?)src="//[^"]*lazy_placeholder[^"]*"([^>]*)>',
        r'<img\1data-src="\2"\3src="\2"\4>',
        html,
        flags=re.I,
    )
    html = re.sub(r'(<video\b[^>]*?)\sdata-src="([^"]+)"', r'\1 src="\2" data-src="\2"', html)
    html = re.sub(
        r'(<video\b[^>]*?)\sposter="//[^"]*lazy_placeholder[^"]*"([^>]*?)data-poster="([^"]+)"',
        r'\1 poster="\3"\2data-poster="\3"',
        html,
        flags=re.I,
    )
    html = html.replace("preload=\"metadata\"", "preload=\"none\"")
    html = html.replace("autoplay", "data-autoplay-removed")
    return html


def rewrite_guides(html: str) -> str:
    html = html.replace(
        'style="background:#1b0f3a;color:#f4efe6;padding:8.5rem 1.5rem 3.5rem;width:100vw;max-width:100vw;margin-left:calc(50% - 50vw);box-sizing:border-box;"',
        'class="sg-lib-guide-shell"',
    )
    html = html.replace(
        'style="max-width:740px;margin:0 auto;line-height:1.7;font-size:1.05rem;"',
        'class="sg-lib-guide"',
    )
    html = re.sub(r'\sstyle="color:#f5d78e;"', "", html)
    html = re.sub(
        r'<h1 style="font-size:2rem;line-height:1.2;color:#f5d78e;[^"]*"',
        "<h1",
        html,
    )
    html = re.sub(
        r'<h2 style="font-size:1.35rem;margin:[0-9.]+rem 0 \.4rem;color:#f5d78e;"',
        "<h2",
        html,
    )
    html = re.sub(
        r'<p style="letter-spacing:\.08em;text-transform:uppercase;font-size:\.85rem;margin:0 0 \.4rem;">',
        "<p>",
        html,
    )
    return html


def rewrite_adventures(html: str) -> str:
    html = html.replace(
        'style="background:rgba(45,27,78,0.8);border:1px solid rgba(255,255,255,0.1);border-radius:14px;padding:16px 16px 18px;"',
        'style="border-radius:14px;padding:16px 16px 18px;"',
    )
    html = html.replace(
        'class="sg-lib-reel__ep" style="margin:0 0 4px;font-size:0.72rem;letter-spacing:0.16em;text-transform:uppercase;color:#d4af37;"',
        'class="sg-lib-reel__ep" style="margin:0 0 4px;font-size:0.72rem;letter-spacing:0.16em;text-transform:uppercase;color:#111111;"',
    )
    html = html.replace(
        'class="sg-lib-reel__title" style="margin:0 0 12px;font-size:1rem;line-height:1.3;font-weight:600;color:#f5d78e;"',
        'class="sg-lib-reel__title" style="margin:0 0 12px;font-size:1rem;line-height:1.3;font-weight:600;color:#111111;"',
    )
    html = html.replace(
        'class="sg-lib-reel__excerpt" style="margin:12px 0 0;font-size:0.88rem;line-height:1.5;color:#c9bde8;"',
        'class="sg-lib-reel__excerpt" style="margin:12px 0 0;font-size:0.88rem;line-height:1.5;color:#111111;"',
    )
    return append_later_adventures(exclude_s1e12(html))


S1E12_ARTICLE = re.compile(
    r'<article class="sg-lib-reel"[^>]*>\s*'
    r'<p class="sg-lib-reel__ep"[^>]*>Episode 12</p>\s*'
    r'<h3 class="sg-lib-reel__title"[^>]*>S1E12[^<]*</h3>.*?</article>\s*',
    re.S,
)


S1E12_TOKEN = re.compile(
    r"(?<![a-z0-9])s0*1[\s._-]*e0*12(?![0-9])|1790087734|everybody[\s._-]*act[\s._-]*normal",
    re.I,
)


def assert_no_s1e12(html: str, where: str) -> None:
    """Fail closed if any S1E12 file or title reached a finished page."""
    match = S1E12_TOKEN.search(html)
    if match:
        raise SystemExit(f"S1E12 is NEVER PUBLISH; found {match.group(0)!r} in {where}")


def exclude_s1e12(html: str) -> str:
    """S1E12 is NEVER PUBLISH. Keep every other episode number unchanged."""
    html = S1E12_ARTICLE.sub("", html)
    html = html.replace("S1E1 through S1E12", "S1E1 through S1E11")
    leftovers = (
        "S1E12",
        "s01e12",
        "s1e12",
        "1790087734",
        "Everybody Act Normal",
        "Episode 12",
    )
    found = [token for token in leftovers if token in html]
    if found:
        raise SystemExit("S1E12 still present after exclusion: " + ", ".join(found))
    return html


# Live KEEP files only. S1E12 stays omitted. Later numbers stay original.
# Poster stills are Library playback covers, not social posts.
LATER_ADVENTURES = (
    {
        "episode": 13,
        "title": "S1E13 — Alien Spacecraft",
        "excerpt": "The alien spacecraft.",
        "poster": "https://shopsacredground.com/wp-content/uploads/ai-generated-A-frame-from-a-modern-3D-CGI-a-1790442940.jpg",
        "video": "https://shopsacredground.com/wp-content/uploads/ml-persona-20260927-162033-yd4V4U-6134628958.mp4",
    },
    {
        "episode": 14,
        "title": "S1E14 — Moon Crystal",
        "excerpt": "The moon crystal.",
        "poster": "https://shopsacredground.com/wp-content/uploads/ai-generated-A-frame-from-a-modern-3D-CGI-a-1790635195.jpg",
        "video": "https://shopsacredground.com/wp-content/uploads/ml-persona-20261005-155051-BV1oFo-6449382549.mp4",
    },
    {
        "episode": 15,
        "title": "S1E15 — Crystal Three",
        "excerpt": "Crystal three.",
        "poster": "https://shopsacredground.com/wp-content/uploads/ml-persona-20261014-192835-LGRNj7-2225655149.jpg",
        "video": "https://shopsacredground.com/wp-content/uploads/ml-persona-20261014-192816-bUGMAc-6202044315.mp4",
    },
    {
        "episode": 16,
        "title": "S1E16 — Mars Touchdown",
        "excerpt": "Touchdown on Mars.",
        "poster": "https://shopsacredground.com/wp-content/uploads/ml-persona-20261027-015941-MTAoPM-3782288501.jpg",
        "video": "https://shopsacredground.com/wp-content/uploads/ml-persona-20261027-015927-oUFi0c-a565981076.mp4",
    },
    {
        "episode": 17,
        "title": "S1E17 — Three Pyramids",
        "excerpt": "The three pyramids.",
        "poster": "https://shopsacredground.com/wp-content/uploads/ml-persona-20261028-142343-1Dj69C-3736712651.jpg",
        "video": "https://shopsacredground.com/wp-content/uploads/ml-persona-20261028-142329-mqua2y-5723776295.mp4",
    },
    {
        "episode": 18,
        "title": "S1E18 — Under the Skylight",
        "excerpt": "Under the skylight.",
        "poster": "https://shopsacredground.com/wp-content/uploads/ai-generated-One-vertical-916-frame-from-a-1793246647.jpg",
        "video": "https://shopsacredground.com/wp-content/uploads/ml-persona-20261029-053319-9Hw64L-3233531559.mp4",
    },
    {
        "episode": 19,
        "title": "S1E19 — Yellow into the Merkabah",
        "excerpt": "Yellow into the Merkabah.",
        "poster": "https://shopsacredground.com/wp-content/uploads/ml-persona-20261105-030042-wXfmFJ-0713084200.jpg",
        "video": "https://shopsacredground.com/wp-content/uploads/ml-persona-20261105-030017-IzI0HY-f050415273.mp4",
    },
    {
        "episode": 20,
        "title": "S1E20 — Bermuda Tow Yard",
        "excerpt": "The Bermuda tow yard.",
        "poster": "https://shopsacredground.com/wp-content/uploads/ml-persona-20261116-142656-UJvCXA-7826417719.jpg",
        "video": "https://shopsacredground.com/wp-content/uploads/s01e20-gen127-kobi-try.mp4",
    },
    {
        "episode": 21,
        "title": "S1E21 — Gift Shop",
        "excerpt": "The gift shop.",
        "poster": "https://shopsacredground.com/wp-content/uploads/ml-persona-20261120-023117-6RrK6Y-3592375322.jpg",
        "video": "https://shopsacredground.com/wp-content/uploads/giftshop-gen128-globe.mp4",
    },
    {
        "episode": 22,
        "title": "S1E22 — North Pole",
        "excerpt": "Landing at the North Pole.",
        "poster": "https://shopsacredground.com/wp-content/uploads/ml-persona-20261128-152604-uuSbHP-4548303847.jpg",
        "video": "https://shopsacredground.com/wp-content/uploads/ml-persona-20261128-152534-2VhkZA-8404582817.mp4",
    },
    {
        "episode": 23,
        "title": "S1E23 — The Negotiation",
        "excerpt": "The negotiation.",
        "poster": "https://shopsacredground.com/wp-content/uploads/ml-persona-20261213-222630-faj417-e709471899.jpg",
        "video": "https://shopsacredground.com/wp-content/uploads/ml-persona-20261213-222558-it5Inq-3024372272.mp4",
    },
)

SHELF_RANGE = "S1E1 through S1E11, then S1E13 through S1E23"


def adventure_card(item: dict) -> str:
    if int(item["episode"]) == 12:
        raise SystemExit("S1E12 is NEVER PUBLISH and cannot be added to Adventures")
    assert_no_s1e12(" ".join(str(v) for v in item.values()), "Adventures card")
    poster = item["poster"]
    video = item["video"]
    return (
        '<article class="sg-lib-reel" style="border-radius:14px;padding:16px 16px 18px;">\n'
        '<p class="sg-lib-reel__ep" style="margin:0 0 4px;font-size:0.72rem;letter-spacing:0.16em;'
        f'text-transform:uppercase;color:#111111;">Episode {item["episode"]}</p>\n'
        '<h3 class="sg-lib-reel__title" style="margin:0 0 12px;font-size:1rem;line-height:1.3;'
        f'font-weight:600;color:#111111;">{item["title"]}</h3>\n'
        '<video class="sg-lib-reel__video" controls playsinline muted '
        f'preload="none" poster="{poster}" src="{video}" '
        'style="display:block;width:100%;aspect-ratio:9/16;background:#0e0920;border-radius:10px;">'
        "</video>\n"
        '<p class="sg-lib-reel__excerpt" style="margin:12px 0 0;font-size:0.88rem;line-height:1.5;'
        f'color:#111111;">{item["excerpt"]}</p>\n'
        "</article>"
    )


def append_later_adventures(html: str) -> str:
    """Add KEEP episodes after S1E11. Skip withdrawn S1E12. Do not renumber."""
    if "sg-lib-reel-grid" not in html:
        return html
    if "S1E13 — Alien Spacecraft" in html and "S1E23 — The Negotiation" in html:
        return html
    marker = (
        "Center of the Moon / Galactic Federation Command Post.</p>\n"
        "</article>\n"
        "</div>"
    )
    if marker not in html:
        raise SystemExit("could not find the S1E11 card to continue the Adventures shelf")
    cards = "\n".join(adventure_card(item) for item in LATER_ADVENTURES)
    html = html.replace(
        marker,
        "Center of the Moon / Galactic Federation Command Post.</p>\n"
        "</article>\n"
        + cards
        + "\n</div>",
        1,
    )
    html = html.replace("S1E1 through S1E11", SHELF_RANGE)
    missing = [item["title"] for item in LATER_ADVENTURES if item["title"] not in html]
    if missing:
        raise SystemExit("later Adventures missing after append: " + ", ".join(missing))
    leftovers = (
        "S1E12",
        "s01e12",
        "s1e12",
        "1790087734",
        "Everybody Act Normal",
        "Episode 12",
    )
    found = [token for token in leftovers if token in html]
    if found:
        raise SystemExit("S1E12 returned while adding later Adventures: " + ", ".join(found))
    return html


def apply_art(html: str) -> str:
    if not ART_MAP.exists():
        return html
    spec = json.loads(ART_MAP.read_text(encoding="utf-8"))
    cards = spec.get("cards") or {}

    def replace_card(match: re.Match[str]) -> str:
        block = match.group(0)
        mid = re.search(r'data-sg-lib-id="(\d+)"', block)
        if not mid:
            return block
        rel = cards.get(mid.group(1))
        if not rel:
            return block
        if not rel.startswith(LIVE + "/") and not (ROOT / rel).exists():
            raise SystemExit(f"missing art {rel}")
        return re.sub(
            r"background-image:url\('[^']+'\)",
            f"background-image:url('{rel}')",
            block,
            count=1,
        )

    html = re.sub(
        r'<a class="sg-lib-card".*?</a>',
        replace_card,
        html,
        flags=re.S,
    )
    poster = spec.get("adventures_poster") or {}
    src = poster.get("from")
    dest = poster.get("to")
    if src and dest:
        if not dest.startswith(LIVE + "/") and not (ROOT / dest).exists():
            raise SystemExit(f"missing art {dest}")
        html = html.replace(src, dest)
    return html


def rewrite_links(html: str) -> str:
    for src, dest in sorted(LINK_MAP.items(), key=lambda item: len(item[0]), reverse=True):
        html = html.replace(f'href="{src}"', f'href="{dest}"')
        html = html.replace(f"href='{src}'", f"href='{dest}'")
    return html


def _local_sandbox_file(path: str) -> bool:
    rel = path.split("?", 1)[0].split("#", 1)[0].lstrip("/")
    if not rel:
        return False
    target = (ROOT / rel).resolve()
    try:
        target.relative_to(ROOT.resolve())
    except ValueError:
        return False
    return target.is_file()


def absolutize_site_paths(html: str) -> str:
    """Send leftover WordPress paths to the live site so the sandbox does not 404."""

    def href_repl(match: re.Match[str]) -> str:
        attr, quote, path = match.group(1), match.group(2), match.group(3)
        if path.startswith("//") or _local_sandbox_file(path):
            return match.group(0)
        return f"{attr}={quote}{LIVE}{path}{quote}"

    html = re.sub(
        r"""\b(href|src|action)=(["'])(/[^"']+)\2""",
        href_repl,
        html,
    )

    def slide_repl(match: re.Match[str]) -> str:
        raw = match.group(1)
        path = raw.replace("\\/", "/")
        if not path.startswith("/") or path.startswith("//") or _local_sandbox_file(path):
            return match.group(0)
        live = (LIVE + path).replace("/", "\\/")
        return f'"url":"{live}"'

    html = re.sub(r'"url":"(\\/[^"]+)"', slide_repl, html)
    html = re.sub(r'"url":"(/[^"]+)"', slide_repl, html)
    html = html.replace(
        "return window.location.origin + '/events/list/';",
        f"return '{LIVE}/events/list/';",
    )
    return html


def inject(html: str) -> str:
    html = html.replace(
        "https://woocommerce-474619-6484051.cloudwaysapps.com/wp-content/uploads/6f2feffe-f733-4b4f-b8ea-1886f584a7e9.png",
        "https://shopsacredground.com/wp-content/uploads/6f2feffe-f733-4b4f-b8ea-1886f584a7e9.png",
    )
    link = f'<link rel="stylesheet" href="{CSS}?v=closer">'
    if CSS not in html:
        html = html.replace("</head>", link + "\n</head>", 1)
    if "sg-lib-sandbox-banner" not in html:
        html = re.sub(r"(<body[^>]*>)", r"\1\n" + BANNER, html, count=1)
    return html


def build_one(src_name: str, dest_name: str) -> None:
    html = (ROOT / src_name).read_text(encoding="utf-8", errors="replace")
    html = unlazy(html)
    html = rewrite_guides(html)
    html = rewrite_adventures(html)
    html = apply_art(html)
    html = rewrite_links(html)
    html = absolutize_site_paths(html)
    html = inject(html)
    assert_no_s1e12(html, dest_name)
    (ROOT / dest_name).write_text(html, encoding="utf-8")
    print(dest_name, len(html))


def write_index() -> None:
    items = [
        ("library.html", "Library landing"),
        ("library-books.html", "Books"),
        ("library-movies.html", "Movies"),
        ("library-articles.html", "Articles"),
        ("library-podcasts.html", "Podcasts"),
        ("library-sacred-sounds.html", "Music / Sacred Sounds"),
        ("library-sacred-sounds-ambient-atmospheric.html", "Ambient & Atmospheric"),
        ("library-adventures.html", "Adventures Series"),
        ("library-guides.html", "Guides"),
        ("library-guide-how-to-use-the-library.html", "How to use the Library"),
    ]
    links = "\n".join(f'<li><a href="{href}">{label}</a></li>' for href, label in items)
    (ROOT / "index.html").write_text(
        f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Library sandbox</title>
<link rel="stylesheet" href="{CSS}">
<style>
body {{ margin:0; background:#1b0f3a; color:#111; font-family: Georgia, serif; }}
.sg-lib-guide {{ margin-top: 2rem; }}
.sg-lib-guide a {{ color:#111; }}
</style>
</head>
<body>
{BANNER}
<div class="sg-lib-guide">
<h1>Sacred Ground Library sandbox</h1>
<p>Same architecture as the Observatory founder note and The Monthly: beige cards, black type. Review in Chrome at 100%.</p>
<ul>
{links}
</ul>
</div>
</body>
</html>
""",
        encoding="utf-8",
    )


def main() -> None:
    for src, dest in PAGES.items():
        if not (ROOT / src).exists():
            raise SystemExit(f"missing {src}")
        build_one(src, dest)
    write_index()


if __name__ == "__main__":
    main()
