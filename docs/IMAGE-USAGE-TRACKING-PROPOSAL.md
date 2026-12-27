# Persistent image usage tracking — proposal

**Status:** proposal, December 27, 2026. Not built.

## The problem

`marketing/images.py` records image use in `data/state/image_usage.json` when a draft is planned. The scheduled jobs run in the cloud from a fresh copy of GitHub `main`, so that record is never saved back. Each day the job believes the old rotation images are unused and picks them again.

## Proposal

Use the posting service's own history as the permanent record.

1. **Read published history at the start of every job.** Load the scheduled and published posts from Zernio and collect the media each one used. This history already persists outside the job and already includes posts made by hand.
2. **Keep a committed baseline.** Store a snapshot of everything published so far in a new `published_image_history.json` file under `config/`, so the record survives if the service trims old posts.
3. **Match on the file, not only the URL.** Compare the normalized filename and, where available, the media ID or image hash. A re-upload or a CDN copy of the same picture counts as the same picture.
4. **Check twice.** Exclude used images when a draft is planned, and check again at publish time.
5. **Fail closed.** If the history cannot be read, or no unused approved image remains, hold that slot and report why.
6. **Record only real posts.** Count an image as used once it is scheduled or published. A draft that never went out does not use it up.

## Intentional recurring imagery

Some repeats are deliberate. They are allowed only through an explicit entry:

```json
{
  "url": "https://shopsacredground.com/wp-content/uploads/example.jpg",
  "campaign": "afternoon_spotlight",
  "from": "2027-01-01",
  "through": "2027-01-31",
  "weekdays": ["monday", "wednesday"],
  "reason": "Founder-approved monthly offerings flyer",
  "approved_by": "Founder",
  "approved_at": "2026-12-27"
}
```

| Case | Treatment |
|---|---|
| Same plate on Facebook, Instagram, TikTok, and Threads for one post | One use. Allowed. |
| Approved recurring campaign image inside its dates and campaign | Allowed by the explicit entry. |
| Any other previously published image | Unintended repetition. Blocked. |
| Retired image | Blocked. The slot is held. |

The existing `allow_repeat` windows in `config/afternoon_spotlight_plates.json` are the model for these entries.

## What changes once this is on

Nights and afternoons that currently rely on old rotation images will stop posting until new approved images are assigned. That is the intended result, and it should be reviewed before this is switched on.
