# Cinematic morning analytics retrieval

**Checked:** December 26, 2026.  
**Spend this pass:** $0. No new subscription.

Do not invent unavailable numbers. A view is not a booking.

## Facebook and Instagram

Existing integration: Zernio. Accounts connected. Instagram has `instagram_business_manage_insights`. Facebook has `read_insights`. Zernio reports `hasAnalyticsAccess: true`.

MCP `social_posts` returns schedule, caption, and media metadata. It does **not** return views, watch time, saves, or retention.

Live metrics come from the Zernio analytics API with the existing `ZERNIO_API_KEY`. Autopilot does not currently call those endpoints.

Working reads on December 26, 2026:

| Read | Endpoint | What it returned |
|---|---|---|
| Post metrics | `GET /v1/analytics` | 218 Facebook + Instagram posts from Nov 26–Dec 26 |
| Newer post metrics | `GET https://api.zernio.com/v2/metrics/posts` | Same family of post numbers; `completionRate` is `null` |
| Instagram account insights | `GET /v1/analytics/instagram/account-insights` | Account views, reach, saves, profile views, website clicks |
| Instagram followers | `GET /v1/analytics/instagram/follower-history` | Follower count and gain / loss |
| Facebook Page insights | `GET /v1/analytics/facebook/page-insights` | Page media views, video views, video view time, engagements |

`https://zernio.com/api/v2/...` returned 404. The working v2 host is `https://api.zernio.com`.

### Last 30 days, Nov 26–Dec 26, 2026

These are retrieved numbers, not estimates.

**Instagram account insights** (may lag up to 48 hours):

- views 11,248
- reach 2,678
- accounts engaged 82
- total interactions 477
- likes 359
- comments 106
- saves 2
- shares 5
- profile views 114
- website clicks 19
- follows and unfollows 0
- profile link taps 0

**Instagram followers:** 1,056. Gained 20. Lost 9.

**Facebook Page insights** (may lag up to 24 hours):

- page media views 23,581
- unique media viewers 9,217
- Page views 1,022
- post engagements 2,234
- Page video views 720
- Page video view time 14,933,759 as returned; unit not independently confirmed
- Page follows 1,770
- followers gained 20
- followers lost 3

**Post-level Facebook + Instagram, 218 posts:**

| | Facebook, 119 posts | Instagram, 99 posts |
|---|---|---|
| impressions | 18,648 | 10,548 |
| reach | 11,559 | 7,523 |
| views | 2,802 | 10,548 |
| likes | 759 | 351 |
| comments | 135 | 102 |
| shares | 52 | 5 |
| saves | 0 | 2 |
| clicks | 718 | 0 |
| website clicks on posts | 0 | 0 |

Instagram Reels in this window returned average watch time and skip rate. Example: Nov 26 tow-yard Reel, 1,244 views, average watch 4,650 ms, skip 49.2%. Facebook Reels returned watch time and replays. Example: Dec 3 gift-shop Reel, 654 views, average watch 9,963 ms, 137 replays.

**Unavailable or unverified:**

- Completion rate. v1 returned `0` on every post. v2 returned `null`. Treat completion as unavailable.
- Instagram post website clicks. Account-level website clicks exist (19). Post-level website clicks were 0 or `null`.
- Facebook post saves. Returned 0 on every Facebook post in this window.
- One connected account was marked stale at last sync. Which account was not named in the overview.

### Morning posts in the same window

Posts published near 9:00 AM Chicago, 68 Facebook + Instagram records:

- Instagram: 33 posts, 2,492 views, 1,600 reach, 83 likes, 32 comments, 1 share, 0 saves
- Facebook: 35 posts, 4,903 impressions, 3,100 reach, 99 views, 181 likes, 34 comments, 10 shares, 151 clicks, 0 saves

Dec 26 morning Instagram still: 14 views, 11 reach. That is a current baseline, not a cinematic result.

## Website analytics

Live homepage on December 26, 2026 had no Google tag, no MonsterInsights script, and no Meta pixel.

| Source | Status |
|---|---|
| MonsterInsights | Installed, **inactive**. Historical GA4 connection remains in WordPress options. It is not collecting on the live site. |
| Rank Math Google Analytics | Active plugin. Measurement ID empty. Not collecting. |
| MiniLaunch `wp_ml_analytics_hits` | 207,983 hits from Aug 1 to Oct 22, 2026. No hits after Oct 22. Not a current January source. |
| MiniLaunch referrers in that old window | empty / direct 202,026; Google 3,996; Facebook 1,409; Instagram 125; other 427 |
| MiniLaunch UTM hits | 288. `ig` 134. `chatgpt.com` 149. |

Current website visit counts for January cinematic mornings are **unavailable** until a live collector is actually recording.

## Booking attribution

Fluent Booking table `wp_fcal_bookings` holds 3,556 bookings from Jan 6, 2024 through Dec 26, 2026. Last 30 days: 187 bookings.

| Field | What exists |
|---|---|
| `utm_source` | 5 bookings. `ig` 3. `chatgpt.com` 2. |
| `utm_campaign` | 0 |
| `source_url` | 3,366 bookings. 3,366 contain shopsacredground.com. 38 contain Facebook. 0 contain Instagram. |
| UTM on the booking page | Not a reliable campaign path today |

A morning view cannot currently be tied to a practitioner booking except in those 5 UTM cases. Do not claim booking conversion from social views.

## What January evaluation can use now

Available now:

- Facebook and Instagram views, reach, impressions, likes, comments, shares
- Instagram saves, skip rate, average watch time
- Facebook Reel watch time and replays
- Instagram account website clicks and profile views
- Facebook Page video views and engagements
- Fluent booking counts by date and practitioner

Not available now:

- completion rate
- current website sessions
- campaign-level booking attribution
- a finished Autopilot report that joins a morning film to those numbers

No new analytics subscription is required to read the Zernio numbers already available. Do not buy MonsterInsights, Site Kit, or another tracker without approval.
