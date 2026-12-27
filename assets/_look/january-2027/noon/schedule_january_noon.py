#!/usr/bin/env python3
"""Schedule January 2027 noon event posts. Does not touch 5pm, 8pm, or Tuesday 4pm."""

from __future__ import annotations

import json
import os
import sys
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))

from marketing.publish import create_zernio_post, schedule_payload  # noqa: E402

CT = ZoneInfo("America/Chicago")
OUT = Path(__file__).resolve().parent / "scheduled-noon.json"
BASE = "https://shopsacredground.com/wp-content/uploads/"
PRIDE = "Sacred Ground — Chicagoland’s #1 Crystal Shop & Holistic Center."
TAGS = "#SacredGround #ArlingtonHeights #ShopSacredGround #ChicagoEvents #CrystalShop #HolisticCenter"

# Uploaded plates. Spirit 101 uses the revised -1 files so Jan 14 and Jan 28 are not the same picture.
MEDIA = {
    "01-burning-bowl-one-week.jpg": (37044, BASE + "01-burning-bowl-one-week.jpg"),
    "03-burning-bowl-tomorrow.jpg": (37045, BASE + "03-burning-bowl-tomorrow.jpg"),
    "04-lisa-one-week.jpg": (37046, BASE + "04-lisa-one-week.jpg"),
    "05-lisa-tomorrow.jpg": (37047, BASE + "05-lisa-tomorrow.jpg"),
    "06-spoon-one-week.jpg": (37048, BASE + "06-spoon-one-week.jpg"),
    "07-spoon-tomorrow.jpg": (37049, BASE + "07-spoon-tomorrow.jpg"),
    "08-sonic-one-week.jpg": (37050, BASE + "08-sonic-one-week.jpg"),
    "09-sonic-tomorrow.jpg": (37051, BASE + "09-sonic-tomorrow.jpg"),
    "10-spirit14-one-week.jpg": (37074, BASE + "10-spirit14-one-week-1.jpg"),
    "11-spirit14-tomorrow.jpg": (37075, BASE + "11-spirit14-tomorrow-1.jpg"),
    "12-craft-one-week-v2.jpg": (37291, BASE + "12-craft-one-week-v2.jpg"),
    "13-craft-tomorrow-v2.jpg": (37292, BASE + "13-craft-tomorrow-v2.jpg"),
    "14-cheryl-one-week.jpg": (37056, BASE + "14-cheryl-one-week.jpg"),
    "15-cheryl-tomorrow.jpg": (37057, BASE + "15-cheryl-tomorrow.jpg"),
    "16-tarot-astro-one-week.jpg": (37058, BASE + "16-tarot-astro-one-week.jpg"),
    "17-tarot-astro-tomorrow.jpg": (37059, BASE + "17-tarot-astro-tomorrow.jpg"),
    "18-ednight-one-week.jpg": (37060, BASE + "18-ednight-one-week.jpg"),
    "19-ednight-tomorrow.jpg": (37061, BASE + "19-ednight-tomorrow.jpg"),
    "20-tarotheads-one-week.jpg": (37062, BASE + "20-tarotheads-one-week.jpg"),
    "21-tarotheads-tomorrow.jpg": (37063, BASE + "21-tarotheads-tomorrow.jpg"),
    "22-stillness-one-week.jpg": (37064, BASE + "22-stillness-one-week.jpg"),
    "23-stillness-tomorrow.jpg": (37065, BASE + "23-stillness-tomorrow.jpg"),
    "24-selenite-one-week.jpg": (37066, BASE + "24-selenite-one-week.jpg"),
    "25-selenite-tomorrow.jpg": (37067, BASE + "25-selenite-tomorrow.jpg"),
    "26-genekeys-one-week.jpg": (37068, BASE + "26-genekeys-one-week.jpg"),
    "27-genekeys-tomorrow.jpg": (37069, BASE + "27-genekeys-tomorrow.jpg"),
    "28-spirit28-one-week.jpg": (37076, BASE + "28-spirit28-one-week-1.jpg"),
    "29-spirit28-tomorrow.jpg": (37077, BASE + "29-spirit28-tomorrow-1.jpg"),
    "30-circle-one-week.jpg": (37072, BASE + "30-circle-one-week.jpg"),
    "31-circle-tomorrow.jpg": (37073, BASE + "31-circle-tomorrow.jpg"),
}

