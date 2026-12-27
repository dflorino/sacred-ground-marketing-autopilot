"""January 7 reference stills. One attempt per still, no automatic retries."""
from __future__ import annotations

import base64
import json
import os
import sys
import urllib.error
import urllib.request
from typing import Any, Dict

from PIL import Image

from marketing.paths import ROOT

from .campaign_files import load_campaign
from .cost import authorize_billable_request, campaign_spent_from_ledger, record_spend
from .providers import _headers, load_openrouter_key, local_image_to_data_uri

CAMPAIGN = "2027-01-07"
MODEL = "x-ai/grok-imagine-image-2.0"
OUT = os.path.join(ROOT, "assets/_look/january-2027/cinematic-jan7-rush-hour")
SEE = os.path.join(ROOT, "assets/_look/january-2027/SEE-THESE/cinematic-jan7-rush-hour")

LOOK = (
    "A frame from a live-action independent feature film, shot on 35mm film with a 35mm lens. "
    "Photorealistic, natural skin and material texture, fine film grain, restrained natural color grade. "
    "Cold clear January morning. Low golden winter sunlight, long soft shadows, "
    "pale blue sky. No text, no lettering, no readable signs, no logos, no watermark. "
    "Not an illustration, not CGI, not fantasy art, no glow, no sparkles, no particles."
)

STILLS: Dict[str, Dict[str, Any]] = {
    "01-intersection": {
        "prompt": (
            "A busy downtown city intersection during the morning rush. The camera stands at eye level in the "
            "street, looking straight across a wide white-striped crosswalk. Eight to ten commuters in colorful "
            "winter coats, red, mustard, cobalt and camel, hurry across the crosswalk in both directions, caught "
            "mid-stride with a little motion blur. Two yellow taxis wait at the light behind them. Four- and "
            "five-story brick and pale stone buildings rise in the background. One grey pigeon is taking off from "
            "the pavement on the left, wings spread. The center of the crosswalk, in the middle of the frame, is "
            "an open empty space where one person could stand. The lower third of the frame is dark asphalt. "
            + LOOK.replace("sunlight, ", "sunlight rakes in from the left of frame, ")
        ),
    },
    "02-woman": {
        "ref": "01-intersection",
        "prompt": (
            "Keep this exact intersection, camera position, buildings, taxis, commuters, pigeon, lighting and color. "
            "Add one woman in her fifties standing full length in the center of the frame, a few steps closer to "
            "the camera than the commuters, at the near edge of the crosswalk, facing the camera. She is the clear "
            "subject, noticeably larger than the people behind her, with her feet about two thirds of the way down "
            "the frame. She has silver hair in a low bun, a calm, relaxed face with natural skin and no "
            "glamour makeup, and wears a deep teal wool coat over dark trousers. She is in a grounded tai chi "
            "stance, knees softly bent, both hands raised gently in front of her chest with relaxed open palms. "
            "She is perfectly sharp and still while the commuters hurry past on either side of her. Nobody looks "
            "at her. Her whole body is visible and unobstructed. " + LOOK
        ),
    },
}


def estimate(name: str) -> float:
    return 0.09 if STILLS[name].get("ref") else 0.08


def generate(name: str) -> Dict[str, Any]:
    spec = STILLS[name]
    spend = load_campaign(CAMPAIGN).get("spend") or {}
    if spend.get("scope") != "reference_stills_only":
        raise SystemExit("reference stills are not authorized")
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(SEE, exist_ok=True)
    see = os.path.join(SEE, f"jan7-rush-{name}.jpg")
    if os.path.exists(see):
        raise SystemExit(f"{name} already exists")
    cost = estimate(name)
    payload: Dict[str, Any] = {
        "model": MODEL,
        "prompt": spec["prompt"],
        "aspect_ratio": "9:16",
        "resolution": "2K",
        "quality": "medium",
        "n": 1,
        "response_format": "b64_json",
    }
    if spec.get("ref"):
        ref = os.path.join(SEE, f"jan7-rush-{spec['ref']}.jpg")
        payload["input_references"] = [
            {"type": "image_url", "image_url": {"url": local_image_to_data_uri(ref)}}
        ]
    authorize_billable_request(
        campaign=CAMPAIGN, shot=name, provider="openrouter", model=MODEL,
        duration_s=0, resolution="2K", estimated_cost_usd=cost,
    )
    req = urllib.request.Request(
        "https://openrouter.ai/api/v1/images",
        data=json.dumps(payload).encode("utf-8"),
        headers=_headers(load_openrouter_key()),
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=240) as resp:
            result = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"still_http_{exc.code}:{exc.read().decode('utf-8', 'replace')[:800]}") from exc
    usage = result.get("usage") or {}
    actual = float(usage["cost"]) if usage.get("cost") is not None else cost
    job_id = str(result.get("id") or result.get("created") or name)
    record_spend(campaign=CAMPAIGN, shot=name, model=MODEL, job_id=job_id,
                 estimated_cost_usd=cost, actual_cost_usd=actual, status="completed")
    item = (result.get("data") or [{}])[0]
    if item.get("b64_json"):
        blob = base64.b64decode(item["b64_json"])
    elif item.get("url"):
        with urllib.request.urlopen(item["url"], timeout=60) as resp:
            blob = resp.read()
    else:
        raise RuntimeError(f"still_missing_bytes:{name}")
    ext = ".png" if blob[:8] == b"\x89PNG\r\n\x1a\n" else ".jpg"
    native = os.path.join(OUT, f"jan7-rush-{name}-native{ext}")
    with open(native, "wb") as fh:
        fh.write(blob)
    with Image.open(native) as im:
        size = im.size
        im.convert("RGB").save(see, "JPEG", quality=92)
    return {"still": name, "native": os.path.relpath(native, ROOT), "see": os.path.relpath(see, ROOT),
            "size": size, "job_id": job_id, "actual_cost_usd": actual,
            "campaign_spent_usd": campaign_spent_from_ledger(CAMPAIGN)}


if __name__ == "__main__":
    print(json.dumps(generate(sys.argv[1]), indent=2))
