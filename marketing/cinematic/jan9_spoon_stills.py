"""January 9 reference stills. One attempt per still, no automatic retries."""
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

CAMPAIGN = "2027-01-09"
MODEL = "x-ai/grok-imagine-image-2.0"
OUT = os.path.join(ROOT, "assets/_look/january-2027/cinematic-jan9-spoon")
SEE = os.path.join(ROOT, "assets/_look/january-2027/SEE-THESE/cinematic-jan9-spoon")

LOOK = (
    "A frame from a live-action independent feature film, shot on 35mm film with a 35mm lens. "
    "Photorealistic, natural skin and material texture, fine film grain, restrained natural color grade. "
    "Cold clear January morning. Low golden winter sunlight, long soft shadows, "
    "pale blue sky. No text, no lettering, no readable signs, no logos, no watermark. "
    "Not an illustration, not CGI, not fantasy art, no glow, no sparkles, no particles."
)

TOWN = (
    "A real small Midwestern downtown main street. Three-story 1910s red and tan brick commercial buildings "
    "with limestone cornices and tall sash windows line both sides. Black cast-iron lampposts, bare winter elm trees, "
    "a single hanging traffic light, a few parked ordinary cars, thin patches of old snow along the curbs. "
    "At the end of the street, centered in the distance, stands a one-story corner diner with a cream-painted "
    "brick front, a dark green awning and large plate-glass windows."
)

DINER = (
    "Inside an authentic, timeless neighborhood diner that has been open for decades. A long worn cream laminate "
    "counter with a ribbed chrome edge runs across the lower part of the frame. Round dark green vinyl stools on "
    "chrome pedestals line the far side of the counter. Simple white glass pendant lamps hang above. Behind the "
    "stools is a wide plate-glass window looking onto the main street. Low winter sunlight pours through the "
    "window and lies in warm bands across the counter."
)

STILLS: Dict[str, Dict[str, Any]] = {
    "01-woman": {
        "ref": "02-diner",
        "prompt": (
            "Keep this exact diner, camera position, window view, waitress, older man, lighting and color. "
            "Add one woman in her early thirties sitting on the empty green stool in the middle right of the "
            "frame, in front of the older man. She is seen in three-quarter view, turned toward the counter on "
            "her left, with the window behind her. She has dark brown hair loosely tied back with a few loose "
            "strands, natural skin with no glamour makeup, and wears a rust-colored chunky knit sweater. A "
            "charcoal wool coat is draped over the empty stool nearest the camera in the lower right corner. "
            "On the counter directly in front of her, place her own white coffee cup and one plain stainless "
            "steel teaspoon lying flat beside it. She leans forward over the counter, forearms resting on it, "
            "staring down at her teaspoon with quiet, total concentration. Her expression is serious and "
            "understated. Through the window, the tall black lamppost on the left is bowed slightly toward her "
            "while the other lampposts stand straight. " + LOOK
        ),
    },
    "02-diner": {
        "ref": "03-town",
        "prompt": (
            "Create a completely new shot: the interior of the cream diner with the green awning from this street, on the same morning, with the same light, "
            "color and film look. " + DINER + " The camera stands behind the counter at counter height, looking "
            "across it toward the window. Through the window we see the same red and tan brick buildings with "
            "limestone cornices, the same black cast-iron lampposts and bare elm trees. The center stool and the "
            "stool beside it are empty. A white coffee cup and one plain stainless teaspoon rest on the counter "
            "in front of the center stool. Off to one side, an ordinary middle-aged waitress in a pale blue "
            "uniform pours coffee from a glass pot for an older man in a flannel shirt seated at the counter. A stainless coffee urn "
            "and stacked white mugs sit at the edge of frame. " + LOOK
        ),
    },
    "03-town": {
        "prompt": (
            TOWN + " Wide view from the middle of the street looking straight down toward the diner. A man in a "
            "winter coat walks a dog on the sidewalk. One car waits at the intersection. Ordinary, lived-in, "
            "believable. " + LOOK.replace("sunlight, ", "sunlight rakes in from the left of frame, ")
        ),
    },
    "04-bending-town": {
        "ref": "03-town",
        "prompt": (
            "Radically transform this street into an extraordinary, breathtaking event, while keeping the same "
            "red brick buildings, limestone cornices, cream diner with the green awning, winter light and "
            "photographic realism. The whole town has been bent like soft metal toward the diner. The brick "
            "buildings on the left and right no longer stand upright: their facades curve inward in enormous "
            "sweeping arcs, bending over the road until the rooftops from both sides nearly touch high above "
            "the middle of the street, forming a vast vaulted tunnel of brick architecture. Rows of windows and "
            "cornices follow the curve. The asphalt road lifts and curls upward in a long smooth wave toward the "
            "diner, which remains visible at the far end of the tunnel. Every lamppost and bare tree bends in a "
            "deep arc toward the diner, and the traffic light hangs from a curved wire. The brick, glass and "
            "metal keep crisp real texture. The man in the winter coat keeps walking his dog calmly along the "
            "curving sidewalk, and a car drives on as if this were an ordinary morning. " + LOOK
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
    }
    if spec.get("ref"):
        ref = os.path.join(SEE, f"jan9-{spec['ref']}.jpg")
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
