# Build The Monthly

**Founder lock — December 26, 2026.**

This is the recipe. Next time Claude writes the HTML, rebuild that issue in this architecture. Do not invent a new look. Do not start from the old dark cards, the jump menu, or the larger type.

Read this whole page before touching The Monthly.

Reference HTML, with the locked `<style>` block:

`data/composites/monthly-sandbox/monthly-reference.html`

GitHub copies:

- `dflorino/sacred-ground-marketing-autopilot` → `docs/building-the-monthly.md`
- `dflorino/sacredground-maintenance` → `docs/BUILDING-THE-MONTHLY.md`

## What she hands over

She gets the words and pictures from Claude. That HTML is the issue copy. It is not the finished page.

Jr rebuilds it:

1. Keep January’s architecture. Change the month’s words, pictures, dates, and links.
2. Keep the reference `<style>` block verbatim.
3. Prove it in sandbox.
4. Show it to her in Chrome, at browser zoom **100%**.
5. Publish to live only after she says go.

## Pages

| URL | Page | Rule |
|---|---|---|
| `/earth-ether/` | **22780** | Current issue. Slug stays `earth-ether`. Title stays `Earth & Ether Newsletter`. |
| `/newsletters/` | **23746** | Archive. Newest first. |
| `/earth-ether-<month>-<year>/` | new page | Outgoing issue, only when she says archive it. |
| `/sacred-ground-observatory/` | **22806** | Leave this page shortcode-only: `[earth_ether_observatory]`. |

Kadence meta on **22780** stays:

| Meta | Value |
|---|---|
| `_kad_post_title` | `hide` |
| `_kad_post_layout` | `fullwidth` |
| `_kad_post_vertical_padding` | `hide` |
| `_kad_post_transparent` | `disable` |

Do not change the slug. Do not put a sandbox banner on the live page.

## Look she approved

Observatory-warm beige cards. Black type. Same family as the founder note, not the near-white Observatory panel.

| Token | Value |
|---|---|
| Card | `#f5edd9` |
| Hover card | `#efe4c8` |
| Card type | `#111111` |
| Card border | `rgba(140, 104, 36, 0.42)` |
| Page gradient | `#2a1c4b` → `#1a1133` → `#140d28` → `#1a1133` → `#2a1c4b` |
| Masthead gold | `#ffc63f` / `#ffd77a` |
| Body face | Cormorant Garamond |
| Heading face | Poppins |

Gold labels on beige were unreadable. Card kickers, dates, and prices are black and bold.

No jump menu. No sticky section strip. The issue starts with the hero.

No cream footer band on this page. The site footer is enough.

## Size — 80% is the new 100%

On December 26 she said the page looked right at browser zoom 80%, and too big at 100%. The locked sizes are that 80% view, drawn at 100%.

Do not tell her to zoom the browser. Do not put `zoom: 0.8` on the WordPress body. Scale the Monthly CSS itself.

Locked desktop sizes in the reference file:

| Piece | Size |
|---|---|
| Wrap | `896px` |
| Body | `14.4px` |
| Masthead | `clamp(32px, 4.8vw, 54.4px)` |
| Section heading | `clamp(22.4px, 3.2vw, 32px)` |
| Card body | `16.8px` |
| Card heading | `22.4px` |
| Gift pictures | `176px` |
| Letter portrait column | `176px` |
| Calendar thumb | `96px` |
| Calendar date column | `134.4px` |

The old larger set (`1120px` wrap, `18px` / `21px` / `68px` type, `220px` gifts) is retired.

## Headings

The month theme stays on the hero. January’s hero stayed **Beginning Again**.

The first cards get their own headings. January:

| Card | Heading |
|---|---|
| Welcome | Come As You Are |
| Deneene’s letter | Make Room |

Do not stamp the hero line on the welcome, the letter, and the next card.

## Architecture

Copy the section pattern from `monthly-reference.html`. One self-contained HTML document. Inline CSS. Hosted image URLs.

Order, unless she changes the issue:

1. Hero, then centered masthead
2. Welcome
3. Deneene’s letter
4. New at Sacred Ground
5. Two equal spotlight cards
6. Galactic Adventures, if that issue has it
7. Gifts
8. Practice
9. Library
10. Community Calendar
11. Archive

Rules that stay:

- Show each picture whole. Do not crop a banner with `max-height` plus `object-fit: cover`.
- Two offers sit in two equal cards.
- A long letter or Gift Box note folds. Short pieces stay open.
- `Read more` opens the rest. `Close` folds it back. After Close, scroll that card into view.
- The Gift Box keeps `$44 | Free Shipping` and the button visible under the fold.
- On a narrow screen, grids become one column. The reference `@media (max-width: 820px)` block stays.

## Fold pattern

```html
<details class="sgm-more">
  <summary><span class="sgm-more__open">Read more</span><span class="sgm-more__close">Close</span></summary>
  <!-- rest of the reading -->
</details>
```

Keep the small script at the bottom of the reference file.

## Community Calendar

Facts come from the live calendar, America/Chicago. Do not invent a date, a time, or a name.

Each gathering is one clickable card:

