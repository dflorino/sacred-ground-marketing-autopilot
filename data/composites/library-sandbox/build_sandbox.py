#!/usr/bin/env python3
"""Build local Library sandbox pages from saved live HTML + beige CSS."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CSS = "library-beige.css"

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
        r'<h2 style="font-size:1.35rem;margin:2rem 0 \.4rem;color:#f5d78e;"',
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
    return html


def rewrite_links(html: str) -> str:
    for src, dest in sorted(LINK_MAP.items(), key=lambda item: len(item[0]), reverse=True):
        html = html.replace(f'href="{src}"', f'href="{dest}"')
        html = html.replace(f"href='{src}'", f"href='{dest}'")
    return html


def inject(html: str) -> str:
    html = html.replace(
        "https://woocommerce-474619-6484051.cloudwaysapps.com/wp-content/uploads/6f2feffe-f733-4b4f-b8ea-1886f584a7e9.png",
        "https://shopsacredground.com/wp-content/uploads/6f2feffe-f733-4b4f-b8ea-1886f584a7e9.png",
    )
    link = f'<link rel="stylesheet" href="{CSS}">'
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
    html = rewrite_links(html)
    html = inject(html)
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
