"""January 7 video takes. One attempt per take, no automatic retries."""
from __future__ import annotations

import json
import os
import sys
from typing import Any, Dict

from PIL import Image

from .campaign_files import load_campaign, refuse_locked_rebuild
from .cost import campaign_spent_from_ledger
from .jan7_rush_hour_stills import CAMPAIGN, OUT
from .providers import get_provider
from .validate import inspect_video

MODEL = "x-ai/grok-imagine-video-1.5"
TAKES_DIR = os.path.join(OUT, "takes")

STYLE = (
    " Live-action independent short film, photorealistic, natural winter morning light. "
    "No glow, no particles, no text, no cuts."
)

CAM = "Tripod-locked static camera, no zoom, no camera movement. "

TAKES: Dict[str, Dict[str, Any]] = {
    "t1-slow": {
        "duration": 6,
        "first": "02-woman",
        "prompt": (
            CAM + "The silver-haired woman in the teal coat performs slow, graceful, grounded tai chi, her open "
            "hands drifting outward in a smooth circle, then comes to rest and holds still. The commuters behind "
            "her begin walking briskly across the crosswalk, then gradually slow down more and more until every "
            "one of them is completely frozen mid-stride. The pigeon on the left beats its wings more and more "
            "slowly and hangs motionless in the air. For the final second the entire street is perfectly still. "
            "The taxis stay where they are. Nobody looks at the woman. Same woman, same face, same teal coat." + STYLE
        ),
    },
    "t2-latecomer": {
        "duration": 4,
        "first": "freeze-last",
        "note": "Starts on frame 36 of t1-slow, where the crowd is caught mid-stride.",
        "prompt": (
            CAM + "Time is frozen. The woman in the teal coat, every commuter, the taxis and the pigeon remain "
            "completely motionless like statues for the entire shot. A man in a navy suit carrying a brown "
            "briefcase hurries in from the right edge of the frame at normal speed, walking on the asphalt to "
            "the right of the woman. He stops abruptly, glances around at the frozen people, tugs his jacket "
            "straight, and then holds himself perfectly still in a mid-step pose. He is the only thing that "
            "moves. Same woman, same face, same teal coat." + STYLE
        ),
    },
    "t3-return": {
        "duration": 5,
        "resolution": "720p",
        "first": "held-last",
        "last": "t1-slow-first-last",
        "note": "last_frame is only accepted at 720p, so the return is generated at 720p and upscaled.",
        "prompt": (
            CAM + "The frozen street comes back to life. The woman in the teal coat slowly draws her open hands "
            "back in toward her chest in a smooth tai chi movement, settling into the final pose. The man in the "
            "navy suit turns and hurries away out of the right side of the frame. The commuters resume walking "
            "briskly across the crosswalk. The pigeon flaps its wings and lifts. Smooth, natural, continuous "
            "movement. Same woman, same face, same teal coat." + STYLE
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
        with Image.open(os.path.join(OUT, f"jan7-rush-{name}-native.png")) as im:
            im.convert("RGB").resize((1080, 1920), Image.Resampling.LANCZOS).save(dest, "JPEG", quality=95)
    return dest


def generate(name: str) -> Dict[str, Any]:
    refuse_locked_rebuild(CAMPAIGN)
    camp = load_campaign(CAMPAIGN)
    if camp.get("video_generation_authorized") is not True or (camp.get("spend") or {}).get("scope") != "approved_video_production":
        raise SystemExit("video production is not authorized")
    spec = TAKES[name]
    os.makedirs(TAKES_DIR, exist_ok=True)
    dest = os.path.join(TAKES_DIR, f"jan7-rush-{name}.mp4")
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
