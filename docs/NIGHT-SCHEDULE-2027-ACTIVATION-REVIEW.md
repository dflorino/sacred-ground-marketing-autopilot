# 2027 nighttime schedule — activation review

**Status:** prepared December 29, 2026 for Founder activation review. **Not active.** Nothing uploaded. Nothing scheduled. Nothing published.  
**Source of record:** `config/night_schedule_2027_proposed.json`. `active` is `false`. No publishing code reads this file.  
**Checked December 29, 2026:** 52 plates. 0 missing files. 0 hash mismatches.

Each plate would publish at 8:00 PM America/Chicago the night before its occasion, on Facebook, Instagram, TikTok, and Threads. The caption opens with a tomorrow line.

## January nights in this schedule

| Publish 8:00 PM | Occasion | Plate |
|---|---|---|
| Fri Jan 1 | Sat Jan 2, World Introvert Day | `assets/_look/december-2026/nights/n-jan2-introvert.jpg` |
| Sat Jan 2 | Sun Jan 3, Quadrantid Meteors | `assets/_look/january-2027/nights/01-sun-jan3-meteors.jpg` |
| Wed Jan 6 | Thu Jan 7, New Moon in Capricorn | `assets/_look/december-2026/nights/n-jan8-newmoon-cap.jpg` |
| Sat Jan 9 | Sun Jan 10, Houseplant Day | `assets/_look/december-2026/nights/n-jan10-houseplants.jpg` |
| Sun Jan 10 | Mon Jan 11, 111 Portal | `assets/_look/december-2026/nights/n-jan11-111.jpg` |
| Tue Jan 12 | Wed Jan 13, Make Your Own Dream Come True | `assets/_look/december-2026/nights/n-jan13-dream.jpg` |
| Sat Jan 23 | Sun Jan 24, International Day of Education | `assets/_look/december-2026/nights/n-jan24-education.jpg` |
| Wed Jan 27 | Thu Jan 28, Peaceful Coexistence | `assets/_look/december-2026/nights/n-jan28-peaceful.jpg` |
| Thu Jan 28 | Fri Jan 29, Puzzle Day | `assets/_look/december-2026/nights/n-jan29-puzzle.jpg` |
| Sun Jan 31 | Mon Feb 1, Imbolc | `assets/_look/december-2026/nights/n-feb1-imbolc.jpg` |

The full 52-night table stays in [`NIGHT-SCHEDULE-2027-PROPOSED.md`](NIGHT-SCHEDULE-2027-PROPOSED.md).

## What activation would do

1. Upload each approved plate unchanged.
2. Add each row to `nighttime.date_plates` under its publish date.
3. Simulate every dated night and confirm plate, caption, and four platforms.

Activation still needs a separate publishing authorization. Preparing this review is not that authorization.

## What activation would not fix

Every other 2027 night has no date plate. Under the current code those nights still draw from the old rotation pool, which repeats previously published images. Activating the 52 dated nights does not by itself give the other nights a new unused plate.

If a night has no unused approved image, that night stays held. Do not recycle.

## Still excluded

- 4/4 Portal
- New Year's Eve, duplicate of the 2026 plate
- Galentine's Day
- Random Acts of Kindness
- Hugging Day

## Do not

- Set `active` to true from this review
- Upload or schedule
- Publish
- Fill undated nights with recycled pool images
