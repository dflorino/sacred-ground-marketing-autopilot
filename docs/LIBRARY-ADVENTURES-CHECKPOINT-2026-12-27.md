# Approved Library and Adventures checkpoint — December 27, 2026

Checkpoint tag: `checkpoint/library-adventures-approved-2026-12-27`

The Founder approved the live Library and Adventures changes on December 27, 2026. This checkpoint records that approved live website state. It made no live website changes.

Machine-readable record: `dflorino/sacredground-maintenance` → `library/checkpoint-2026-12-27/manifest.json`.

## Library plugin 1.4.10

| Item | Approved state |
|---|---|
| Live plugin | Sacred Ground Library **1.4.10**, active |
| Live path | `wp-content/plugins/sacred-ground-library/` |
| Exact copy | `library/checkpoint-2026-12-27/sacred-ground-library-1.4.10/` |
| Stylesheet | `assets/css/sg-library.css?ver=1.4.10-beige` |
| Shortcodes | `[sg_library]`, `[sg_library type="..."]`, `[sg_sacred_sounds]` |
| Item type | `sg_library_item` |

The version number stays 1.4.10. Two PHP lines differ from the earlier 1.4.10:

- `sacred-ground-library.php` line 462 enqueues the stylesheet as `1.4.10-beige` so browsers load the beige design.
- `includes/class-sg-sacred-sounds.php` line 879 loads the Music hero from the live website.

`plugins/sacred-ground-library/` in maintenance is the separate, undeployed **1.4.11** build. Do not deploy it as part of this checkpoint.

## Beige Library design

| Piece | Value |
|---|---|
| Cards | `#f5edd9` |
| Hover | `#efe4c8` |
| Type on cards | `#111111` |
| Border | `rgba(140, 104, 36, 0.42)` |
| Radius | `18px` |
| Titles | Poppins |
| Excerpts and welcome copy | Cormorant Garamond |
| Page background | `#1b0f3a` |
| Adventures episode labels | black bar `#111111` with beige `#f5edd9` text |

The beige overlay is appended to the live `sg-library.css`. Guides 29722–29733 and Adventures 28293 use beige inline markup. Guide `h2` headings carry inline `color:#111111 !important` because the theme Additional CSS paints `.entry-content h2` gold. The recipe file `library-beige.css` includes an extra guide `h2` selector that the live stylesheet does not need.

Page IDs, slugs, items, links, search, filters, the leave-site modal, and metrics are unchanged.

## 66 new covers

24 book covers and 42 movie posters. Each is stored on its Library item in `_sg_lib_image`. The shared `default_image` placeholder is unchanged.

