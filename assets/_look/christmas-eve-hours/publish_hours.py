#!/usr/bin/env python3
"""Publish the Christmas Eve hours plate now. Does not touch scheduled posts."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from marketing.control import is_paused, phase  # noqa: E402
from marketing.images import is_banned_social_image_url, urls_ever_used  # noqa: E402
from marketing.publish import create_zernio_post, schedule_payload  # noqa: E402

URL = "https://shopsacredground.com/wp-content/uploads/sg-christmas-eve-open-till-3.jpg"
MEDIA_ID = 37078
PRIDE = "Sacred Ground — Chicagoland’s #1 Crystal Shop & Holistic Center."
TAGS = (
    "#SacredGround #ArlingtonHeights #ShopSacredGround "
    "#ChristmasEve #CrystalShop #HolisticCenter"
)
CAPTION = (
    "Christmas Eve at Sacred Ground.\n\n"
    "We're open till 3 PM today.\n\n"
    "Come in and wander. Arlington Heights.\n\n"
    "shopsacredground.com\n"
    "847-749-3922\n\n"
    "Come as you are.\n\n"
    f"{PRIDE}\n\n"
    f"{TAGS}"
)
PLATFORMS = ("facebook", "instagram", "tiktok", "threads")
OUT = Path(__file__).resolve().parent / "published-hours.json"


def load_env() -> None:
    for line in (ROOT / ".env").read_text().splitlines():
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        os.environ.setdefault(key.strip(), val.strip().strip('"').strip("'"))


def draft_for(platform: str) -> dict:
    return {
        "id": f"christmas-eve-hours-2026-12-24-{platform}",
        "fingerprint": f"christmas_eve_hours|2026-12-24|{platform}",
        "platform": platform,
        "campaign": "christmas_eve_hours",
        "timezone": "America/Chicago",
        "image": {"url": URL, "media_id": MEDIA_ID},
        "caption": {
            "text": CAPTION,
            "hook": "Christmas Eve at Sacred Ground. Open till 3 PM.",
            "social_proof": {"first_comment": PRIDE, "claim": PRIDE},
        },
    }


def main() -> None:
    load_env()
    if is_paused() or phase() < 2:
        raise SystemExit(f"autopilot blocked paused={is_paused()} phase={phase()}")
    if not os.environ.get("ZERNIO_API_KEY"):
        raise SystemExit("missing ZERNIO_API_KEY")
    if URL in urls_ever_used():
        raise SystemExit("reuse_blocked")
    if is_banned_social_image_url(URL):
        raise SystemExit("banned_image")
    results = []
    for platform in PLATFORMS:
        payload = schedule_payload(draft_for(platform))
        if not payload.get("publishNow"):
            raise SystemExit(f"{platform} not publishNow")
        if payload.get("scheduledFor"):
            raise SystemExit(f"{platform} unexpectedly scheduled")
        result = create_zernio_post(payload)
        post = (result.get("post") or result) if isinstance(result, dict) else {}
        row = {
            "platform": platform,
            "ok": True,
            "status": post.get("status"),
            "id": post.get("_id") or post.get("id"),
            "url": URL,
        }
        results.append(row)
        print(platform, row["status"], row["id"])
    OUT.write_text(json.dumps({"url": URL, "media_id": MEDIA_ID, "results": results}, indent=2) + "\n")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
