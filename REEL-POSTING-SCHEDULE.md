# Reel / Short posting schedule (Founder guidelines)

Canonical cadence for Sacred Ground **Reels / Shorts** across Instagram, Facebook, TikTok, YouTube Shorts, and Threads.

**Timezone:** America/Chicago (Central) always.  
**Source:** Founder recommendations reflecting large 2026 platform studies (IG, FB, TikTok, YouTube Shorts).  
**How this is posted today:** ML Social **manual / scheduled** posts — **not** Zernio Autopilot cron. Do not invent or activate Autopilot reel automation from this doc alone. See `REELS-PLAN.md` + `AUTOMATION-DRAFT.md` for the separate (still inactive) HeyGen `daily_reel` scaffold.

## North star (Founder Mon Aug 17, 2026 America/Chicago)

Unusual **metaphysics cartoon** series (Sacred Ground / Team Sacred Ground) — fun, distinctive, shareable, series-driven. Goal: reach people who notice something special; not generic crystal-shop content. Organic reach + optional legitimate boosts only (**never** bots / fake engagement). Path to bigger = consistency + brand channels + hooks; discovery by audience/partners, not guaranteed. Reels may eventually replace **some** 5pm image posts when production keeps up — **not daily yet**. Full vision: `REELS-PLAN.md` → North star.

## Hard rule — brand coverage (all SM platforms)

**Founder (Aug 16, 2026):** traction requires every episode on **all** social platforms — brand accounts only.

| Requirement | Rule |
|---|---|
| Platforms | Every episode **must** hit **Facebook + Instagram + TikTok + YouTube + Threads** |
| Accounts | **Sacred Ground brand only** (`shopsacredground` / Sacred Ground page) |
| YouTube | **Sacred Ground brand channel** — **never** personal `@deneeneflorino4711` |
| contentType | Use `reel` or `story` (not plain video alone) |
| FB Story media | **Zernio CDN** (`media.zernio.com`) — WP URLs fail Meta fetch (CF 403) |
| Live posts | Do **not** cancel successful live posts to “fix” coverage |

**Agent gate before publish:** confirm `social_accounts` shows brand YouTube connected. If only personal YouTube is present, **stop** and tell Founder to reconnect brand OAuth — do not ship the Short to personal as a brand substitute.

**Founder click path (connect brand YouTube in ML Social / Zernio):**

1. Open **ML Social → Accounts** (same workspace that shows FB / IG / TikTok Sacred Ground).
2. Click **Connect** / **Add account** → choose **YouTube**.
3. Complete Google OAuth while signed into the **Sacred Ground brand** Google/YouTube channel (not the personal `@deneeneflorino4711` channel).
4. Confirm the new account shows Sacred Ground branding / brand channel name — then tell the agent. Brand YouTube backfill for shipped episodes (S1E1–S1E5) is OK when Founder asks.
5. Optional later: leave personal YouTube disconnected or clearly labeled so agents never pick it for brand episodes.

Until brand YouTube is connected, **brand Shorts for new episodes are blocked** — no agent workaround.

**Connect path (Founder Sep 1 2026):** ML Social **Dashboard** → orange **Zernio settings** → authorize YouTube → pick **@sacredgroundchicagoland**.

## Team Sacred Ground recommended week

| Day | Local time (CT) | Content |
|---|---|---|
| **Tuesday** | **6:00 PM** | Character comedy or clue |
| **Wednesday** | **6:00 PM** | Main story episode |
| **Thursday** | **9:00 AM** | World reveal or decoder |
| **Friday** | **4:00 PM** YouTube Short; **~6:00–7:00 PM** other platforms | Friday short / week closer |

### Platform defaults

| Platform | Default time (CT) | Notes |
|---|---|---|
| Instagram | **6:00 PM** | Weekday default with TikTok / YouTube |
| TikTok | **6:00 PM** | Weekday default |
| YouTube Shorts | **6:00 PM** (Fri Short **4:00 PM**) | Simple weekday default; Friday Short earlier |
| Facebook | **~9:00 AM** | Exception — generally better morning than evening |

### Most important weekly Reel

**Wednesday 6:00 PM Central** — main story episode. Protect this slot when prioritizing the week.

## Simple weekday default

Across **Instagram, TikTok, and YouTube:** prefer **6:00 PM Central**.  
**Facebook** exception: prefer around **9:00 AM Central**.

## Scope / do not confuse with image Autopilot

Still-image Autopilot (Zernio) stays separate:

