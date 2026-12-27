#!/usr/bin/env python3
"""Sandbox for the alphabetical Library buttons and the Galactic Reels button."""

from __future__ import annotations

import html as htmllib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "library-sandbox"))
import build_sandbox as base  # noqa: E402

base.ROOT = ROOT

REELS_LABEL = "Galactic Reels"
REELS_URL = "/library-adventures/"

# Pages whose first sg-lib-podcast-nav is the Library section navigation.
NAV_PAGES = {
    "library.html": "/library/",
    "library-books.html": "/library-books/",
    "library-movies.html": "/library-movies/",
    "library-articles.html": "/library-articles/",
    "library-podcasts.html": "/library-podcasts/",
    "library-sacred-sounds.html": "/library-sacred-sounds/",
    "library-sacred-sounds-ambient-atmospheric.html": "/library-sacred-sounds/",
    "library-adventures.html": REELS_URL,
}

NAV_RE = re.compile(r'(<nav class="sg-lib-podcast-nav"[^>]*>)(.*?)(</nav>)', re.S)
LINK_RE = re.compile(r'<a href="([^"]+)"([^>]*)>(.*?)</a>', re.S)

BANNER = (
    '<div class="sg-lib-sandbox-banner" style="position:sticky;top:0;z-index:100001;'
    'background:#f5edd9;color:#111111;text-align:center;'
    'font:700 14px/1.4 -apple-system,BlinkMacSystemFont,sans-serif;padding:10px 16px;">'
    "Library sandbox — alphabetical buttons and Galactic Reels. "
    "The live website is unchanged.</div>"
)


def rewrite_nav(page: str, current: str) -> str:
    match = NAV_RE.search(page)
    if not match:
        raise SystemExit(f"no Library navigation found for {current}")
    links = LINK_RE.findall(match.group(2))
    if not links or any(not href.startswith("/library") for href, _, _ in links):
        raise SystemExit(f"unexpected Library navigation for {current}")
    style = links[0][1]
    links = [link for link in links if link[0] not in (REELS_URL, current)]
    if current != REELS_URL:
        links.append((REELS_URL, style, REELS_LABEL))
    links.sort(key=lambda link: htmllib.unescape(link[2]).casefold())
    body = "\n" + "\n".join(f'<a href="{h}"{a}>{t}</a>' for h, a, t in links) + "\n"
    return page[: match.start()] + match.group(1) + body + match.group(3) + page[match.end():]


def build() -> None:
    for page_id, current in (("24588", "/library/"), ("28293", REELS_URL)):
        before = (ROOT / "before" / f"{page_id}.html").read_text(encoding="utf-8")
        after = rewrite_nav(before, current)
        base.assert_no_s1e12(after, page_id)
        (ROOT / "candidate" / f"{page_id}.html").write_text(after, encoding="utf-8")

    for src, dest in base.PAGES.items():
        page = base.unlazy((ROOT / src).read_text(encoding="utf-8", errors="replace"))
        if dest in NAV_PAGES:
            page = rewrite_nav(page, NAV_PAGES[dest])
        page = base.rewrite_links(page)
        page = base.absolutize_site_paths(page)
        page = re.sub(r"(<body[^>]*>)", r"\1\n" + BANNER, page, count=1)
        base.assert_no_s1e12(page, dest)
        (ROOT / dest).write_text(page, encoding="utf-8")
        print(dest)

    items = "".join(
        f'<li><a href="{dest}">{dest}</a></li>' for dest in base.PAGES.values()
    )
    (ROOT / "index.html").write_text(
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        "<title>Library navigation sandbox</title></head>"
        f"<body>{BANNER}<ul>{items}</ul></body></html>\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    build()
