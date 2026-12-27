# Cursor Automations — expected live schedule (America/Chicago)

Code schedule shipped in `87f5375`. Cursor Cloud Automations **cannot be listed or edited from agent chat** (Automations skill is creation-only; no inventory API). Founder must apply the clicks below in **Cursor → Automations** (or Agents Window → Automations).

| Expected name | Cron / time | Commands | Status |
|---|---|---|---|
| **SG Morning Today 9am Social** | Daily **9:00 AM** America/Chicago (`0 9 * * *` in that TZ — confirm TZ is Chicago, not UTC) | `generate-morning-flyers --start-offset 0 --days 2 --source live-strict` → `run --source live-strict` → `publish-today` | **MUST be Active** — verify after every miss |
| **SG Afternoon Spotlight 5pm Social** | Daily **5:00 PM** America/Chicago (`0 17 * * *`) | `run --source live-strict` → `publish-afternoon-spotlight` | **Active** — do not disable unless Founder asks |
| **SG Week-Ahead 7pm Social** | Daily **7:00 PM** America/Chicago (`0 19 * * *`) | `run --source live-strict` → `publish-week-ahead` | **Leave intact** — only verify Next run shows 7:00 PM CT |
| **SG Tuesday Meditation 4pm Social** | **Tue 4:00 PM** America/Chicago (`0 16 * * 2`) | `run --source live-strict` → `publish-tuesday-meditation` | **Leave intact** — only verify Tuesday 4:00 PM CT |
| **SG Reel-building Friday Spencer** | Weekly **Friday** America/Chicago | Scrub Spencer’s Friday YouTube video → file notes into `dflorino/sacredground-maintenance` `reel-building/` → write a short **Founder recap** at the top of `reel-building/STATUS.md` (6 bullets: title, link, keep, skip, reel-spine yes/no) so she can see it without opening the full scour | **MUST stay Active** — knowledge scrub only; **not** episode / S1E1 publish |
| SG Daily Reels 10:30am | Daily 10:30 AM (scaffold) | none (not wired) | **Inactive** — do not activate |

**Founder holds (December 27, 2026):** `config/publication_holds.json` holds the December 27 night post and the January 2–31 mornings, and turns off automatic flyer generation for January 2027. A publish command that returns `action: skipped` is a hold. Do not publish that slot another way.

Secret on all live image jobs: **`ZERNIO_API_KEY`**. Repo: `dflorino/sacred-ground-marketing-autopilot` · branch `main`.

## INCIDENT — Mon Aug 17, 2026 ~9:35 AM CT (also Sun Aug 16 morning miss)

**Tue Aug 18 afternoon + night miss (Founder Wed Aug 19 ~8:15am CT):** Morning Tue **did** publish (~9:05 AM CT, Einstein flyer). But **zero local drafts** and **no Zernio posts** for Tue `afternoon_spotlight` (5pm), `tuesday_meditation` (4pm), or `week_ahead` (7pm). Autopilot was not paused; campaign `auto_publish` still true. Best evidence: **SG Afternoon Spotlight 5pm Social**, **SG Week-Ahead 7pm Social**, and **Tuesday meditation 4pm** Automations did not run (Inactive / wrong TZ / silent fail). Do **not** backfill those Tue posts unless Founder asks. Founder must verify those three jobs are **Active**, timezone **America/Chicago**, Next run correct.

**Morning Autopilot did not fire** Sun Aug 16 (manual catch-up ~11:13 AM CT) or Mon Aug 17 (no drafts / no Zernio morning posts / flyer for Aug 17 was ready / `control.json` not paused / week-ahead Sun 7pm DID fire). Best evidence: **Cursor morning Automation did not run** (Inactive, wrong TZ, weekdays-only excluding weekend then still missed Monday, or silent fail before publish). Agents cannot see or edit Automations — Founder must verify **SG Morning Today 9am Social** is **Active**, **Every day** (not weekdays-only), timezone **America/Chicago**, Next run **9:00 AM CT**.