| Job | Time (CT) | Path |
|---|---|---|
| Morning today/tomorrow | 9:00 AM | Image Autopilot |
| Tuesday meditation | 4:00 PM Tue | Image Autopilot |
| Afternoon spotlight | 5:00 PM | Image Autopilot |
| Week-ahead night | 7:00 PM | Image Autopilot |

This reel/short cadence is for **video** story / comedy / decoder posts. It does **not** enable `campaigns.daily_reel` (scaffold schedule `10:30` in `config/reels.json` remains inactive until video publish is proven). Image Autopilot stays on until Founder says otherwise; reels may later absorb **some** 5pm slots when production keeps up (North star) — not daily yet.

## WordPress Media Library IDs (Founder-confirmed)

Canonical file: **`config/reels_media.json`**. Agents must use these IDs / URLs for ML Social video posts:

| Episode | Library name | Media ID | URL |
|---|---|---|---|
| Season 1 Episode 1 — Store Quest | **S1E1** | **26545** | `https://shopsacredground.com/wp-content/uploads/S1E1-Store-Quest.mp4` |
| Season 1 Episode 2 — Help Team Sacred Ground | **S1E2** | **26738** (plate **26736**) | `https://shopsacredground.com/wp-content/uploads/s01e02-help-team-sacred-ground.mp4` |
| Season 1 Episode 3 — First Crystal | **S1E3-B** | **26795** (plate **26790**) | `https://shopsacredground.com/wp-content/uploads/s01e03b-first-crystal.mp4` |
| Season 1 Episode 9 | **S1E9** | **28256** (was **27385**; plate **27377**) | `https://shopsacredground.com/wp-content/uploads/S1E9.mp4` |
| Season 1 Episode 11 | **S1E11** | **28153** (plate **28137**) | `https://shopsacredground.com/wp-content/uploads/s01e11-gen102-KEEP.mp4` |
| Season 1 Episode 12 — Everybody Act Normal | **S1E12** | **NEVER PUBLISH** | withdrawn; Benz does not appear in Galactic Explorers; do not restore |
| Season 1 Episode 13 | **S1E13** | **28802** (plate **28721**) | `https://shopsacredground.com/wp-content/uploads/ml-persona-20260927-162033-yd4V4U-6134628958.mp4` |
| Season 1 Episode 14 — Moon Crystal | **S1E14** | **29023** (plate **28854**) | `https://shopsacredground.com/wp-content/uploads/ml-persona-20261005-155051-BV1oFo-6449382549.mp4` |
| Season 1 Episode 15 — Crystal Three | **S1E15** | **32241** (plate **32006**) | `https://shopsacredground.com/wp-content/uploads/ml-persona-20261014-192816-bUGMAc-6202044315.mp4` |
| Season 1 Episode 16 — Mars Touchdown | **S1E16** | **34892** (plate **34857**) | `https://shopsacredground.com/wp-content/uploads/ml-persona-20261027-015927-oUFi0c-a565981076.mp4` |
| Season 1 Episode 17 — Three Pyramids | **S1E17** | **34919** (plate **34909**) | `https://shopsacredground.com/wp-content/uploads/ml-persona-20261028-142329-mqua2y-5723776295.mp4` |
| Season 1 Episode 18 — Under the Skylight | **S1E18** | **34949** (plate **34924**) | `https://shopsacredground.com/wp-content/uploads/ml-persona-20261029-053319-9Hw64L-3233531559.mp4` |
| Season 1 Episode 19 — Yellow Merkabah | **S1E19** | **35360** (plate **35093**) | `https://shopsacredground.com/wp-content/uploads/ml-persona-20261105-030017-IzI0HY-f050415273.mp4` |
| Season 1 Episode 20 — Bermuda Tow Yard | **S1E20** | **35691** (plate **35680**) | `https://shopsacredground.com/wp-content/uploads/s01e20-gen127-kobi-try.mp4` |
| Season 1 Episode 21 — Gift Shop | **S1E21** | **35796** (poster **35797**) | `https://shopsacredground.com/wp-content/uploads/giftshop-gen128-globe.mp4` |
| Season 1 Episode 22 — North Pole | **S1E22** | **35941** (poster **35942**) | `https://shopsacredground.com/wp-content/uploads/ml-persona-20261128-152534-2VhkZA-8404582817.mp4` |
| Season 1 Episode 23 — The Negotiation | **S1E23** | **36501** (poster **36502**) | `https://shopsacredground.com/wp-content/uploads/ml-persona-20261213-222558-it5Inq-3024372272.mp4` |
| Holiday Adventure — Christmas Eve | **holiday** | **36471** (poster **36473**) | `https://shopsacredground.com/wp-content/uploads/ml-persona-20261213-173451-rOFqMR-1406872825.mp4` |
| A Gift From Santa – FINAL | **holiday** | **36612** | `https://shopsacredground.com/wp-content/uploads/A-Gift-From-Santa-FINAL.mp4` |

