"""January 9 video takes. One attempt per take, no automatic retries."""
from __future__ import annotations

import json
import os
import sys
from typing import Any, Dict

from PIL import Image

from .campaign_files import load_campaign, refuse_locked_rebuild
from .cost import campaign_spent_from_ledger
from .jan9_spoon_stills import CAMPAIGN, OUT
from .providers import get_provider
from .validate import inspect_video

MODEL = "x-ai/grok-imagine-video-1.5"
TAKES_DIR = os.path.join(OUT, "takes")

STYLE = (
    " Live-action independent short film, photorealistic, natural winter morning light. "
    "No glow, no particles, no text, no cuts."
)

TAKES: Dict[str, Dict[str, Any]] = {
    "t1-interior": {
        "duration": 6,
        "first": "05-woman-v2",
        "prompt": (
            "Locked-off static camera. In the first second the woman naturally lowers her eyes and chin to look "
            "down at the teaspoon on the counter in front of her, then holds that downward stare with completely "
            "serious concentration for the rest of the shot. She stays still and never looks up. "
            "After she looks down, the diner slowly bends toward her like soft metal: the two white pendant lamps "
            "swing inward toward her and stay tilted, the window frame bows gently toward her, the black lamppost "
            "outside curves toward her, and the chrome edge of the counter curves slightly inward. "
            "In the background the waitress keeps pouring coffee, and the stream of coffee arcs sideways through "
            "the air toward the woman. The waitress does not react. "
            "The teaspoon lies perfectly straight and motionless on the counter the entire time. The coffee cup "
            "does not move. The woman's face and sweater stay exactly the same." + STYLE
        ),
    },
    "t2-town": {
        "duration": 4,
        "first": "04-bending-town",
        "note": "1080p rejects last_frame. Generated as an unbending from the approved bending image and played in reverse.",
        "prompt": (
            "Locked-off static camera. The vaulted brick tunnel slowly and smoothly unbends like soft metal: "
            "the brick buildings on both sides straighten and rise back into two ordinary upright rows of "
            "three-story brick buildings lining an open street under a pale blue winter sky. The raised road "
            "settles flat. The cream diner with the green awning stays in place at the end of the street. "
            "Brick and windows stay crisp and real throughout. The man and his dog stand still. The car stays "
            "parked. One continuous physical transformation, no dissolve." + STYLE
        ),
    },
    "t3-release": {
        "duration": 6,
        "first": "t1-interior-last",
        "prompt": (
            "Tripod-locked static camera, no zoom, no camera movement. The woman lets out a small quiet breath, sits up, and turns her head and "
            "shoulders away toward the charcoal coat hanging behind her on the left side of the frame. As she turns away, the diner "
            "eases back to normal: the pendant lamps swing back to hang straight, the window frame and the "
            "lamppost outside straighten, and the counter returns to its original shape. The waitress in the "
            "background continues normally. For the last three seconds the woman stays turned away from the "
            "counter, slowly lifting the coat, with her back and shoulder toward the camera. She never looks "
            "back at the counter. The teaspoon and coffee cup stay untouched and motionless in the foreground. "
            "Same woman, same face, same sweater." + STYLE
        ),
    },
    "t4-return": {
        "duration": 5,
        "resolution": "720p",
        "first": "t3-release-last",
        "last": "t1-interior-first-last",
        "note": "last_frame is only accepted at 720p, so the return is generated at 720p and upscaled.",
        "prompt": (
            "Tripod-locked static camera, no zoom, no camera movement. The woman pauses with her hands on the "
            "coat, leaves the coat hanging where it is, turns back around toward the counter, leans forward and "
            "rests both hands on her coffee cup, settling into the final pose. Smooth, natural, continuous "
            "movement. The teaspoon stays motionless on the counter. The diner and the window stay unchanged. "
            "Same woman, same face, same sweater." + STYLE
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
        with Image.open(os.path.join(OUT, f"jan9-{name}-native.png")) as im:
            im.convert("RGB").resize((1080, 1920), Image.Resampling.LANCZOS).save(dest, "JPEG", quality=95)
    return dest


def generate(name: str) -> Dict[str, Any]:
    refuse_locked_rebuild(CAMPAIGN)
    camp = load_campaign(CAMPAIGN)
    if camp.get("video_generation_authorized") is not True or (camp.get("spend") or {}).get("scope") != "approved_video_production":
        raise SystemExit("video production is not authorized")
    spec = TAKES[name]
    os.makedirs(TAKES_DIR, exist_ok=True)
    dest = os.path.join(TAKES_DIR, f"jan9-{name}.mp4")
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