EVENTS = {
    "burning": {
        "title": "Burning Bowl Ceremony with Karen",
        "when": "Saturday, January 2 · 2:00–4:30 PM",
        "link": "https://shopsacredground.com/karen-burning-bowl/",
        "cta": "Book online",
        "one": "01-burning-bowl-one-week.jpg",
        "tom": "03-burning-bowl-tomorrow.jpg",
    },
    "lisa": {
        "title": "Awaken Your Intuition with Lisa Maria",
        "when": "Friday, January 8 · 7:00–8:30 PM",
        "link": "https://shopsacredground.com/book/lisa-maria-class/",
        "cta": "Book online",
        "one": "04-lisa-one-week.jpg",
        "tom": "05-lisa-tomorrow.jpg",
    },
    "spoon": {
        "title": "Bend the Spoon, Bend the Mind with Lita",
        "when": "Saturday, January 9 · 1:00–2:30 PM",
        "link": "https://shopsacredground.com/lita-bend-the-spoon/",
        "cta": "Book online",
        "one": "06-spoon-one-week.jpg",
        "tom": "07-spoon-tomorrow.jpg",
    },
    "sonic": {
        "title": "Sonic Fusion sound bath with Andre",
        "when": "Saturday, January 9 · 7:00–8:30 PM",
        "link": "https://shopsacredground.com/book/andre-sound-healing/",
        "cta": "Book online",
        "one": "08-sonic-one-week.jpg",
        "tom": "09-sonic-tomorrow.jpg",
    },
    "spirit14": {
        "title": "Spirit 101 with Eve · Creating Your Spiritual Practice",
        "when": "Thursday, January 14 · 7:00–9:00 PM",
        "link": "https://shopsacredground.com/book/spirit-101/",
        "cta": "Book online",
        "one": "10-spirit14-one-week.jpg",
        "tom": "11-spirit14-tomorrow.jpg",
    },
    "craft": {
        "title": "Crafting with Intentions",
        "when": "Friday, January 15 · 7:00–8:30 PM",
        "link": "https://shopsacredground.com/karen-creations/",
        "cta": "Book online",
        "one": "12-craft-one-week-v2.jpg",
        "tom": "13-craft-tomorrow-v2.jpg",
    },
    "cheryl": {
        "title": "New Year Empowerment with Cheryl K",
        "when": "Saturday, January 16 · 1:00–4:30 PM",
        "link": "https://shopsacredground.com/book/cheryl-new-year/",
        "cta": "Book online",
        "one": "14-cheryl-one-week.jpg",
        "tom": "15-cheryl-tomorrow.jpg",
    },
    "tarot-astro": {
        "title": "Tarot & Astrology with Andre",
        "when": "Sunday, January 17 · 12:00–2:00 PM",
        "link": "https://shopsacredground.com/book/tarot-astrology/",
        "cta": "Book online",
        "one": "16-tarot-astro-one-week.jpg",
        "tom": "17-tarot-astro-tomorrow.jpg",
    },
    "ednight": {
        "title": "Reiki Weave · Free Educational Night with Mary Hoyer",
        "when": "Wednesday, January 20 · 7:00–8:30 PM",
        "link": "https://shopsacredground.com/event/free-community-educational-night/",
        "cta": "Free · event page",
        "one": "18-ednight-one-week.jpg",
        "tom": "19-ednight-tomorrow.jpg",
    },
    "tarotheads": {
        "title": "TarotHeads with Andre · Free community night",
        "when": "Thursday, January 21 · 7:00–9:00 PM",
        "link": "https://shopsacredground.com/event/tarotheads-with-andre-free-community-event-2/",
        "cta": "Free · event page",
        "one": "20-tarotheads-one-week.jpg",
        "tom": "21-tarotheads-tomorrow.jpg",
    },
    "stillness": {
        "title": "Sacred Stillness with Tina · Free women’s circle",
        "when": "Saturday, January 23 · 7:00–8:00 PM",
        "link": "https://shopsacredground.com/event/sacred-stillness-a-womens-circle-for-meditation-reflection-connection-love-donations/",
        "cta": "Free · event page",
        "one": "22-stillness-one-week.jpg",
        "tom": "23-stillness-tomorrow.jpg",
    },
    "selenite": {
        "title": "Selenite Wand Workshop",
        "when": "Sunday, January 24 · 3:00–5:00 PM",
        "link": "https://shopsacredground.com/book/selenite-wand/",
        "cta": "Book online",
        "one": "24-selenite-one-week.jpg",
        "tom": "25-selenite-tomorrow.jpg",
    },
    "genekeys": {
        "title": "Unlocking the Gene Keys with Kristie · Free meetup",
        "when": "Wednesday, January 27 · 7:00–8:00 PM",
        "link": "https://shopsacredground.com/event/unlocking-the-gene-keys-a-free-meetup-with-kristie/",
        "cta": "Free · event page",
        "one": "26-genekeys-one-week.jpg",
        "tom": "27-genekeys-tomorrow.jpg",
    },
    "spirit28": {
        "title": "Spirit 101 with Eve · Connecting with Your Spirit Team",
        "when": "Thursday, January 28 · 7:00–9:00 PM",
        "link": "https://shopsacredground.com/book/spirit-101/",
        "cta": "Book online",
        "one": "28-spirit28-one-week.jpg",
        "tom": "29-spirit28-tomorrow.jpg",
    },
    "circle": {
        "title": "Circle of Light with Tina & Lisa Maria",
        "when": "Friday, January 29 · 7:00–8:30 PM",
        "link": "https://shopsacredground.com/book/circle-of-light/",
        "cta": "Book online",
        "one": "30-circle-one-week.jpg",
        "tom": "31-circle-tomorrow.jpg",
    },
}