**S1E1 “again this morning” (historical):** ML Social showed **no new S1E1 publish Mon morning Aug 17**. Stories staying visible ~24h can look like a reprint — not a new send. Prior agent “never republish” lock **removed Sep 1 2026** per Founder; brand YouTube backfill OK. Image Autopilot still must not auto-publish reels.

### Hard anti-repost rules (reels / one-shots)

1. Image Autopilot jobs (9am / 5pm / 7pm / Tue 4pm) must **never** call reel publish or re-queue finished video episodes unless Founder explicitly asks.
2. `SG Daily Reels 10:30am` stays **Inactive**. Live reel/short cadence for **new** episodes is ML Social one-shots per `REEL-POSTING-SCHEDULE.md` — not that HeyGen scaffold.
3. **SG Reel-building Friday Spencer stays Active** — weekly Spencer YouTube scrub → `reel-building/` filing + report; not shop episode publish.
4. Do not **recycle** the same episode on FB/IG/TikTok without Founder ask. Brand YouTube backfill (Sep 2026) is a one-time catch-up, not a cron pattern.

## Founder clicks — morning (rename + 9am) — DO THIS FIRST after a miss

1. Open **Cursor → Automations**.
2. Find the morning job (likely **SG Morning Tomorrow 9am Social** / old 7am name).
3. **Rename** → **SG Morning Today 9am Social**.
4. **Schedule** → **Every day · 9:00 AM** · timezone **America/Chicago** (confirm Next run is 9:00 AM CT — not 7:00, not 10:00, not UTC). **Not weekdays-only.**
5. **Instructions / prompt** → paste the morning Agent instructions block below (today+tomorrow + flyer ensure + `publish-today` only).
6. Confirm commands are `publish-today` (not week-ahead / afternoon / reel). Campaign key stays `today`.
7. Disable any second Active automation still on 7:00 AM or 10:00 AM, and any job that would **republish finished episodes daily**. Do **not** disable **SG Reel-building Friday Spencer** (Active knowledge scrub).
8. Save · Status **Active**. Checklist: Active · Every day · Next run looks like tomorrow 9:00 AM CT · secret `ZERNIO_API_KEY`.

**Timing note (Aug 9, 2026):** Code + Zernio scheduledFor for Sunday morning were **~9:06 AM CT** (cloud agent lag after a 9:00 trigger). If Facebook looked like 10am, verify the Automation schedule is still 9:00 America/Chicago — agents cannot list/edit Automations from chat.

## Founder clicks — afternoon spotlight (create if missing)

1. Automations → **New automation**.
2. Name: **SG Afternoon Spotlight 5pm Social**.
3. Trigger: schedule · **Every day · 5:00 PM** · **America/Chicago**.
4. Repo/branch: `dflorino/sacred-ground-marketing-autopilot` / `main`.
5. Secret: `ZERNIO_API_KEY`.
6. Instructions → paste the afternoon Agent instructions block below.
7. Save · Status **Active**.
8. Do **not** change week-ahead 7pm or Tuesday 4pm while creating this.

## Founder clicks — verify only (do not retune)

1. **SG Week-Ahead 7pm Social** — Next run **7:00 PM** America/Chicago; commands end with `publish-week-ahead`.
2. **SG Tuesday Meditation 4pm Social** — **Tuesday · 4:00 PM** America/Chicago; commands end with `publish-tuesday-meditation`.

---

# Automation draft — SG Morning Today 9am Social (LIVE)

Daily morning posts for Sacred Ground Marketing Autopilot.

**Status: auto_publish ON.** Every morning at **9:00 AM America/Chicago**: generate **Facebook + Instagram + TikTok + Threads** promoting **today’s full TEC slate**, then **tomorrow**, and publish via Zernio.

Campaign key stays `today` / CLI `publish-today` for compatibility. Content: `include_publish_day: true` + `target_offset_days: 1` (not evening-only). On-image word: `TODAY` when the flyer is publish-day dated; `TOMORROW` when tomorrow-only; skip overlays on prebranded flyers. Caption opener is today-first when today has events — never lead with “tonight” at 9am when daytime sessions exist. Keep `schedule_local_time` at `09:00` unless Founder explicitly wants 10am.

