"""January 10 video takes. One attempt per take, no automatic retries."""
from __future__ import annotations

import json
import os
import sys
from typing import Any, Dict

from PIL import Image

from .campaign_files import load_campaign, refuse_locked_rebuild
from .cost import campaign_spent_from_ledger
from .jan10_archive_stills import CAMPAIGN, OUT
from .providers import get_provider
from .validate import inspect_video

MODEL = "x-ai/grok-imagine-video-1.5"
TAKES_DIR = os.path.join(OUT, "takes")

STYLE = (
    " Live-action feature film, photorealistic, warm lamplight. Smooth continuous movement. "
    "No magical glow, no particles, no text, no cuts."
)

TAKES: Dict[str, Dict[str, Any]] = {
    "t1-rise": {
        "duration": 6,
        "resolution": "720p",
        "first": "01-reader",
        "last": "02-archive",
        "note": "last_frame is only accepted at 720p, and it pins the archive and the librarian.",
        "prompt": (
            "The woman in the burgundy sweater opens the large leather ledger on the desk. At once the wooden "
            "ceiling lifts away and the bookshelves behind her rise and stretch upward, floor after floor of "
            "galleries and warm lamps unfolding into an impossibly tall archive. She looks up in quiet wonder. "
            "A wooden library ladder glides in from the left with an older white-haired librarian in a green "
            "cardigan standing on it, holding a burgundy book. The camera eases gently to keep her in frame. "
            "Same woman, same face, same burgundy sweater." + STYLE
        ),
    },
    "t2-book": {
        "duration": 6,
        "first": "02-archive",
        "prompt": (
            "Static camera. The older white-haired librarian in the green cardigan steps down the wooden ladder "
            "toward the desk and holds out the burgundy leather book to the woman. She reaches up, takes the "
            "book with both hands, looks at it and smiles warmly. She opens it on the desk beside the open "
            "ledger and begins to read. The librarian stays beside the ladder. Same woman, same face, same "
            "burgundy sweater. Same librarian. The tall archive stays in place." + STYLE
        ),
    },
    "t3-return": {
        "duration": 6,
        "resolution": "720p",
        "first": "t2-book-last",
        "last": "t1-rise-first-last",
        "prompt": (
            "The woman closes the burgundy book and hands it up to the librarian on the ladder. He takes it and "
            "the ladder glides away out of frame to the left. She closes the large ledger on the desk and rests her hand "
            "on its cover. The towering shelves fold back down and the wooden ceiling lowers into place, "
            "returning the room to a small cozy library. The camera eases gently back. Same woman, same face, "
            "same burgundy sweater." + STYLE
        ),
    },
}


def frame_path(name: str) -> str:
    os.makedirs(TAKES_DIR, exist_ok=True)
    dest = os.path.join(TAKES_DIR, f"frame-{name}.jpg")
    if name.endswith("-last"):
        if not os.path.isfile(dest):
            raise FileNotFoundError(dest)
        return dest
    if not os.path.isfile(dest):
        with Image.open(os.path.join(OUT, f"jan10-archive-{name}-native.png")) as im:
            im.convert("RGB").resize((1080, 1920), Image.Resampling.LANCZOS).save(dest, "JPEG", quality=95)
    return dest


def generate(name: str) -> Dict[str, Any]:
    refuse_locked_rebuild(CAMPAIGN)
    camp = load_campaign(CAMPAIGN)
    if camp.get("video_generation_authorized") is not True or (camp.get("spend") or {}).get("scope") != "approved_video_production":
        raise SystemExit("video production is not authorized")
    spec = TAKES[name]
    os.makedirs(TAKES_DIR, exist_ok=True)
    dest = os.path.join(TAKES_DIR, f"jan10-archive-{name}.mp4")
    if os.path.exists(dest):
        raise SystemExit(f"{name} already exists")
    images = 2 if spec.get("last") else 1
    resolution = spec.get("resolution", "1080p")
    rate = {"1080p": 0.25, "720p": 0.14}[resolution]
    cost = round(rate * spec["duration"] + 0.01 * images, 2)
    req: Dict[str, Any] = {
        "campaign": CAMPAIGN, "shot": name, "prompt": spec["prompt"], "duration": spec["duration"],
        "resolution": resolution, "aspect_ratio": "9:16", "first_frame_path": frame_path(spec["first"]),
        "output_path": dest, "estimated_cost_usd": cost, "timeout_s": 900, "poll_s": 10,
    }
    if spec.get("last"):
        req["last_frame_path"] = frame_path(spec["last"])
    result = get_provider(MODEL).submit(req)
    info = inspect_video(dest)
    return {"take": name, "job_id": result["job_id"], "actual_cost_usd": result["actual_cost_usd"],
            "size": [info.get("width"), info.get("height")], "duration_s": info.get("duration_s"),
            "campaign_spent_usd": campaign_spent_from_ledger(CAMPAIGN)}


if __name__ == "__main__":
    print(json.dumps(generate(sys.argv[1]), indent=2))