| Type | Title | Item | Media | Cover |
|---|---|---|---|---|
| Book | Be Here Now — Ram Dass | 24456 | 37226 | [24456.jpg](https://shopsacredground.com/wp-content/uploads/24456.jpg) |
| Book | Conversations with God — Neale Donald Walsch | 24392 | 37218 | [24392.jpg](https://shopsacredground.com/wp-content/uploads/24392.jpg) |
| Book | Entangled Life — Merlin Sheldrake | 24403 | 37224 | [24403.jpg](https://shopsacredground.com/wp-content/uploads/24403.jpg) |
| Book | Hands of Light — Barbara Brennan | 24427 | 37213 | [24427.jpg](https://shopsacredground.com/wp-content/uploads/24427.jpg) |
| Book | Life After Life — Raymond Moody | 24434 | 37211 | [24434.jpg](https://shopsacredground.com/wp-content/uploads/24434.jpg) |
| Book | Living Untethered — Michael A. Singer | 24451 | 37207 | [24451-720x1080.jpg](https://shopsacredground.com/wp-content/uploads/24451-720x1080.jpg) |
| Book | Man's Search for Meaning — Viktor Frankl | 24389 | 37214 | [24389.jpg](https://shopsacredground.com/wp-content/uploads/24389.jpg) |
| Book | Meditations — Marcus Aurelius | 24409 | 37217 | [24409.jpg](https://shopsacredground.com/wp-content/uploads/24409.jpg) |
| Book | Messages from the Masters — Brian Weiss | 24438 | 37208 | [24438.jpg](https://shopsacredground.com/wp-content/uploads/24438.jpg) |
| Book | Seven Brief Lessons on Physics — Carlo Rovelli | 24469 | 37215 | [24469.jpg](https://shopsacredground.com/wp-content/uploads/24469.jpg) |
| Book | Silent Spring — Rachel Carson | 24397 | 37209 | [24397.jpg](https://shopsacredground.com/wp-content/uploads/24397.jpg) |
| Book | The Alchemist — Paulo Coelho | 24413 | 37225 | [24413.jpg](https://shopsacredground.com/wp-content/uploads/24413.jpg) |
| Book | The Celestine Vision — James Redfield | 24414 | 37219 | [24414.jpg](https://shopsacredground.com/wp-content/uploads/24414.jpg) |
| Book | The Eighth Tower — John Keel | 24477 | 37212 | [24477.jpg](https://shopsacredground.com/wp-content/uploads/24477.jpg) |
| Book | The Elegant Universe — Brian Greene | 24460 | 37222 | [24460.jpg](https://shopsacredground.com/wp-content/uploads/24460.jpg) |
| Book | The Emerald Tablet (Hermetic text) | 24396 | 37205 | [24396.jpg](https://shopsacredground.com/wp-content/uploads/24396.jpg) |
| Book | The Order of Time — Carlo Rovelli | 24476 | 37216 | [24476.jpg](https://shopsacredground.com/wp-content/uploads/24476.jpg) |
| Book | The Power of Now — Eckhart Tolle | 24474 | 37223 | [24474.jpg](https://shopsacredground.com/wp-content/uploads/24474.jpg) |
| Book | The Ra Contact: Book One — Don Elkins, Carla Rueckert & Jim McCarty | 24393 | 37220 | [24393.jpg](https://shopsacredground.com/wp-content/uploads/24393.jpg) |
| Book | The Untethered Soul — Michael A. Singer | 24472 | 37227 | [24472.jpg](https://shopsacredground.com/wp-content/uploads/24472.jpg) |
| Book | The Wisdom of Trauma — Gabor Maté | 24425 | 37221 | [24425-716x1080.jpg](https://shopsacredground.com/wp-content/uploads/24425-716x1080.jpg) |
| Book | UFO of God — Chris Bledsoe | 24450 | 37206 | [24450-699x1080.jpg](https://shopsacredground.com/wp-content/uploads/24450-699x1080.jpg) |
| Book | Wholeness and the Implicate Order — David Bohm | 24481 | 37210 | [24481.jpg](https://shopsacredground.com/wp-content/uploads/24481.jpg) |
| Book | Why Buddhism Is True — Robert Wright | 24443 | 37196 | [24443.jpg](https://shopsacredground.com/wp-content/uploads/24443.jpg) |
| Movie | About Time | 24560 | 37239 | [24560-682x1080.jpg](https://shopsacredground.com/wp-content/uploads/24560-682x1080.jpg) |
| Movie | Ariel Phenomenon | 24520 | 37246 | [24520-810x1080.jpg](https://shopsacredground.com/wp-content/uploads/24520-810x1080.jpg) |
| Movie | Ashes and Snow | 24587 | 37238 | [24587-724x1080.jpg](https://shopsacredground.com/wp-content/uploads/24587-724x1080.jpg) |
| Movie | Becoming Nobody | 24570 | 37240 | [24570-720x1080.jpg](https://shopsacredground.com/wp-content/uploads/24570-720x1080.jpg) |
| Movie | Common Ground | 24508 | 37244 | [24508.jpg](https://shopsacredground.com/wp-content/uploads/24508.jpg) |
| Movie | Connected: The Hidden Science of Everything | 24531 | 37266 | [24531-691x1080.jpg](https://shopsacredground.com/wp-content/uploads/24531-691x1080.jpg) |
| Movie | Conversations with God | 24556 | 37235 | [24556.jpg](https://shopsacredground.com/wp-content/uploads/24556.jpg) |
| Movie | Cosmos (Carl Sagan) | 24484 | 37252 | [24484-720x1080.jpg](https://shopsacredground.com/wp-content/uploads/24484-720x1080.jpg) |
| Movie | Cosmos (Neil deGrasse Tyson) | 24487 | 37247 | [24487.jpg](https://shopsacredground.com/wp-content/uploads/24487.jpg) |
| Movie | E-Motion | 24496 | 37262 | [24496-815x1080.jpg](https://shopsacredground.com/wp-content/uploads/24496-815x1080.jpg) |
| Movie | Earth | 24533 | 37267 | [24533-729x1080.jpg](https://shopsacredground.com/wp-content/uploads/24533-729x1080.jpg) |
| Movie | Encounters (Netflix) | 24530 | 37249 | [24530.jpg](https://shopsacredground.com/wp-content/uploads/24530.jpg) |
| Movie | Frequency | 24544 | 37263 | [24544-727x1080.jpg](https://shopsacredground.com/wp-content/uploads/24544-727x1080.jpg) |
| Movie | Happy | 24494 | 37258 | [24494-812x1080.jpg](https://shopsacredground.com/wp-content/uploads/24494-812x1080.jpg) |
| Movie | I Know What I Saw | 24535 | 37253 | [24535-765x1080.jpg](https://shopsacredground.com/wp-content/uploads/24535-765x1080.jpg) |
| Movie | Inner Worlds, Outer Worlds | 24582 | 37236 | [24582-743x1080.jpg](https://shopsacredground.com/wp-content/uploads/24582-743x1080.jpg) |
| Movie | Journey of the Universe | 24515 | 37245 | [24515.jpg](https://shopsacredground.com/wp-content/uploads/24515.jpg) |
| Movie | Kiss the Ground | 24532 | 37234 | [24532.jpg](https://shopsacredground.com/wp-content/uploads/24532.jpg) |
| Movie | Love, Heals | 24483 | 37264 | [24483-749x1080.jpg](https://shopsacredground.com/wp-content/uploads/24483-749x1080.jpg) |
| Movie | Moment of Contact | 24529 | 37250 | [24529.jpg](https://shopsacredground.com/wp-content/uploads/24529.jpg) |
| Movie | Out of the Blue | 24516 | 37255 | [24516-810x1080.jpg](https://shopsacredground.com/wp-content/uploads/24516-810x1080.jpg) |
| Movie | Planet Earth | 24536 | 37251 | [24536-757x1080.jpg](https://shopsacredground.com/wp-content/uploads/24536-757x1080.jpg) |
| Movie | Powder | 24545 | 37228 | [24545.jpg](https://shopsacredground.com/wp-content/uploads/24545.jpg) |
| Movie | Ram Dass, Going Home | 24577 | 37257 | [24577-720x1080.jpg](https://shopsacredground.com/wp-content/uploads/24577-720x1080.jpg) |
| Movie | Samadhi Part 1 | 24581 | 37229 | [24581-720x1080.jpg](https://shopsacredground.com/wp-content/uploads/24581-720x1080.jpg) |
| Movie | Samadhi Part 2 | 24584 | 37256 | [24584-720x1080.jpg](https://shopsacredground.com/wp-content/uploads/24584-720x1080.jpg) |
| Movie | Samadhi Part 3 | 24578 | 37231 | [24578-720x1080.jpg](https://shopsacredground.com/wp-content/uploads/24578-720x1080.jpg) |
| Movie | Samsara | 24522 | 37248 | [24522.jpg](https://shopsacredground.com/wp-content/uploads/24522.jpg) |
| Movie | Secrets of the Universe | 24498 | 37254 | [24498.jpg](https://shopsacredground.com/wp-content/uploads/24498.jpg) |
| Movie | Soul | 24549 | 37237 | [24549-675x1080.jpg](https://shopsacredground.com/wp-content/uploads/24549-675x1080.jpg) |
| Movie | Spring, Summer, Fall, Winter… and Spring | 24576 | 37230 | [24576-729x1080.jpg](https://shopsacredground.com/wp-content/uploads/24576-729x1080.jpg) |
| Movie | The Abyss | 24538 | 37265 | [24538-726x1080.jpg](https://shopsacredground.com/wp-content/uploads/24538-726x1080.jpg) |
| Movie | The Connection | 24499 | 37259 | [24499-746x1080.jpg](https://shopsacredground.com/wp-content/uploads/24499-746x1080.jpg) |
| Movie | The Earthing Movie | 24480 | 37260 | [24480-743x1080.jpg](https://shopsacredground.com/wp-content/uploads/24480-743x1080.jpg) |
| Movie | The Mindfulness Movie | 24574 | 37232 | [24574.jpg](https://shopsacredground.com/wp-content/uploads/24574.jpg) |
| Movie | The Power of the Heart | 24575 | 37241 | [24575-771x1080.jpg](https://shopsacredground.com/wp-content/uploads/24575-771x1080.jpg) |
| Movie | The Secret | 24585 | 37242 | [24585-758x1080.jpg](https://shopsacredground.com/wp-content/uploads/24585-758x1080.jpg) |
| Movie | The Shack | 24555 | 37243 | [24555-699x1080.jpg](https://shopsacredground.com/wp-content/uploads/24555-699x1080.jpg) |
| Movie | The Wisdom of Trauma | 24504 | 37269 | [24504-717x1080.jpg](https://shopsacredground.com/wp-content/uploads/24504-717x1080.jpg) |
| Movie | UFOs: Investigating the Unknown | 24518 | 37261 | [24518-720x1080.jpg](https://shopsacredground.com/wp-content/uploads/24518-720x1080.jpg) |
| Movie | Unacknowledged | 24512 | 37268 | [24512-731x1080.jpg](https://shopsacredground.com/wp-content/uploads/24512-731x1080.jpg) |
| Movie | Walk With Me | 24571 | 37233 | [24571-738x1080.jpg](https://shopsacredground.com/wp-content/uploads/24571-738x1080.jpg) |

## 22 Adventures episodes

Page **28293**, `/library-adventures/`. S1E1–S1E11 and S1E13–S1E23 keep their original numbers. Videos use `controls playsinline muted preload="none"` and never autoplay.

| Episode | Title | Video | Poster |
|---|---|---|---|
| 1 | S1E1 — Store Quest | [S1E1-Store-Quest.mp4](https://shopsacredground.com/wp-content/uploads/S1E1-Store-Quest.mp4) | [s1e1-store-quest.jpg](https://shopsacredground.com/wp-content/uploads/s1e1-store-quest.jpg) |
| 2 | S1E2 — Help Team Sacred Ground | [s01e02-help-team-sacred-ground.mp4](https://shopsacredground.com/wp-content/uploads/s01e02-help-team-sacred-ground.mp4) | [ai-generated-Brand-new-vertical-916-family-1787148729.jpg](https://shopsacredground.com/wp-content/uploads/ai-generated-Brand-new-vertical-916-family-1787148729.jpg) |
| 3 | S1E3 — First Crystal | [s01e03b-first-crystal.mp4](https://shopsacredground.com/wp-content/uploads/s01e03b-first-crystal.mp4) | [ai-generated-Brand-new-916-vertical-still-1787241290.jpg](https://shopsacredground.com/wp-content/uploads/ai-generated-Brand-new-916-vertical-still-1787241290.jpg) |
| 4 | S1E4 — First Chamber | [s01e04-first-chamber.mp4](https://shopsacredground.com/wp-content/uploads/s01e04-first-chamber.mp4) | [ai-generated-Brand-new-916-vertical-still-1787793010.jpg](https://shopsacredground.com/wp-content/uploads/ai-generated-Brand-new-916-vertical-still-1787793010.jpg) |
| 5 | S1E5 — Egypt Touchdown | [s01e05-egypt-touchdown.mp4](https://shopsacredground.com/wp-content/uploads/s01e05-egypt-touchdown.mp4) | [ai-generated-Brand-new-916-vertical-still-1787856476.jpg](https://shopsacredground.com/wp-content/uploads/ai-generated-Brand-new-916-vertical-still-1787856476.jpg) |
| 6 | S1E6 — Tut’s Chamber | [s01e06-27096-480p-draft.mp4](https://shopsacredground.com/wp-content/uploads/s01e06-27096-480p-draft.mp4) | [ai-generated-ONE-single-vertical-916-famil-1787949389.jpg](https://shopsacredground.com/wp-content/uploads/ai-generated-ONE-single-vertical-916-famil-1787949389.jpg) |
| 7 | S1E7 — Blue Jewel | [s01e07-27322-480p-draft.mp4](https://shopsacredground.com/wp-content/uploads/s01e07-27322-480p-draft.mp4) | [ai-generated-ONE-single-vertical-916-famil-1788277128.jpg](https://shopsacredground.com/wp-content/uploads/ai-generated-ONE-single-vertical-916-famil-1788277128.jpg) |
| 8 | S1E8 — Merkabah | [s01e08-27352-480p-draft.mp4](https://shopsacredground.com/wp-content/uploads/s01e08-27352-480p-draft.mp4) | [ai-generated-ONE-single-vertical-916-famil-1788449169.jpg](https://shopsacredground.com/wp-content/uploads/ai-generated-ONE-single-vertical-916-famil-1788449169.jpg) |
| 9 | S1E9 | [S1E9.mp4](https://shopsacredground.com/wp-content/uploads/S1E9.mp4) | [ai-generated-One-916-still.-Far-side-Moon-1788543175.jpg](https://shopsacredground.com/wp-content/uploads/ai-generated-One-916-still.-Far-side-Moon-1788543175.jpg) |
| 10 | S1E10 — Watchers Plaza | [s01e10-gen97-KEEP.mp4](https://shopsacredground.com/wp-content/uploads/s01e10-gen97-KEEP.mp4) | [ai-generated-Vertical-916-family-animation-1788726426.jpg](https://shopsacredground.com/wp-content/uploads/ai-generated-Vertical-916-family-animation-1788726426.jpg) |
| 11 | S1E11 — Center of the Moon | [s01e11-gen102-KEEP.mp4](https://shopsacredground.com/wp-content/uploads/s01e11-gen102-KEEP.mp4) | [ai-generated-A-frame-from-a-modern-3D-CGI-a-1789254447.jpg](https://shopsacredground.com/wp-content/uploads/ai-generated-A-frame-from-a-modern-3D-CGI-a-1789254447.jpg) |
| 13 | S1E13 — Alien Spacecraft | [ml-persona-20260927-162033-yd4V4U-6134628958.mp4](https://shopsacredground.com/wp-content/uploads/ml-persona-20260927-162033-yd4V4U-6134628958.mp4) | [ai-generated-A-frame-from-a-modern-3D-CGI-a-1790442940.jpg](https://shopsacredground.com/wp-content/uploads/ai-generated-A-frame-from-a-modern-3D-CGI-a-1790442940.jpg) |
| 14 | S1E14 — Moon Crystal | [ml-persona-20261005-155051-BV1oFo-6449382549.mp4](https://shopsacredground.com/wp-content/uploads/ml-persona-20261005-155051-BV1oFo-6449382549.mp4) | [ai-generated-A-frame-from-a-modern-3D-CGI-a-1790635195.jpg](https://shopsacredground.com/wp-content/uploads/ai-generated-A-frame-from-a-modern-3D-CGI-a-1790635195.jpg) |
| 15 | S1E15 — Crystal Three | [ml-persona-20261014-192816-bUGMAc-6202044315.mp4](https://shopsacredground.com/wp-content/uploads/ml-persona-20261014-192816-bUGMAc-6202044315.mp4) | [ml-persona-20261014-192835-LGRNj7-2225655149.jpg](https://shopsacredground.com/wp-content/uploads/ml-persona-20261014-192835-LGRNj7-2225655149.jpg) |
| 16 | S1E16 — Mars Touchdown | [ml-persona-20261027-015927-oUFi0c-a565981076.mp4](https://shopsacredground.com/wp-content/uploads/ml-persona-20261027-015927-oUFi0c-a565981076.mp4) | [ml-persona-20261027-015941-MTAoPM-3782288501.jpg](https://shopsacredground.com/wp-content/uploads/ml-persona-20261027-015941-MTAoPM-3782288501.jpg) |
| 17 | S1E17 — Three Pyramids | [ml-persona-20261028-142329-mqua2y-5723776295.mp4](https://shopsacredground.com/wp-content/uploads/ml-persona-20261028-142329-mqua2y-5723776295.mp4) | [ml-persona-20261028-142343-1Dj69C-3736712651.jpg](https://shopsacredground.com/wp-content/uploads/ml-persona-20261028-142343-1Dj69C-3736712651.jpg) |
| 18 | S1E18 — Under the Skylight | [ml-persona-20261029-053319-9Hw64L-3233531559.mp4](https://shopsacredground.com/wp-content/uploads/ml-persona-20261029-053319-9Hw64L-3233531559.mp4) | [ai-generated-One-vertical-916-frame-from-a-1793246647.jpg](https://shopsacredground.com/wp-content/uploads/ai-generated-One-vertical-916-frame-from-a-1793246647.jpg) |
| 19 | S1E19 — Yellow into the Merkabah | [ml-persona-20261105-030017-IzI0HY-f050415273.mp4](https://shopsacredground.com/wp-content/uploads/ml-persona-20261105-030017-IzI0HY-f050415273.mp4) | [ml-persona-20261105-030042-wXfmFJ-0713084200.jpg](https://shopsacredground.com/wp-content/uploads/ml-persona-20261105-030042-wXfmFJ-0713084200.jpg) |
| 20 | S1E20 — Bermuda Tow Yard | [s01e20-gen127-kobi-try.mp4](https://shopsacredground.com/wp-content/uploads/s01e20-gen127-kobi-try.mp4) | [ml-persona-20261116-142656-UJvCXA-7826417719.jpg](https://shopsacredground.com/wp-content/uploads/ml-persona-20261116-142656-UJvCXA-7826417719.jpg) |
| 21 | S1E21 — Gift Shop | [giftshop-gen128-globe.mp4](https://shopsacredground.com/wp-content/uploads/giftshop-gen128-globe.mp4) | [ml-persona-20261120-023117-6RrK6Y-3592375322.jpg](https://shopsacredground.com/wp-content/uploads/ml-persona-20261120-023117-6RrK6Y-3592375322.jpg) |
| 22 | S1E22 — North Pole | [ml-persona-20261128-152534-2VhkZA-8404582817.mp4](https://shopsacredground.com/wp-content/uploads/ml-persona-20261128-152534-2VhkZA-8404582817.mp4) | [ml-persona-20261128-152604-uuSbHP-4548303847.jpg](https://shopsacredground.com/wp-content/uploads/ml-persona-20261128-152604-uuSbHP-4548303847.jpg) |
| 23 | S1E23 — The Negotiation | [ml-persona-20261213-222558-it5Inq-3024372272.mp4](https://shopsacredground.com/wp-content/uploads/ml-persona-20261213-222558-it5Inq-3024372272.mp4) | [ml-persona-20261213-222630-faj417-e709471899.jpg](https://shopsacredground.com/wp-content/uploads/ml-persona-20261213-222630-faj417-e709471899.jpg) |

## S1E12 permanent exclusion

S1E12 **Everybody Act Normal** is permanently excluded from publication, restoration, and automated synchronization. Benz does not want to appear in Galactic Explorers.

- Live website: no published post and no post meta reference S1E12.
- `dflorino/sacred-ground-marketing-autopilot` → `marketing/episode_exclusions.py` blocks S1E12 in social publishing and image selection. `publishable_episodes()` is the only approved source for episode feeds and syncs.
- `config/reels_media.json` records `never_publish`, `never_restore`, `exclude_from_sync`, and `exclude_from_feeds`.
- `dflorino/sacredground-maintenance` → `plugins/sacred-ground-library/includes/class-sg-library-reels.php` (undeployed 1.4.11) refuses S1E12 in the seed catalog, on save and restore, in media fields, in queries, and on the shelf.
- `build_sandbox.py` in both repos stops if S1E12 reaches a finished page.
- Rollback of any other Library change must not bring S1E12 back.

## Music page image

The Music hero `6f2feffe-f733-4b4f-b8ea-1886f584a7e9.png` previously loaded from the old Cloudways staging host. It was moved to `https://shopsacredground.com/wp-content/uploads/6f2feffe-f733-4b4f-b8ea-1886f584a7e9.png` on December 27, 2026, before this checkpoint. Both copies are byte-identical (1536 × 1024, MD5 `432eb46f64e46f7fafd0f05edafc7ace`), so the appearance is unchanged. No active Library file or published page references the staging host.

## Backups

- Approved state: `library/checkpoint-2026-12-27/` and `library/live-2026-12-26/after/`.
- Earlier state: `library/live-2026-12-26/before/`.
- Cover images themselves live in the WordPress Media Library. The manifest lists every media ID and URL.