## Image rules (locked)

| Situation | Image used |
|-----------|------------|
| **Date flyer in `morning_flyers.json`** | Thursday-style **equal-card** prebranded flyer (preferred) |
| Specialty match (tarot, reiki, etc.) | Rule library URL (7-day no-repeat) — only if no date flyer URL |
| Multi-event / no specialty | Rotation rules — only if no date flyer |
| **Empty calendar** | Warm visit flyer (generate-if-missing) + visit caption — not storefront-only |

**Equal cards:** multi-event flyers must give every practitioner the same card size (Aug 6 gold standard). Never hero + tiny corner secondary.

**Never put prices on morning flyers** — no `$`, dollar amounts, or ticket costs on the graphic.

Never post without a real media URL.

## Daily commands (Cloud Agent)

```bash
# Prefer weekly prebuild. Morning job ensures today + tomorrow flyers.
python3 -m marketing generate-morning-flyers --days 7 --source live-strict
# Or today+tomorrow only:
# python3 -m marketing generate-morning-flyers --start-offset 0 --days 2 --source live-strict
python3 -m marketing run --source live-strict
python3 -m marketing publish-today
```

Secret required: **`ZERNIO_API_KEY`** (Cursor Cloud Agent secrets).

See also: `docs/MORNING-FLYERS.md`, `.cursor/rules/morning-flyers.mdc`.

## Agent instructions

```
You are running Sacred Ground Marketing Autopilot for the daily morning (today + tomorrow) campaign.

Hard rules:
1. Timezone context is America/Chicago. Shop-local post time is 9:00 AM America/Chicago.
2. Checkout this repo and run from the project root.
3. Content promotes TODAY’s full day (all remaining events — not evening-only), then TOMORROW. Caption opener is today-first when today has events; tomorrow-only wording only if today is empty. Never open with “tonight” at 9am when daytime sessions exist.
4. Ensure morning flyer(s) before drafts. Setting `invent_new_plate_only_when_unscheduled` is ON. **Invent a new plate ONLY if that Chicago day has no row in `config/morning_flyers.json`.** If you must invent: start from one surprising visual idea (Founder Sep 17 bar: birthday sun / orbit — `assets/sg-morning-flyer-2026-09-20-birthday-store.jpg`), not Magritte/Einstein chalkboard. If generate reports `automatic_generation_disabled`: do not generate, upload, or `--force`. If `publish-today` returns `action: skipped`, stop. If generate reports `scheduled_skip` / `already_scheduled` / `held`: use the queued URL, do not mlimg, do not `--force`. `awaiting_founder_review` / `do_not_publish` = do not publish. `do_not_remake` means do not remake the plate — still publish if it is Founder-approved and not held. Founder Sep 18 2026: Sep 19–28 morning plates are unlocked and **do go out** on their own 9am.
   python3 -m marketing generate-morning-flyers --start-offset 0 --days 2 --source live-strict
   Prefer a weekly --days 7 prebuild so 9am is not inventing art cold. Prefer today’s date flyer when today has events. Never pass `--force` from this 9am job.
4b. After flyers, print the next 7 days of afternoon theme readiness (Libra-class miss):
   python3 -m marketing check-slot-readiness --days 7
   If `missing` > 0: say which day/theme has no plate in the 9am summary. Do **not** invent a still from this job. Morning still publishes. The 5pm job will STOP until the plate is wired.
5. Refresh live WordPress / The Events Calendar only:
   python3 -m marketing run --source live-strict
6. If the WordPress/TEC refresh fails: create NO new drafts, do not use stale cache, report wordpress_refresh_failed, and STOP. Do not publish.
7. Never overwrite or recreate a draft that is edited, approved, rejected, skipped, locked, or otherwise reviewed.
8. After a successful live-strict run, publish morning posts:
   python3 -m marketing publish-today
9. Morning IMAGE posts must hit **Facebook + Instagram + TikTok + Threads** (same plate). `publish-today` uses `config/settings.json` platforms — do NOT manually publish only FB+IG via MCP and skip TikTok/Threads. After publish, confirm all four succeeded (or report which failed). Do not publish afternoon_spotlight / week_ahead / tuesday_meditation / spotlight from this job.
10. NEVER publish or republish Reels / video episodes from this image job unless Founder explicitly asks.
11. Summarize: today’s events + tomorrow’s events, platforms (must list FB+IG+TT+Threads), image URL/rule, publish results, plus any `check-slot-readiness` missing afternoon themes in the next 7 days.
```

