"""December 2026 three-model cinematic comparison. No automatic retries."""

from __future__ import annotations

import base64
import json
import os
import urllib.error
import urllib.request
from typing import Any, Dict, List

from PIL import Image

from marketing.paths import ROOT

from .campaign_files import load_campaign
from .cost import (
    SpendBlocked,
    authorize_billable_request,
    campaign_spent_from_ledger,
    record_spend,
)
from .library import load_library, save_library
from .providers import _headers, get_provider, load_openrouter_key
from .validate import inspect_image, inspect_video

CAMPAIGN = "cinematic-model-comparison-2026-12"
OUT = os.path.join(ROOT, "assets/_look/december-2026/model-comparison")
STILLS = os.path.join(OUT, "stills")
VIDEOS = os.path.join(OUT, "videos")
IMAGE_MODEL = "x-ai/grok-imagine-image-2.0"
STILL_ESTIMATE = 0.09
MODELS = (
    "x-ai/grok-imagine-video-1.5",
    "x-ai/grok-imagine-video-1.5-lite",
    "google/veo-3.1-lite",
)


def _campaign() -> Dict[str, Any]:
    return load_campaign(CAMPAIGN)


def generate_still(brief_id: str) -> Dict[str, Any]:
    camp = _campaign()
    brief = (camp.get("briefs") or {}).get(brief_id) or {}
    prompt = brief.get("still_prompt")
    if not prompt:
        raise ValueError(f"missing_still_prompt:{brief_id}")
    os.makedirs(STILLS, exist_ok=True)
    authorize_billable_request(
        campaign=CAMPAIGN,
        shot=f"{brief_id}-still",
        provider="openrouter",
        model=IMAGE_MODEL,
        duration_s=0,
        resolution="2K",
        estimated_cost_usd=STILL_ESTIMATE,
    )
    payload = {
        "model": IMAGE_MODEL,
        "prompt": prompt,
        "aspect_ratio": "9:16",
        "resolution": "2K",
        "quality": "medium",
        "n": 1,
        "response_format": "b64_json",
    }
    key = load_openrouter_key()
    req = urllib.request.Request(
        "https://openrouter.ai/api/v1/images",
        data=json.dumps(payload).encode("utf-8"),
        headers=_headers(key),
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            result = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"still_http_{exc.code}:{body[:800]}") from exc
    images = result.get("data") or []
    if not images:
        raise RuntimeError(f"still_missing_image:{brief_id}")
    raw = images[0].get("b64_json")
    url = images[0].get("url")
    if raw:
        blob = base64.b64decode(raw)
    elif url:
        with urllib.request.urlopen(url, timeout=60) as resp:
            blob = resp.read()
    else:
        raise RuntimeError(f"still_missing_bytes:{brief_id}")
    ext = ".png" if blob[:8] == b"\x89PNG\r\n\x1a\n" else ".jpg"
    native = os.path.join(STILLS, f"{brief_id.lower()}-still{ext}")
    with open(native, "wb") as fh:
        fh.write(blob)
    frame = os.path.join(STILLS, f"{brief_id.lower()}-first-1080.jpg")
    with Image.open(native) as im:
        im.convert("RGB").resize((1080, 1920), Image.Resampling.LANCZOS).save(
            frame, "JPEG", quality=92
        )
    usage = result.get("usage") or {}
    cost = usage.get("cost")
    actual = float(cost) if cost is not None else STILL_ESTIMATE
    job_id = str(result.get("id") or result.get("created") or f"{brief_id}-still")
    record_spend(
        campaign=CAMPAIGN,
        shot=f"{brief_id}-still",
        model=IMAGE_MODEL,
        job_id=job_id,
        estimated_cost_usd=STILL_ESTIMATE,
        actual_cost_usd=actual,
        status="completed",
    )
    inspected = inspect_image(native)
    return {
        "brief": brief_id,
        "native_path": native,
        "first_frame_path": frame,
        "job_id": job_id,
        "actual_cost_usd": actual,
        "inspect": inspected,
        "campaign_spent_usd": campaign_spent_from_ledger(CAMPAIGN),
    }


def generate_video(brief_id: str, model: str) -> Dict[str, Any]:
    camp = _campaign()
    brief = (camp.get("briefs") or {}).get(brief_id) or {}
    prompt = brief.get("motion_prompt")
    frame = os.path.join(STILLS, f"{brief_id.lower()}-first-1080.jpg")
    if not prompt:
        raise ValueError(f"missing_motion_prompt:{brief_id}")
    if not os.path.isfile(frame):
        raise FileNotFoundError(frame)
    os.makedirs(VIDEOS, exist_ok=True)
    slug = model.replace("/", "-")
    dest = os.path.join(VIDEOS, f"{brief_id.lower()}-{slug}.mp4")
    provider = get_provider(model)
    estimated = provider.estimate(6, with_image=True)
    result = provider.submit(
        {
            "campaign": CAMPAIGN,
            "shot": f"{brief_id}-{slug}",
            "prompt": prompt,
            "duration": 6,
            "resolution": "1080p",
            "aspect_ratio": "9:16",
            "size": "1080x1920",
            "first_frame_path": frame,
            "output_path": dest,
            "estimated_cost_usd": estimated,
            "timeout_s": 480,
            "poll_s": 10,
        }
    )
    inspected = inspect_video(dest)
    result["inspect"] = inspected
    result["brief"] = brief_id
    result["campaign_spent_usd"] = campaign_spent_from_ledger(CAMPAIGN)
    return result


def add_library_asset(asset: Dict[str, Any]) -> None:
    data = load_library()
    assets: List[Dict[str, Any]] = list(data.get("assets") or [])
    asset_id = asset.get("asset_id")
    assets = [item for item in assets if item.get("asset_id") != asset_id]
    assets.append(asset)
    data["assets"] = assets
    data["updated"] = "2026-12-26"
    save_library(data)