# Chicago local. Day-before keeps noon. Sonic Fusion day-before uses 7:00 PM
# because Bend the Spoon already has noon on January 8.
# Christmas Day noon stays with the already-scheduled Christmas reel.
POSTS = [
    ("2026-12-26", "12:00", "burning", "one-week"),
    ("2026-12-31", "12:00", "lisa", "one-week"),
    ("2027-01-01", "12:00", "burning", "tomorrow"),
    ("2027-01-02", "12:00", "sonic", "one-week"),
    ("2027-01-03", "12:00", "spoon", "one-week"),
    ("2027-01-04", "12:00", "spirit14", "one-week"),
    ("2027-01-05", "12:00", "craft", "one-week"),
    ("2027-01-06", "12:00", "cheryl", "one-week"),
    ("2027-01-07", "12:00", "lisa", "tomorrow"),
    ("2027-01-08", "12:00", "spoon", "tomorrow"),
    ("2027-01-08", "19:00", "sonic", "tomorrow"),
    ("2027-01-09", "12:00", "tarot-astro", "one-week"),
    ("2027-01-10", "12:00", "ednight", "one-week"),
    ("2027-01-11", "12:00", "tarotheads", "one-week"),
    ("2027-01-12", "12:00", "stillness", "one-week"),
    ("2027-01-13", "12:00", "spirit14", "tomorrow"),
    ("2027-01-14", "12:00", "craft", "tomorrow"),
    ("2027-01-15", "12:00", "cheryl", "tomorrow"),
    ("2027-01-16", "12:00", "tarot-astro", "tomorrow"),
    ("2027-01-17", "12:00", "selenite", "one-week"),
    ("2027-01-18", "12:00", "spirit28", "one-week"),
    ("2027-01-19", "12:00", "ednight", "tomorrow"),
    ("2027-01-20", "12:00", "tarotheads", "tomorrow"),
    ("2027-01-21", "12:00", "genekeys", "one-week"),
    ("2027-01-22", "12:00", "stillness", "tomorrow"),
    ("2027-01-23", "12:00", "selenite", "tomorrow"),
    ("2027-01-24", "12:00", "circle", "one-week"),
    ("2027-01-26", "12:00", "genekeys", "tomorrow"),
    ("2027-01-27", "12:00", "spirit28", "tomorrow"),
    ("2027-01-28", "12:00", "circle", "tomorrow"),
]