## Editor checklist — morning

1. Name: **SG Morning Today 9am Social**
2. Schedule: **Every day · 9:00 AM** · timezone **America/Chicago** (not UTC, not 10:00, not weekdays-only)
3. Repo: `dflorino/sacred-ground-marketing-autopilot` · branch `main`
4. Secret: `ZERNIO_API_KEY`
5. Only **one** Active morning automation (disable 7am/10am duplicates)
6. Status: **Active** · Next run looks right (tomorrow 9:00 AM CT)

---

# Automation draft — SG Afternoon Spotlight 5pm Social (LIVE)

Daily single-event afternoon spotlight (Facebook + Instagram + TikTok + Threads).

**Status: auto_publish ON.** Every afternoon at **5:00 PM America/Chicago**.

**Why 5pm:** Meta Insights showed strong early traction on a ~5pm Lions Gate–style promo; leaves a clear gap before 7pm `week_ahead` without stacking too close. Flip `campaigns.afternoon_spotlight.schedule_local_time` to `16:00` for 4pm.

**Content:** one engaging spotlight — prefer tonight’s best remaining evening event; else tomorrow’s standout; else warm brand/visit. Not a full calendar dump (morning + week_ahead already cover the calendar). **Through Halloween 2026:** Founder-locked Witches Night TEC flyer every 5pm; caption lists that day’s other events underneath.

## Daily commands (Cloud Agent)

```bash
python3 -m marketing check-slot-readiness --days 1
python3 -m marketing run --source live-strict
python3 -m marketing publish-afternoon-spotlight
```

Do **not** call `publish-today` or `publish-week-ahead` in this automation.

## Agent instructions

```
You are running Sacred Ground Marketing Autopilot for the daily afternoon_spotlight campaign.

Hard rules:
1. Timezone America/Chicago. Post time 5:00 PM America/Chicago.
2. Checkout this repo and run from the project root.
3. First fail-closed check (Founder Sep 23 2026 — Libra never got made):
   python3 -m marketing check-slot-readiness --days 1
   If it exits 1 / `required_plate_missing`: STOP. Do **not** run. Do **not** invent a generic event still. Report the theme and wait for a plate in `afternoon_spotlight_plates.json`.
4. python3 -m marketing run --source live-strict
5. If TEC refresh fails: create NO drafts, STOP.
6. If `publish-afternoon-spotlight` returns `cinematic_short_owns_slot` (or today is in `afternoon_spotlight_plates.json` → `skip_publish_dates`): STOP. Do not invent a still. Weekly threshold clips (Founder Sep 22): Thu Sep 24 = media **28505**, Thu Oct 1 = **28508**, Thu Oct 8 = **28482**. Those dates need the assigned MP4 on Zernio at 5pm, not a still.
6b. If it returns `required_plate_missing`: STOP the same way. Same class of lock as morning flyers / skip_publish_dates.
7. Otherwise publish only afternoon_spotlight:
   python3 -m marketing publish-afternoon-spotlight
8. Do not publish today / week_ahead / tuesday_meditation.
9. Platforms must be **Facebook + Instagram + TikTok + Threads** (same plate). Do not MCP-publish FB+IG only.
10. NEVER publish or republish Reels / video episodes from this image job unless Founder explicitly asks.
11. Caption is a single-event spotlight (or brand visit), except Witches Night 2026 (Oct 17–31): her TEC flyer + that day’s other events listed underneath. Summarize event + platforms + Zernio links.
```

