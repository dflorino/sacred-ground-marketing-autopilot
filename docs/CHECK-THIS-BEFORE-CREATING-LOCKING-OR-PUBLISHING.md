# CHECK THIS BEFORE CREATING, LOCKING, OR PUBLISHING

**Founder lock — December 27, 2026.**

Read this before proposing, generating, locking, scheduling, or publishing any Sacred Ground content.

Creating, approving, and publishing are separate decisions. Creative work can run weeks or months ahead without triggering publication or spending.

## Five content statuses

| # | Status | Meaning |
|---|---|---|
| 1 | Concept approved | Permission to create |
| 2 | Created | Awaiting review |
| 3 | Approved and locked | Final creative asset |
| 4 | Scheduled | Authorized to publish |
| 5 | Published | Confirmed live |

Each status is its own decision. Reaching one status never grants the next. The machine-readable list is `config/content_statuses.json`.

## Mandatory rules

### 1. Concept approval before generation or spending

Show the Founder the concept first. Do not generate artwork or video, and do not spend money, until she approves that concept. Paid work also needs its named budget approved. See [`CHECK-THIS-BEFORE-PREMIUM-PAID-PRODUCTION.md`](CHECK-THIS-BEFORE-PREMIUM-PAID-PRODUCTION.md).

### 2. Creative approval before locking

A created asset waits for review. Lock it only after the Founder approves that specific asset. An internal score is not approval.

### 3. Publishing authorization is a separate decision

A creative lock is not permission to publish. Nothing is scheduled until the Founder separately authorizes publication of that asset on that date.

January 2 through January 31, 2027 mornings stay unscheduled unless the Founder separately authorizes that date. On December 27, 2026 at 1:56 PM CT she authorized the mornings locked so far. January 4, 5, 8, 9, 24, and 30 are scheduled. At 2:53 PM CT she authorized the January 7 film. At 3:05 PM CT she moved it to a day Robert is in, because he is the only one who reads with a regular deck of playing cards. It is scheduled for January 12. At 4:31 PM CT she authorized January 10, which is scheduled, and locked the new January 7 film without scheduling it. January 1 fireworks keep their earlier authorization. The hold is enforced by `marketing/publication_holds.py` from `config/publication_holds.json`. A held January morning is released only when its `config/morning_flyers.json` entry is Founder-approved and has `publishing_authorized: true`.

Automatic AI flyer generation is off for every January 2027 morning. Manual creative work is unaffected.

### 4. Miniature cinematic storytelling

Cinematic mornings are little stories: a beginning, an unexpected discovery, a memorable payoff, and a satisfying loop. Beautiful objects, atmosphere, particles, and slow transformations are not enough on their own. The film should be worth watching by itself. Sacred Ground and the day's offerings are the signature at the end.

The story is always linked to a practitioner or offering on that day, so it fits the energy of the day (Founder, December 27, 2026, 3:18 PM CT). Each proposed concept names that link.

Keep the picture moving. A still pause in the middle of a film lasts no more than 2 seconds (Founder, December 27, 2026). A longer freeze looks like the video stopped, and people scrolling will not wait. Show the day's offerings over continuing motion.

### 5. Genuine seamless loops

Design the ending with the beginning. The final frame reconnects with the opening frame, and typography leaves before the return. Review vertical and feed through three consecutive cycles. Full standard: [`CHECK-THIS-BEFORE-CINEMATIC-LOOP.md`](CHECK-THIS-BEFORE-CINEMATIC-LOOP.md).

### 6. Clear, descriptive headlines

The headline plainly names what the post is about. A stranger should understand it at a glance. No riddles.

### 7. No unauthorized recycling of previously published imagery

An image that has already been published is not published again unless the Founder approved that specific repeat. Intentional recurring campaign imagery is recorded as an explicit exception with a reason and a date range. Everything else is unintended repetition. If no unused approved image exists, hold the post.

### 8. No automatic substitution of retired content

When the content assigned to a slot is retired, that slot is held. Automation does not swap in another image and does not reuse the retired caption.

### 9. Permanent exclusion of S1E12

S1E12 is never published, restored, recreated, or synchronized. See `.cursor/rules/s1e12-never-publish.mdc` and `marketing/episode_exclusions.py`.

## Locked cinematic loop review — December 27, 2026

No locked asset was changed, regenerated, or unlocked. Lock records and file hashes are in `config/cinematic_campaigns/`. The MP4 files themselves stay on the Founder's Mac and are excluded from Git.

| Date | Campaign | Loop |
|---|---|---|
| January 4 | THE INVISIBLE TOUCH | **Flagged.** Opening and ending do not match. |
| January 5 | THE BODY. THE MYSTERY. | Closed. |
| January 12 | REALITY HAS OTHER PLANS. | **Flagged.** Opening and ending do not match. Made for January 7 and moved to January 12 for Robert on December 27, 2026, 3:05 PM CT. |
| January 8 | YOUR REFLECTION ALREADY KNOWS. | Closed. The return is the same take in reverse. |
| January 24 | NOT EVERYTHING MADE OF STONE IS MEANT TO STAND STILL. | Seam closed. The crystal bloom at the start of the return flashes on in one frame. |
| January 30 | THREE READINGS. ONE WINTER WINDOW. | Closed. The return is the same take in reverse. |
| January 9 | SPOON BENDING CLASS | Closed. Locked December 27, 2026, 1:56 PM CT. |
| January 7 | TAI CHI GUNG | Closed. v3 locked December 27, 2026, 4:31 PM CT. |
| January 10 | AKASHIC RECORDS READING | Closed. Locked December 27, 2026, 4:31 PM CT. |

January 8, 24, and 30 hold a still frame while the type is on screen, then play the take backward.

## Scheduled cinematic mornings

An approved cinematic morning is wired into `config/morning_flyers.json` with a `cinematic` block and goes out through the existing 9:00 AM CT job. `marketing/cinematic_publish.py` sends the vertical film to Instagram and TikTok and the 4:5 feed film to Facebook and Threads. The post is held if the campaign is not approved for publication, if a file hash no longer matches the locked film, if the film would run on another date, or if an event shown in the film was removed or moved.

The morning safety check inspects sampled video frames with the same detector used for stills. `config/verified_morning_videos.json` records exact files that passed, so a machine without a video decoder accepts only those files. A video that cannot be checked is held.

To withdraw a scheduled cinematic morning, set `publishing_authorized` to false on its `config/morning_flyers.json` entry.