PLATFORMS = ("facebook", "instagram", "tiktok", "threads")


def load_env() -> None:
    env_path = ROOT / ".env"
    for line in env_path.read_text().splitlines():
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        os.environ.setdefault(key.strip(), val.strip().strip('"').strip("'"))


def caption_for(key: str, kind: str) -> str:
    ev = EVENTS[key]
    opener = "Tomorrow at Sacred Ground." if kind == "tomorrow" else "Coming up at Sacred Ground."
    return (
        f"{opener}\n\n"
        f"{ev['title']}\n"
        f"{ev['when']}\n"
        f"Arlington Heights\n\n"
        f"{ev['cta']}:\n"
        f"{ev['link']}\n\n"
        f"Or call 847-749-3922\n\n"
        f"Come as you are.\n\n"
        f"{PRIDE}\n\n"
        f"{TAGS}"
    )


def draft_for(day: str, hhmm: str, key: str, kind: str, platform: str) -> dict:
    ev = EVENTS[key]
    file_key = ev["tom"] if kind == "tomorrow" else ev["one"]
    media_id, url = MEDIA[file_key]
    when = datetime.fromisoformat(f"{day}T{hhmm}:00").replace(tzinfo=CT)
    text = caption_for(key, kind)
    return {
        "id": f"noon-{day}-{hhmm.replace(':','')}-{key}-{kind}-{platform}",
        "fingerprint": f"noon_event|{day}|{key}|{kind}|{platform}",
        "platform": platform,
        "campaign": "noon_event",
        "timezone": "America/Chicago",
        "image": {"url": url, "media_id": media_id},
        "caption": {
            "text": text,
            "hook": text.split("\n", 1)[0],
            "social_proof": {"first_comment": PRIDE, "claim": PRIDE},
        },
        "schedule_recommendation": {"recommended_at": when.isoformat()},
    }


def main() -> None:
    load_env()
    if not os.environ.get("ZERNIO_API_KEY"):
        raise SystemExit("missing ZERNIO_API_KEY")
    only_first = "--first" in sys.argv
    dry = "--dry" in sys.argv
    posts = POSTS[:1] if only_first else POSTS
    results = []
    if OUT.exists() and not only_first:
        prior = json.loads(OUT.read_text())
        results.extend(prior.get("results") or [])
    done = {(r["day"], r["time"], r["key"], r["kind"], r["platform"]) for r in results if r.get("ok")}
    for day, hhmm, key, kind in posts:
        for platform in PLATFORMS:
            stamp = (day, hhmm, key, kind, platform)
            if stamp in done:
                print("skip", stamp)
                continue
            draft = draft_for(day, hhmm, key, kind, platform)
            payload = schedule_payload(draft)
            if dry:
                print("DRY", day, hhmm, key, kind, platform, payload.get("scheduledFor"), draft["image"]["url"])
                continue
            try:
                created = create_zernio_post(payload)
                post = created.get("post") or created
                pid = post.get("_id") or post.get("id") or created.get("id")
                status = post.get("status") or created.get("status")
                row = {
                    "ok": True,
                    "day": day,
                    "time": hhmm,
                    "key": key,
                    "kind": kind,
                    "platform": platform,
                    "zernio_id": pid,
                    "status": status,
                    "url": draft["image"]["url"],
                    "scheduledFor": payload.get("scheduledFor"),
                }
                print("OK", day, hhmm, platform, key, kind, pid, status)
            except Exception as exc:
                row = {
                    "ok": False,
                    "day": day,
                    "time": hhmm,
                    "key": key,
                    "kind": kind,
                    "platform": platform,
                    "error": str(exc)[:400],
                }
                print("FAIL", day, hhmm, platform, key, kind, str(exc)[:240])
            results.append(row)
            OUT.write_text(json.dumps({"results": results}, indent=2))
            if not row["ok"]:
                raise SystemExit(1)
    ok = sum(1 for r in results if r.get("ok"))
    print(f"scheduled_ok {ok}")


if __name__ == "__main__":
    main()