## Editor checklist — afternoon

1. Name: **SG Afternoon Spotlight 5pm Social**
2. Schedule: **Every day · 5:00 PM** · timezone **America/Chicago** (not weekdays-only)
3. Repo: `dflorino/sacred-ground-marketing-autopilot` · `main`
4. Secret: `ZERNIO_API_KEY`
5. Status: **Active** · Next run looks right
6. Keep separate from morning 9am, Tuesday 4pm meditation, and 7pm week-ahead
7. Do **not** disable this job just because reels may replace some 5pm slots later — wait for Founder

---

# Automation draft — SG Week-Ahead 7pm Social (LIVE)

Daily next-2-days evening planner posts (Facebook + Instagram + TikTok + Threads).

**Status: auto_publish ON.** Every evening at **8:00 PM America/Chicago** (`schedule_local_time` 20:00).

Image: rotate the creative night-sky pack (plus sparse in-season storefront / holiday / full-moon overrides). Schedule list lives in the caption — next **2** days starting tomorrow only (Sat 8pm → Sun+Mon). Do **not** include the publish day’s events; morning/afternoon own tonight.

## Daily commands (Cloud Agent)

```bash
python3 -m marketing run --source live-strict
python3 -m marketing publish-week-ahead
```

Do **not** call `publish-today` in this automation (morning job owns that).

## Agent instructions

```
You are running Sacred Ground Marketing Autopilot for the daily week-ahead (evening planner) campaign.

Hard rules:
1. Timezone context is America/Chicago. Shop-local post time is 8:00 PM America/Chicago.
2. Checkout this repo and run from the project root.
3. Refresh live WordPress / The Events Calendar only:
   python3 -m marketing run --source live-strict
4. If the WordPress/TEC refresh fails: create NO new drafts, do not use stale cache, report wordpress_refresh_failed, and STOP. Do not publish.
5. Never overwrite or recreate a draft that is edited, approved, rejected, skipped, locked, or otherwise reviewed.
6. week_ahead has auto_publish=true. After a successful live-strict run, publish tonight's week-ahead posts only:
   python3 -m marketing publish-week-ahead
   Uses ZERNIO_API_KEY from Cloud Agent secrets. Do not call publish-today.
7. Platforms must be **Facebook + Instagram + TikTok + Threads** (same plate). Do not MCP-publish FB+IG only.
8. Caption lists the next 2 days starting tomorrow only (Sat → Sun+Mon). Never include the publish day’s events. Image from night atmosphere pool (creative night skies + seasonal/holiday storefronts) — never morning specialty art.
9. If there are no events in the next 2 days, report skip and do not invent events. If `publish-week-ahead` returns `action: skipped`, the night is held. Stop.
10. NEVER publish or republish Reels / video episodes from this image job unless Founder explicitly asks.
11. Summarize: event count, platforms (FB+IG+TT+Threads), image URL, publish results.
```

## Editor checklist — evening

1. Name: **SG Week-Ahead 7pm Social**
2. Schedule: **7:00 PM** · confirm **Next run … 7:00 PM CDT** (not 2:00 PM / wrong UTC)
3. Repo: `dflorino/sacred-ground-marketing-autopilot` · `main`
4. Secret: `ZERNIO_API_KEY` (same as morning)
5. Status: **Active**
6. Keep separate from the 9am morning and 5pm afternoon automations

---

# Automation draft — SG Tuesday Meditation 4pm Social (LIVE)

Dedicated Free Community Meditation posts every Tuesday (Facebook + Instagram + TikTok + Threads).

**Status: auto_publish ON.** Every **Tuesday at 4:00 PM America/Chicago**.

**Holiday skips (Chicago local date only):** Christmas Eve, Christmas Day, New Year’s Eve, New Year’s Day. All other Tuesdays must publish — no fail.