```html
<a class="sgm-event" href="BOOKING-OR-EVENT-URL">
  <div class="sgm-when">Saturday<br>January 2 · 2:00 PM</div>
  <img src="IMAGE" alt="">
  <div>
    <h3>Event name — with Host</h3>
    <p>One short line.</p>
    <span class="sgm-book">Click here to book your spot →</span>
  </div>
</a>
```

The whole card is the link. Hover lifts the card, darkens the border, and uses a pointer. Keep the reference hover CSS.

### Where the card goes

Look up the real page. Open it. Confirm the name. A guessed slug is not a link.

| Kind | Card line | Destination |
|---|---|---|
| Bookable class or session | `Click here to book your spot →` | That event’s Fluent booking page |
| Free community event | `Free · No appointment needed — just come` | That event’s public calendar page |

Free events do not say “click here to book.” They need no appointment.

If a booking page 404s, stop and find the real page. January example: Crafting with Intentions is `/karen-creations/`, not `/event/crafting-with-intention/`.

Use the live public name. January: **Crafting with Intentions**, not Sacred Creations.

Leave off any event she has taken off the calendar. January: Moon Alchemy Masterclass stayed off.

No prices on the gathering cards, except a price already printed on that event’s own public listing if she wants it shown. Do not invent a fee.

A card with no picture uses `sgm-event no-thumb`.

Under the cards, the “Also this month” line can name the regulars, with their real pages.

### January 2027 worked example

These URLs were checked on December 26, 2026. Next month, look every destination up again.

| Gathering | Line | URL |
|---|---|---|
| Burning Bowl — Karen | book | `https://shopsacredground.com/karen-burning-bowl/` |
| Meditation | free | `https://shopsacredground.com/event/meditation-free-community-event/` |
| Bend the Spoon — Lita | book | `https://shopsacredground.com/lita-bend-the-spoon/` |
| Sonic Fusion — Andre | book | `https://shopsacredground.com/book/andre-sound-healing/` |
| Spirit 101 — Eve | book | `https://shopsacredground.com/book/spirit-101/` |
| Crafting with Intentions — Karen | book | `https://shopsacredground.com/karen-creations/` |
| New Year Empowerment — Cheryl K | book | `https://shopsacredground.com/book/cheryl-new-year/` |
| Reiki Share | free | `https://shopsacredground.com/event/reiki-share-free-community-event/` |
| Sacred Stillness — Tina | free | `https://shopsacredground.com/event/sacred-stillness-a-womens-circle-for-meditation-reflection-connection-love-donations/` |
| Selenite Wand | book | `https://shopsacredground.com/book/selenite-wand/` |
| Unlocking the Gene Keys — Kristie | free | `https://shopsacredground.com/event/unlocking-the-gene-keys-a-free-meetup-with-kristie/` |
| Circle of Light | book | `https://shopsacredground.com/book/circle-of-light/` |

## Words

- Founder signs **Deneene**.
- Practitioners by first name. Disambiguate duplicates.
- Never “metaphysical store.”
- Never “gifts” for intuitive ability. A present, a gift card, and The Gift Box are fine.
- No emojis in the body.
- No `todo` or `imgslot` in a finished issue.
- Tarot Death stays off this page.

## Sandbox

Serve the rebuilt file locally. January used:

`python3 -m http.server 9401 --directory data/composites/monthly-sandbox`

Sandbox file: `january-cream.html`. It may carry a sandbox banner. The live file may not.

Walk it before asking her:

1. Every image loads.
2. Beige cards, black type.
3. Welcome and letter headings are not the hero line repeated.
4. Read more opens. Close restores, and the card comes back into view.
5. Each calendar card opens the right page.
6. Bookable cards say click here to book. Free cards say no appointment, just come.
7. Hover CSS is present.
8. Gift pictures are the locked size.
9. No jump menu. No Moon Alchemy if she took it off. No retired event name.
10. Phone width stacks to one column and does not scroll sideways.

She reviews in Chrome. Cursor’s browser zoomed the page and is the wrong place for her look.

## Publish

Live waits for her go. Sandbox success is not that go.

When she says go:

1. Save a rollback copy of the current page **22780** content.
2. Build the live HTML from the approved sandbox. Strip the sandbox banner. Wrap it in `<!-- wp:html -->` … `<!-- /wp:html -->`.
3. Write that content to page **22780**. Do not change the slug or the Kadence meta.
4. Read the page back. Confirm beige, headings, calendar links, and no sandbox banner.
5. Clear cache.
6. Open `https://shopsacredground.com/earth-ether/` and walk the same checks as sandbox.
7. Confirm `/`, `/shop/`, `/cart/`, `/checkout/`, and Observatory **22806** still return 200. Observatory body stays shortcode-only.

Archive the outgoing issue only when she says to.

## Do not

- Start the next issue from Claude’s HTML unchanged
- Restore dark cards, gold-on-beige labels, the jump menu, or the larger type
- Guess a booking URL from the event title
- Send a free community event to a Fluent booker
- Repeat the hero heading on the first cards
- Publish because sandbox looked right
- Change TEC or Fluent while building the page, unless she asked for that calendar change separately
- Touch Observatory **22806**
