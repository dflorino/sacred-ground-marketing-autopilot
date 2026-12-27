"""January 10 reference stills. One attempt per still, no automatic retries."""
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

CAMPAIGN = "2027-01-10"
MODEL = "x-ai/grok-imagine-image-2.0"
OUT = os.path.join(ROOT, "assets/_look/january-2027/cinematic-jan10-archive")
SEE = os.path.join(ROOT, "assets/_look/january-2027/SEE-THESE/cinematic-jan10-archive")

LOOK = (
    "A frame from a live-action feature film, shot on 35mm film with a 28mm lens. "
    "Photorealistic, natural skin, wood and leather texture, fine film grain, rich warm color. "
    "Warm brass lamplight. No text, no lettering, no readable titles, no logos, no watermark. "
    "Not an illustration, not CGI, not fantasy art, no magical glow, no sparkles, no particles."
)

STILLS: Dict[str, Dict[str, Any]] = {
    "01-reader": {
        "prompt": (
            "A small, cozy, old wood-paneled library reading room, seen straight on from a camera at seated eye "
            "level. The back wall is filled with tall walnut bookshelves packed with colorful leather-bound books "
            "in deep red, emerald, navy and ochre, with plain spines. A low coffered wooden ceiling is visible "
            "across the top of the frame. A woman in her forties with shoulder-length dark brown hair and a "
            "natural, thoughtful face sits facing the camera behind a heavy wooden reading desk in the middle of "
            "the frame. She wears a deep burgundy knit sweater. Her right hand rests on the cover of a large "
            "closed dark brown leather ledger lying on the desk in front of her. A brass desk lamp with a green "
            "shade glows softly beside her. Her face is at about the middle of the frame. The lower quarter of "
            "the frame is the dark wooden front of the desk and the floor. She is alone. " + LOOK
        ),
    },
    "02-archive": {
        "ref": "01-reader",
        "prompt": (
            "Keep this exact woman, her face, hair and burgundy sweater, the same wooden desk, ledger, green desk "
            "lamp, camera position and framing. The ceiling is gone. The same walnut bookshelves now rise "
            "impossibly high, floor after floor of galleries with brass railings and small warm lamps, converging "
            "toward a distant point far above, like an endless archive tower. The ledger on the desk lies open "
            "and she is looking up in quiet wonder. On the left side of the frame, a tall wooden rolling library "
            "ladder runs up the shelves. Partway up the ladder stands an older librarian, a man in his sixties "
            "with white hair and a green cardigan, holding one burgundy leather book. His face is clearly "
            "visible. " + LOOK
        ),
    },
}


def estimate(name: str) -> float:
    return 0.09 if STILLS[name].get("ref") else 0.08


def generate(name: str) -> Dict[str, Any]:
    spec = STILLS[name]
    spend = load_campaign(CAMPAIGN).get("spend") or {}
    if spend.get("scope") != "approved_video_production" or spend.get("further_generation_authorized") is not True:
        raise SystemExit("reference stills are not authorized")
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(SEE, exist_ok=True)
    see = os.path.join(SEE, f"jan10-archive-{name}.jpg")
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
        ref = os.path.join(SEE, f"jan10-archive-{spec['ref']}.jpg")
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
    native = os.path.join(OUT, f"jan10-archive-{name}-native{ext}")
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