Image: the approved date plate in `config/tuesday_meditation_plates.json` (December 29, January 5, 12, and 19). A Tuesday without an assigned plate is held.

## Weekly commands (Cloud Agent)

```bash
python3 -m marketing run --source live-strict
python3 -m marketing publish-tuesday-meditation
```

Do **not** call `publish-today` or `publish-week-ahead` in this automation.

## Agent instructions

```
You are running Sacred Ground Marketing Autopilot for the Tuesday Free Community Meditation campaign.

Hard rules:
1. Timezone context is America/Chicago. Shop-local post time is 4:00 PM America/Chicago on Tuesdays only.
2. Checkout this repo and run from the project root.
3. Refresh live WordPress / The Events Calendar only:
   python3 -m marketing run --source live-strict
4. If the WordPress/TEC refresh fails: create NO new drafts, do not use stale cache, report wordpress_refresh_failed, and STOP. Do not publish.
5. Never overwrite or recreate a draft that is edited, approved, rejected, skipped, locked, or otherwise reviewed.
6. If the run reports draft_skips with reason holiday_skip for tuesday_meditation: that is expected on Christmas Eve, Christmas Day, New Year's Eve, or New Year's Day — report skip and STOP (do not invent a post).
7. If today is not Tuesday, report not_tuesday and STOP.
8. tuesday_meditation has auto_publish=true. After a successful live-strict run on a non-holiday Tuesday, publish today's meditation posts only:
   python3 -m marketing publish-tuesday-meditation
   Uses ZERNIO_API_KEY from Cloud Agent secrets. Do not call publish-today or publish-week-ahead.
9. Caption is the dedicated meditation post (anonymous block only — Founder 2026-08-09: never name who leads): Free Community Meditation / Tuesday night 7:00–8:00 PM (`session_display`) / All are welcome / No sign-up needed / Doors close at 7:05pm (`doors_close_display`). `meditation_hosts.json` is ops-only, not for captions. No door/light goodnight closer. No o'clock. Not the morning Today lineup. Do not regenerate or republish an already-published Tuesday (e.g. leave Aug 4 2026 as-is).
10. Image is the approved date plate in `config/tuesday_meditation_plates.json`. If `publish-tuesday-meditation` returns `action: skipped`, stop.
11. NEVER publish or republish Reels / video episodes from this image job unless Founder explicitly asks.
12. Platforms must be **Facebook + Instagram + TikTok + Threads** (same plate). Do not MCP-publish FB+IG only.
13. Summarize: platforms (FB+IG+TT+Threads), image URL, scheduledFor (should be 4:00 PM America/Chicago unless already past), Zernio post IDs/links.
```

## Editor checklist — Tuesday 4pm

1. Name: **SG Tuesday Meditation 4pm Social**
2. Schedule: **Every Tuesday · 4:00 PM** · timezone **America/Chicago**
3. Repo: `dflorino/sacred-ground-marketing-autopilot` · branch `main`
4. Secret: `ZERNIO_API_KEY` (same as Today / week-ahead)
5. Status: **Active**
6. Keep separate from the 9am morning, 5pm afternoon, and 7pm week-ahead automations

---

# Automation draft — SG Daily Reels 10:30am (SCAFFOLD — NOT LIVE)

Daily AI-Deneene short-form video for **Instagram Reels + Facebook Reels**.

**Status: NOT Active.** Scaffold only. `daily_reel.auto_publish=false`. Do **not** turn this automation on until a 9:16 video has been posted successfully via Zernio/ML Social (or Meta Reels) end-to-end.

Suggested time (scaffold only): **10:30 AM America/Chicago** (late morning — clears 9am morning, 4pm Tuesday meditation, 5pm afternoon, 7pm week-ahead image jobs).

**Founder live reel/short cadence (going forward):** see **`REEL-POSTING-SCHEDULE.md`** — Wed 6pm main episode, Tue/Thu/Fri slots, platform defaults. That cadence is **ML Social scheduled**, not this HeyGen Cloud Agent scaffold. Do not invent Autopilot cron from that doc.