**Do not use** media ID **26546** or `…/s01e01-store-quest.mp4` for S1E1 — use **26545** / `S1E1-Store-Quest.mp4`.  
**S1E2** — KEEP **26738** (not old Lemuria **26537**).  
**S1E3** — KEEP **S1E3-B** media **26795** (not S1E3-A **26743**).  
**S1E9** — USE video **28256** / `S1E9.mp4` (restored KEEP; old **27385** path 404). Plate **27377** (“S1E9 USE plate”) is still-only — never post as the Reel.  
**S1E11** — USE video **28153** only (gen 102). Plate **28137** still-only. Never post gen 101 (**28126** / **28113**) or captioned archive **28125**.  
**S1E12** — **NEVER PUBLISH.** Founder Dec 26 2026: withdrawn because Benz does not want to appear in Galactic Explorers. Do not restore, recreate, publish, redistribute, or put it back on Library Adventures, the Sacred Ground app, or any future episode feed. Keep every other episode on its original number.  
**S1E13** — USE video **28802** only. Plate **28721** still-only. Published all five **Wed Sep 30 2026 6:00 PM** America/Chicago.  
**S1E14** — USE video **29023** only (gen 114). Plate **28854** still-only. Never post archive **29036** / gen 115 or withdrawn plates **28846 / 28847**. All five **Wed Oct 7 2026 6:00 PM** America/Chicago.  
**S1E15** — USE video **32241** only (clip #120). Plate **32006** still-only. WP poster **32243** still-only. Do not post gen **117** / **31680** or sound-only Luca **31687**. All five **Wed Oct 14 2026 ~8:39 PM** America/Chicago.  
**S1E16** — USE video **34892** only (clip #121). Plate **34857** still-only. Doorway **34849** still-only. Poster **34893** still-only. Do not remake. All five **Tue Oct 27 2026 6:00 PM** America/Chicago.  
**S1E17** — USE video **34919** only (clip #122). Plate **34909** still-only. Poster **34920** still-only. Do not remake. All five **Wed Nov 4 2026 6:00 PM** America/Chicago. Instagram bar **2,202 views / 28% skip** — mute-first-frame engine, see `.cursor/rules/galactic-reel-first-frame.mdc`.  
**S1E18** — USE video **34949** only (clip #123). Plate **34924** still-only. Do not remake. Founder Nov 11: all five **Wed Nov 11 2026 6:00 PM** America/Chicago, **once**. Do not repost this video. Next Wednesday is **S1E19**.  
**S1E19** — USE video **35360** only (clip #125). Library title **S1E19**. FileBird **SG Reels (54)**. Plate **35093** still-only. Poster **35361** still-only. Do not remake. All five **Wed Nov 18 2026 6:00 PM** America/Chicago. KEEP cabin plate — do not remake to chase the Martian bar. Next KEEP is **S1E20** media **35691**.  
**S1E20** — USE video **35691** only (clip #127, junkyard). Library title **S1E20**. FileBird **SG Reels (54)**. Plate **35680** still-only. Poster **35692** still-only. Do not remake. Do not post take 2 **35688** or gen 126 **35659**. All five **Wed Nov 25 2026 6:00 PM** America/Chicago. Gift shop **35796** is S1E21.  
**S1E21** — USE video **35796** only (clip #128, gift shop globe). Library title **S1E21**. FileBird **SG Reels (54)**. Poster **35797** still-only. Do not remake. Do not post earlier gift-shop tries. All five **Wed Dec 2 2026 6:00 PM** America/Chicago. Junkyard **35691** is S1E20. Next is **S1E22** media **35941**.  
**S1E22** — USE video **35941** only (clip #129, North Pole landing / Santa village). **SHIPPED** all five evening **Wed Dec 9 2026**. This is the KEEP — not banned. Poster **35942** still-only. Picture-only **36120** is not the reel. Workshop **36179** is **S1E23**.  
**S1E23** — USE video **36501** only (clip #134, The Negotiation). Library title **The Negotiation**. FileBird **SG Reels (54)**. Poster **36502** still-only. Desktop: `The Negotiation.mp4`. **PUBLISHED** all five **Wed Dec 16 2026 6:00 PM** America/Chicago (verified live Dec 21). Replaced workshop **36179** on this slot. Do not remake. Do not roll TopView. Do not post gen 133 tries. Landing **35941** is S1E22.  
**Holiday Adventure — Christmas Eve** — USE video **36471** only (clip #131, sleigh). Library title **Holiday Adventure — Christmas Eve**. FileBird **SG Reels (54)**. Poster **36473** still-only. Desktop: `Holiday Adventure sleigh gen131.mp4`. All five **Thu Dec 24 2026 6:00 PM** America/Chicago — Christmas Eve only, not before. Do not remake. Do not roll TopView.  
**A Gift From Santa – FINAL** — USE video **36612** only (30s, 720×1280, 25,181,128 bytes). FileBird **SG Reels (54)**. All five **Fri Dec 25 2026 12:00 PM (noon)** America/Chicago — Christmas Day, back to back with Holiday Adventure the night before. Founder Dec 21: moved up from the following Wednesday. Do not post earlier tries **36604** / **36609**. Do not remake. Do not roll TopView.

## S1E1 Store Quest (media 26545)

Published Sun Aug 16 evening CT on FB/IG/TikTok + personal YouTube. **Brand YouTube backfill OK** (Founder Sep 1 2026 — prior never-republish lock removed). Do not re-spam FB/IG/TikTok.

### Brand traction (Sacred Ground)

| Surface | Status | When (CT) | Post / URL |
|---|---|---|---|
| **FB Watch** (video) | ✅ brand | 6:45 PM | `6a820b7a323f485ce2f6cd5e` → [watch](https://www.facebook.com/watch/?v=1326169786395522) |
| **FB Reel** | ✅ brand | ~7:05 PM | `6a825050d4b2f7ccc74b778f` → [reel](https://www.facebook.com/reel/2118708588998551) |
| **FB Story** (Zernio CDN) | ✅ brand | ~7:35 PM | `6a825747be9ba353a3d363aa` → stories on Sacred Ground page |
| **IG Reel** | ✅ brand | ~6:57 PM | `6a824e52f73862dcd77323da` → [reel](https://www.instagram.com/reel/DcHsgELka4k/) |
| **IG Story** | ✅ brand | ~7:05 PM | `6a82504ee9b3fe4cc1f571d0` |
| **TikTok** | ✅ brand `@shopsacredground` | 7:30 PM | `6a820b7c323f485ce2f6cde8` → [video](https://www.tiktok.com/@shopsacredground/video/7674791869305441550) |

### Gap — brand YouTube

| Surface | Status | Detail |
|---|---|---|
| **YouTube Short** | ✅ brand `@sacredgroundchicagoland` | Sep 1 backfill | Prior personal post OqDCjr3BPY0 — brand channel is canonical going forward |
| **Sacred Ground YouTube** | ✅ **connected** | Sep 1 2026 | OAuth via ML Social → Zernio settings |

Old wrong-media ids (deleted earlier): `6a8204a952e7ad0aab0854d9` · `6a8204ab23fabe1c288bd828` · `6a8204ac23fabe1c288bd85a` · `6a8204ac52e7ad0aab085527`

WP-only FB Story attempts failed (CF 403) and stay failed — CDN Story above is the keeper.

## S1E2 — KEEP 26738 (old Lemuria 26537 retired)

**Ship:** media **26738** / plate **26736** — Help Team Sacred Ground. Scheduled Wed Aug 19 evening CT (FB/IG/TT/YT).  
Old Lemuria media **26537** remains inventory only — **do not schedule**. Mon Aug 17 drafts cancelled.

## Operational lesson — FB Story media hosting (Sun Aug 16, 2026)

**Do not publish Facebook Stories from shopsacredground.com WordPress media URLs.**

Tonight’s failure: ML Social / Zernio FB Story with a WP-hosted MP4 failed because Cloudflare returns **403** to Meta’s `meta-externalagent` crawler. Meta never fetches the file.

| Path | Result tonight |
|---|---|
| FB Story ← `shopsacredground.com/wp-content/uploads/…` | **Fail** (CF 403 to Meta crawler) |
| FB Story ← **Zernio CDN** (`media.zernio.com`) | **Works** — upload same video there, publish with that URL + `contentType: "story"` |
| Reels / IG Story ← WP URL | May still work; **FB Story specifically needed Zernio CDN** |

### Agent checklist (shorts / Stories)

1. **Brand coverage first:** confirm FB + IG + TikTok + **brand** YouTube are connected. If brand YouTube is missing, stop and ask Founder to OAuth-connect it (see Hard rule above) — do not use personal YT for brand traction.
2. **FB Story:** upload video to Zernio CDN first; use `media.zernio.com` URL — never rely on WP alone.
3. Schedule IG/FB shorts with explicit `contentType: "reel"` or `contentType: "story"` (not plain video alone).
4. Do not rewrite or cancel live/scheduled successful posts unless Founder asks.
5. After brand YouTube is connected: backfill shipped episodes to `@sacredgroundchicagoland` when Founder asks; schedule new episodes on cadence.
6. **Name in closed captions:** never rely on platform auto-ASR for the Founder’s name (see hard rule below).

## Hard rule — closed captions / name spelling (Founder Aug 16, 2026)

**Correct spelling always:** **Deneene** (D-E-N-E-E-N-E). Never **Denise**. Never incomplete **Deneen**.

Auto closed captions (volume-off viewers) routinely mishear the name. Platform auto-ASR is **not** good enough for Sacred Ground video posts.

| Requirement | Rule |
|---|---|
| Before publish | Burn in correct captions **or** upload / review custom captions (SRT or in-app editor) with **Deneene** spelled correctly |
| Never | Ship relying on unreviewed auto-generated captions for any spoken “Deneene” |
| Post-publish | YouTube Studio can Duplicate & Edit / upload SRT; Meta Page videos may allow caption edit in Business Suite; **IG Reels auto-captions generally lock after publish**; TikTok may allow Edit post → captions on eligible videos only |
| Agent APIs | ML Social MCP (`social_publish` / `social_posts`) has **no** subtitle/caption-track edit — agents cannot fix ASR remotely |

### Founder fix paths (S1E1 Store Quest — live Sun Aug 16, 2026)

Do **not** delete live posts unless a platform forces re-upload.

| Platform | Live URL | Remote agent fix? | Founder action |
|---|---|---|---|
| **YouTube** (personal `@deneeneflorino4711`) | [OqDCjr3BPY0](https://www.youtube.com/watch?v=OqDCjr3BPY0) | **No** (no YT OAuth / caption API in this workspace) | Auto track currently opens with **“I'm Deni.”** — fix to **“I'm Deneene.”** YouTube Studio → Subtitles → English (auto-generated) → **Duplicate and edit** → correct every wrong name → Publish. Or upload a corrected `.srt`. |
| **Facebook Watch** | [watch/?v=1326169786395522](https://www.facebook.com/watch/?v=1326169786395522) | **No** | Meta Business Suite → Content → that video → Edit → Captions / Closed captions → edit auto-generated or upload `.srt` with **Deneene**. (Official help also: Page post → Edit Post → Closed captions.) |
| **Facebook Reel** | [reel/2118708588998551](https://www.facebook.com/reel/2118708588998551) | **No** | Try same Business Suite / Edit path first. If captions are not editable on the Reel surface, options are limited — prefer leaving engagement and fixing via Watch copy if that track is what CC uses, or re-upload only if Founder decides. |
| **Instagram Reel** | [DcHsgELka4k](https://www.instagram.com/reel/DcHsgELka4k/) | **No** | Auto video captions generally **cannot** be edited after publish. Written post caption under the Reel can still be edited (does not fix on-video CC). Fix requires delete + re-upload with corrected Captions sticker / burn-in — **only if Founder accepts losing engagement**. |
| **TikTok** `@shopsacredground` | [video/7674791869305441550](https://www.tiktok.com/@shopsacredground/video/7674791869305441550) | **No** | App → video → **⋯** → **Edit post** → if Captions appear, correct every Denise → **Deneene**. If Edit captions is missing, re-upload with Captions enabled and reviewed before post. |

## Related docs

- `config/accounts.json` — brand FB / IG / TikTok IDs + YouTube brand-missing gate
- `config/reels_media.json` — Founder Media Library IDs (S1E1 / S1E2 / S1E3) + brand coverage + FB Story hosting
- `REELS-PLAN.md` — HeyGen AI-Deneene stack, scaffold status, isolation from image jobs
- `AUTOMATION-DRAFT.md` — image Autopilot jobs + **Active** “SG Reel-building Friday Spencer” (YouTube scrub → `reel-building/`) + inactive “SG Daily Reels 10:30am” HeyGen scaffold (do not activate from this schedule alone)
- `config/reels.json` — scaffold publish config (`auto_publish: false`)
- `data/reels/scripts-batch-01.md` — starter spoken scripts
