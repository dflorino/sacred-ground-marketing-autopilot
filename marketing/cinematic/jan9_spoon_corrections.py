"""January 9 corrected reference stills. One attempt per still, no automatic retries."""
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
from .jan9_spoon_stills import CAMPAIGN, MODEL, OUT, SEE
from .providers import _headers, load_openrouter_key, local_image_to_data_uri

LOOK = (
    "A frame from a live-action independent short film, shot on 35mm film. Photorealistic, natural skin and "
    "material texture, fine film grain, restrained natural color grade. No text, no lettering, no readable "
    "signs, no logos, no watermark. Not an illustration, not CGI, no glow, no sparkles, no particles."
)

CORRECTIONS: Dict[str, Dict[str, Any]] = {
    "05-woman-v2": {
        "refs": ["ref-woman-crop.jpg", "ref-street-crop.jpg"],
        "prompt": (
            "Create a new cinematic shot. The first image is the woman: keep her exact face, dark brown hair "
            "loosely tied back with loose strands, small hoop earring and rust-colored chunky knit sweater. "
            "The second image is the street outside: use those same red brick buildings, limestone cornices, "
            "black cast-iron lampposts and low winter sunlight for the view through the window. "
            "She sits alone at a worn cream laminate diner counter with a ribbed chrome edge. Tight medium "
            "close-up from a three-quarter angle, camera just above counter height, 50mm lens, shallow depth "
            "of field. She is the clear center of the frame. Her face, both hands, her coffee cup and her spoon "
            "are all visible and in sharp focus, grouped together in the central part of the vertical frame. "
            "Directly in front of her on the counter is her own single white coffee cup. Beside it, prominently "
            "placed in the foreground and catching the light, lies one plain stainless steel teaspoon, perfectly "
            "straight and flat. Her hands rest on the counter on either side of the spoon without touching it. "
            "She leans in close, shoulders forward, her eyes locked on that spoon. Her expression is almost "
            "comically serious and completely natural: brows drawn together, lips pressed, jaw set, the total "
            "determination of someone trying to bend the spoon with her mind. She is oblivious to everything "
            "around her. "
            "Behind her is a wide diner window looking out along that same brick street, softly out of focus. "
            "One black lamppost outside is bowed slightly toward her. Far in the soft background a waitress in "
            "a pale blue uniform pours coffee. A charcoal wool coat hangs over the edge of the next stool at the "
            "side of the frame. One white glass pendant lamp is visible above. Low golden winter morning "
            "sunlight comes through the window and rakes across her face and the counter, with deep natural "
            "shadows. There is only one spoon and one cup near her. " + LOOK
        ),
    },
    "06-bending-town-v2": {
        "refs": ["jan9-04-bending-town.jpg"],
        "prompt": (
            "Keep this image exactly as it is: the same camera, the same vaulted brick tunnel, the same rising "
            "road, the same diner, car, man and dog, the same light and color. Change only the street objects. "
            "Every black cast-iron lamppost now bends like soft metal in a long, smooth, dramatic arc toward the "
            "diner at the end of the street, their tops leaning far inward. The bare winter trees also bend in "
            "deep sweeping curves toward the diner, trunks and branches flowing in the same direction. The wire "
            "holding the traffic light curves toward the diner and the traffic light is pulled sideways toward "
            "it. The metal and wood keep crisp real texture. " + LOOK
        ),
    },
}


def estimate(name: str) -> float:
    return round(0.08 + 0.01 * len(CORRECTIONS[name]["refs"]), 2)


def _ref_path(filename: str) -> str:
    for folder in (OUT, SEE):
        path = os.path.join(folder, filename)
        if os.path.isfile(path):
            return path
    raise FileNotFoundError(filename)


def generate(name: str) -> Dict[str, Any]:
    spec = CORRECTIONS[name]
    spend = load_campaign(CAMPAIGN).get("spend") or {}
    if spend.get("scope") != "corrected_reference_stills_only":
        raise SystemExit("corrected reference stills are not authorized")
    see = os.path.join(SEE, f"jan9-{name}.jpg")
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
        "input_references": [
            {"type": "image_url", "image_url": {"url": local_image_to_data_uri(_ref_path(r))}}
            for r in spec["refs"]
        ],
    }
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
    native = os.path.join(OUT, f"jan9-{name}-native{ext}")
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
