# Build the Sacred Ground Library

**Founder lock — December 26, 2026.**

This is the recipe. The Library was built by Cursor, not by Claude. Next time, rebuild it in this architecture. Do not invent a new look. Do not start from the old dark cards and gold titles.

Read this whole page before touching the Library.

Locked stylesheet:

`data/composites/library-sandbox/library-beige.css`

The same file also lives in maintenance at `library/library-beige.css`.

GitHub copies:

- `dflorino/sacred-ground-marketing-autopilot` → `docs/building-the-library.md`
- `dflorino/sacredground-maintenance` → `docs/BUILDING-THE-LIBRARY.md`

## What this is

Same architecture as the Observatory founder note and The Monthly:

- Beige cards `#f5edd9`
- Black type `#111111`
- Hover card `#efe4c8`
- Card border `rgba(140, 104, 36, 0.42)`
- Page stays the dark Library field `#1b0f3a`
- Whole card is clickable, with hover

Gold labels on beige were unreadable on The Monthly. Library card titles, excerpts, badges, podcast rows, sound rows, guide type, and the leave-site box are black.

The old dark cards `rgba(45, 27, 78, 0.8)` and gold titles `#f5d78e` on those cards are retired.

This is not Claude HTML. Keep the Cursor plugin, the live items, the live links, search, filters, category jumps, the leave-site modal, metrics, and Adventures playback. Press Play only. Nothing autoplays.

Do not shrink the Library to the Monthly wrap. The Monthly 80%-as-100% size is a Monthly lock. The Library keeps its own grid.

## Pages

| URL | Page | What it is |
|---|---|---|
| `/library/` | **24588** | Landing. Hero, welcome, Articles / Books / Movies / Music / Podcasts / Guides. |
| `/library-books/` | **24683** | Books, grouped by category. Cards open Bookshop.org after the leave-site modal. |
| `/library-movies/` | **24684** | Movies, grouped by category. |
| `/library-articles/` | **24686** | Articles written by Deneene. |
| `/library-podcasts/` | **24685** | Podcast rows. |
| `/library-sacred-sounds/` | **24823** | Music landing. |
| `/library-sacred-sounds-*` | **24821–25161** | Sacred Sounds category, playlist, and use pages. |
| `/library-adventures/` | **28293** | Adventures Series. Hardcoded reel shelf, S1E1–S1E12. |
| `/library/guides/` | **29722** | Guides landing. Parent **24588**. |
| `/library/guides/*` | **29723–29733** | Individual guides. |
| `/library-retired-old/` | **23728** | Retired old blog Library. Leave it. |

Observatory **22806** stays shortcode-only. Do not paste Library HTML there.

## Plugin and GitHub record

| Copy | Version | Where |
|---|---|---|
| Live | **1.4.10** | `wp-content/plugins/sacred-ground-library/` |
| Maintenance GitHub | **1.4.11** | `plugins/sacred-ground-library/` — adds reel type. Live Adventures page is still hardcoded HTML. |
| Local product folder | **1.4.6** | `~/Projects/sacred-ground-library` — stale. No GitHub remote. Do not treat it as the record. |

Shortcodes that stay:

- `[sg_library]`
- `[sg_library type="book|movie|podcast|article"]`
- `[sg_sacred_sounds]`

CPT `sg_library_item`. Sacred Sounds artists, albums, playlists stay in that sibling system.

Live books, movies, articles, and podcasts currently render as page HTML that already uses the plugin classes. Do not replace that live markup with a guessed shortcode while restyling.

## Look she is reviewing

Sandbox first. She reviews in Chrome at 100%.

| Piece | Token |
|---|---|
| Card | `#f5edd9` |
| Hover | `#efe4c8` |
| Card type | `#111111` |
| Card border | `rgba(140, 104, 36, 0.42)` |
| Page | `#1b0f3a` |
| Nav chips on the dark page | gold `#f5d78e`, filling beige on hover |
| Search box | beige field, black type |
| Leave-site box | beige, black type. Title stays **You’re Leaving Sacred Ground** |
| Hero pictures | show whole. Do not crop with `object-fit: cover` |

Landing welcome copy sits on beige cards with black type.

Guides sit on one beige card with black type and underlined links.

Adventures episode cards are beige with black type. Videos keep controls. No autoplay.

Music landing hero file `6f2feffe-f733-4b4f-b8ea-1886f584a7e9.png` exists on the live site. The live page still points at the old Cloudways staging URL. Sandbox uses the live upload. Do not change the live Music page until she says go.

## Do this

1. Read this recipe.
2. Keep the existing Library items, links, pictures, and page IDs.
3. Apply `library-beige.css`. For Guides and Adventures, replace the inline dark styles with the beige card markup in the recipe CSS.
4. Prove it in sandbox.
5. Show it to her in Chrome, at browser zoom **100%**.
6. Put the live CSS and pages on the new look only after she says go.
7. After a live go: clear cache. Open `/library/`, `/library-books/`, `/library-movies/`, `/library-articles/`, `/library-podcasts/`, `/library-sacred-sounds/`, `/library-adventures/`, and `/library/guides/`. Confirm `/`, `/shop/`, `/cart/`, `/checkout/`, and Observatory **22806** still return 200.

Sandbox:

```
python3 data/composites/library-sandbox/build_sandbox.py
python3 -m http.server 9415 --bind 127.0.0.1
```

Then open `http://127.0.0.1:9415/`. Strip the sandbox banner before any live page write.

## Keep working

- Search and filter chips on any page that still has them
- Category jump links on the type pages
- Leave-site modal before Bookshop / IMDb / Apple Podcasts / other outside links
- Library metrics
- Book cards still go to Bookshop.org
- Article cards still open the article on the live website
- Adventures stay on Sacred Ground
- Tarot Death stays banned everywhere else. Do not add it here.

## Do not

- Invent a new Library look
- Wait for Claude HTML. Cursor built this Library.
- Start from the dark cards
- Put gold titles on beige cards
- Publish because sandbox looked right
- Deploy plugin PHP or rewrite live pages until she says go
- Deploy maintenance **1.4.11** as a side effect of this restyle
- Touch mu-plugins
- Change Observatory **22806**
- Autoplay Adventures videos
- Treat `~/Projects/sacred-ground-library` as the GitHub record