**Image vs reel separation:** `SG Daily Reels 10:30am` (HeyGen scaffold) stays **Inactive**. Image Autopilot (9am/5pm/7pm/Tue4pm) stays separate and must not auto-ship reels. **SG Reel-building Friday Spencer stays Active** (knowledge scrub only).

TikTok / YouTube Shorts = optional later (same asset).

## What works today (do not confuse)

| Path | Status |
|---|---|
| FB+IG **image** posts (Today / week-ahead / Tuesday meditation) via Zernio | **Live** |
| HeyGen generate → hosted MP4 → Zernio/Meta **Reels** | **Not wired** |

## Secrets (when ready)

- `ZERNIO_API_KEY` — social publish (already used by image jobs)
- `HEYGEN_API_KEY`, `HEYGEN_AVATAR_ID`, `HEYGEN_VOICE_ID` — only if API generate (never commit)

## Commands (scaffold / dry only)

```bash
python3 -m marketing reels-status
python3 scripts/heygen_dry_run.py
```

There is **no** `publish-daily-reel` command yet — do not invent one in Cloud Agent until video publish is implemented and tested.

## Agent instructions (future — do not activate)

```
You are running Sacred Ground Marketing Autopilot for the daily_reel campaign (IG + FB Reels).

Hard rules:
1. Timezone America/Chicago. Suggested post time 10:30 AM.
2. Format must be 9:16 video — never post a still as a Reel from this job.
3. Do NOT call publish-today, publish-week-ahead, or publish-tuesday-meditation.
4. auto_publish is false until Founder enables it after a successful video publish proof.
5. If video URL or Reels publish API is missing: report blocked and STOP. Do not fall back to image posts.
6. Caption from welcome-batch rotation or Observatory beneath_surface (yesterday).
7. Summarize: script id, platforms (instagram_reels + facebook_reels), video URL, publish results or blockers.
```

## Editor checklist — only after video path works

1. Name: **SG Daily Reels 10:30am**
2. Schedule: **Daily · 10:30 AM** · timezone **America/Chicago**
3. Repo: `dflorino/sacred-ground-marketing-autopilot` · `main`
4. Secrets: `ZERNIO_API_KEY` (+ optional `HEYGEN_*`)
5. Status: **Inactive** until Founder approves first auto run
6. Keep separate from image automations (9am / 4pm Tue / 5pm / 7pm)

---

## Social proof (shop pride — Aug 11 + Aug 13 2026 email Options A/B/C)

Rotating local-pride lines (not formal award citations) live in `config/social_proof.json`
(`enabled: true`). Primary set = email Options A/B/C (Premier / #1 / Voted #1).
See **docs/SOCIAL-PROOF.md**.

- Captions + Zernio **firstComment** (FB/IG) rotate pride Options A/B/C via
  `marketing/social_proof.py` (**ON**). Founder Aug 14: **every** FB+IG publish
  gets one first comment (`always_first_comment`); caption weave may still rotate.
- **Slot rotation** (Founder Aug 13 ~9:13am CT — no weekday map): within each
  America/Chicago day, `today`→A, `afternoon_spotlight`→B, `week_ahead`→C;
  specialty/4th posts (`tuesday_meditation`, etc.) always **B**. See
  `config/social_proof.json` → `slot_rotation` / `docs/SOCIAL-PROOF.md`.
- On-image overlays **OFF** forever for existing inventory (`badge_on_morning_flyers` /
  `badge_on_night` = false; `never_overlay_existing` = true). Do **not** stamp badges onto
  already-made morning flyers, celestial plates, or night pool creatives.
- Future **NEW** image generations bake pride into the art brief via
  `designed_in_generation_brief()` (`designed_in_required` + `designed_in_on_new_generation`: true) — not a post-hoc sticker. Phrases match Options A/B/C.
- Do **not** republish already-live posts just to add a claim line or badge overlay
