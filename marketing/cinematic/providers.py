"""Video generation provider abstraction.

Live submission is allowed only after application-level spend authorization.
Kling is scaffolded but not currently served. TopView stays forbidden here.
"""

from __future__ import annotations

import base64
import json
import mimetypes
import os
import time
import urllib.error
import urllib.request
from typing import Any, Dict, Optional, Protocol

from marketing.paths import ROOT

from .cost import (
    SpendBlocked,
    authorize_billable_request,
    finalize_job,
    preview_billable_request,
    record_spend,
)
from .validate import inspect_image


class VideoProvider(Protocol):
    name: str

    def submit(self, request: Dict[str, Any]) -> Dict[str, Any]:
        ...


SHOP_HOSTS = ("shopsacredground.com", "www.shopsacredground.com")
OPENROUTER_VIDEOS = "https://openrouter.ai/api/v1/videos"
LOCAL_KEY_PATH = os.path.join(ROOT, "ai-knowledge-library/sandbox/.openrouter-local")


def local_image_to_data_uri(path: str) -> str:
    inspected = inspect_image(path)
    if not inspected.get("ok"):
        raise ValueError(f"invalid_source_image:{path}")
    mime = mimetypes.guess_type(path)[0] or "image/jpeg"
    with open(path, "rb") as fh:
        encoded = base64.b64encode(fh.read()).decode("ascii")
    return f"data:{mime};base64,{encoded}"


def reject_shop_url(url: str) -> None:
    low = (url or "").lower()
    if any(host in low for host in SHOP_HOSTS):
        raise ValueError(
            "openrouter_403_shop_url: encode a local authorized file as a data URI instead"
        )


def load_openrouter_key() -> str:
    env = (os.environ.get("OPENROUTER_API_KEY") or "").strip()
    if env:
        return env
    if os.path.isfile(LOCAL_KEY_PATH):
        raw = open(LOCAL_KEY_PATH, encoding="utf-8").read().strip()
        if "=" in raw and not raw.startswith("sk-"):
            raw = raw.split("=", 1)[1].strip().strip('"').strip("'")
        return raw
    raise RuntimeError("openrouter_key_missing")


def _headers(key: str) -> Dict[str, str]:
    return {
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://shopsacredground.com",
        "X-Title": "Sacred Ground Cinematic Morning Engine",
    }


def _request_json(url: str, key: str, payload: Optional[Dict[str, Any]] = None, timeout: int = 60) -> Dict[str, Any]:
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=_headers(key), method="GET" if payload is None else "POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"openrouter_http_{exc.code}:{body[:800]}") from exc


def download_video(url: str, dest: str, key: str) -> str:
    if not url.startswith("https://openrouter.ai/api/v1/videos/"):
        raise ValueError("unexpected_video_url")
    os.makedirs(os.path.dirname(os.path.abspath(dest)), exist_ok=True)
    req = urllib.request.Request(url, headers=_headers(key))
    with urllib.request.urlopen(req, timeout=120) as resp, open(dest, "wb") as fh:
        fh.write(resp.read())
    return dest


class MockVideoProvider:
    name = "mock"

    def submit(self, request: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "ok": True,
            "provider": self.name,
            "mocked": True,
            "job_id": "mock-job-1",
            "status": "completed",
            "request": {k: v for k, v in request.items() if k != "api_key"},
            "output_path": request.get("fixture_output"),
        }


class KlingOpenRouterProvider:
    """Scaffold only. Live Kling is not in the current OpenRouter video catalog."""

    name = "kling_openrouter"
    model = "kwaivgi/kling-v3.0-pro"
    endpoint = OPENROUTER_VIDEOS

    def build_payload(self, request: Dict[str, Any]) -> Dict[str, Any]:
        first = request.get("first_frame_path")
        last = request.get("last_frame_path")
        if request.get("first_frame_url"):
            reject_shop_url(str(request["first_frame_url"]))
        frames = []
        if first:
            frames.append(
                {
                    "type": "image_url",
                    "image_url": {"url": local_image_to_data_uri(str(first))},
                    "frame_type": "first_frame",
                }
            )
        if last:
            frames.append(
                {
                    "type": "image_url",
                    "image_url": {"url": local_image_to_data_uri(str(last))},
                    "frame_type": "last_frame",
                }
            )
        return {
            "model": self.model,
            "duration": int(request.get("duration") or 10),
            "resolution": request.get("resolution") or "720p",
            "aspect_ratio": request.get("aspect_ratio") or "9:16",
            "generate_audio": False,
            "frame_images": frames,
            "prompt": request.get("prompt") or "",
        }

    def submit(self, request: Dict[str, Any]) -> Dict[str, Any]:
        preview = preview_billable_request(
            campaign=str(request.get("campaign") or ""),
            shot=str(request.get("shot") or ""),
            provider=self.name,
            model=self.model,
            duration_s=float(request.get("duration") or 10),
            resolution=str(request.get("resolution") or "720p"),
            estimated_cost_usd=float(request.get("estimated_cost_usd") or 0),
        )
        authorize_billable_request(
            campaign=preview["campaign"],
            shot=preview["shot"],
            provider=preview["provider"],
            model=preview["model"],
            duration_s=preview["duration_s"],
            resolution=preview["resolution"],
            estimated_cost_usd=preview["estimated_cost_usd"],
        )
        raise SpendBlocked("kling_not_in_live_catalog")


class VeoOpenRouterProvider:
    name = "veo_openrouter"
    model = "google/veo-3.1"
    endpoint = OPENROUTER_VIDEOS
    price_per_second_usd = 0.20

    def estimate(self, duration_s: float) -> float:
        return round(float(duration_s) * self.price_per_second_usd, 4)

    def build_payload(self, request: Dict[str, Any]) -> Dict[str, Any]:
        first = request.get("first_frame_path")
        last = request.get("last_frame_path")
        if request.get("first_frame_url"):
            reject_shop_url(str(request["first_frame_url"]))
        if request.get("last_frame_url"):
            reject_shop_url(str(request["last_frame_url"]))
        frames = []
        if first:
            frames.append(
                {
                    "type": "image_url",
                    "image_url": {"url": local_image_to_data_uri(str(first))},
                    "frame_type": "first_frame",
                }
            )
        if last:
            frames.append(
                {
                    "type": "image_url",
                    "image_url": {"url": local_image_to_data_uri(str(last))},
                    "frame_type": "last_frame",
                }
            )
        duration = int(request.get("duration") or 4)
        if duration not in (4, 6, 8):
            raise ValueError("veo_duration_must_be_4_6_or_8")
        return {
            "model": self.model,
            "prompt": request.get("prompt") or "",
            "duration": duration,
            "resolution": request.get("resolution") or "1080p",
            "aspect_ratio": request.get("aspect_ratio") or "9:16",
            "size": request.get("size") or "1080x1920",
            "generate_audio": False,
            "frame_images": frames,
        }

    def submit(self, request: Dict[str, Any]) -> Dict[str, Any]:
        duration = float(request.get("duration") or 4)
        estimated = float(request.get("estimated_cost_usd") or self.estimate(duration))
        preview = authorize_billable_request(
            campaign=str(request.get("campaign") or ""),
            shot=str(request.get("shot") or ""),
            provider=self.name,
            model=self.model,
            duration_s=duration,
            resolution=str(request.get("resolution") or "1080p"),
            estimated_cost_usd=estimated,
        )
        payload = self.build_payload(request)
        key = load_openrouter_key()
        submitted = _request_json(self.endpoint, key, payload, timeout=90)
        job_id = str(submitted.get("id") or "")
        polling_url = str(submitted.get("polling_url") or f"{self.endpoint}/{job_id}")
        if not job_id:
            raise RuntimeError(f"veo_submit_missing_id:{submitted}")
        record_spend(
            campaign=preview["campaign"],
            shot=preview["shot"],
            model=self.model,
            job_id=job_id,
            estimated_cost_usd=estimated,
            status="submitted",
        )
        deadline = time.time() + float(request.get("timeout_s") or 420)
        status = submitted
        while time.time() < deadline:
            time.sleep(float(request.get("poll_s") or 12))
            status = _request_json(polling_url, key, timeout=60)
            state = str(status.get("status") or "")
            if state == "completed":
                urls = status.get("unsigned_urls") or []
                if not urls:
                    raise RuntimeError(f"veo_completed_without_url:{job_id}")
                dest = str(request.get("output_path") or "")
                if not dest:
                    raise ValueError("output_path_required")
                download_video(str(urls[0]), dest, key)
                return {
                    "ok": True,
                    "provider": self.name,
                    "model": self.model,
                    "job_id": job_id,
                    "status": "completed",
                    "preview": preview,
                    "output_path": dest,
                    "estimated_cost_usd": estimated,
                }
            if state in ("failed", "cancelled", "expired"):
                raise RuntimeError(f"veo_{state}:{status.get('error') or job_id}")
        raise TimeoutError(f"veo_timeout:{job_id}")


COMPARISON_MODELS = {
    "x-ai/grok-imagine-video-1.5": {
        "name": "grok_imagine_1_5",
        "aliases": ("grok", "grok_imagine", "grok_imagine_1_5"),
        "durations": tuple(range(1, 16)),
        "last_frame": True,
        "price_per_second_usd": 0.25,
        "image_input_usd": 0.01,
        "size": False,
    },
    "x-ai/grok-imagine-video-1.5-lite": {
        "name": "grok_imagine_1_5_lite",
        "aliases": ("grok_lite", "grok_imagine_lite", "grok_imagine_1_5_lite"),
        "durations": tuple(range(1, 16)),
        "last_frame": False,
        "price_per_second_usd": 0.14,
        "image_input_usd": 0.01,
        "size": False,
    },
    "google/veo-3.1-lite": {
        "name": "veo_3_1_lite",
        "aliases": ("veo_lite", "veo_3_1_lite"),
        "durations": (4, 6, 8),
        "last_frame": True,
        "price_per_second_usd": 0.05,
        "image_input_usd": 0.0,
        "size": True,
    },
}


class OpenRouterVideoProvider:
    endpoint = OPENROUTER_VIDEOS

    def __init__(self, model: str) -> None:
        spec = COMPARISON_MODELS[model]
        self.model = model
        self.name = spec["name"]
        self.spec = spec

    def estimate(self, duration_s: float, with_image: bool = True) -> float:
        video = float(duration_s) * float(self.spec["price_per_second_usd"])
        image = float(self.spec["image_input_usd"]) if with_image else 0.0
        return round(video + image, 4)

    def build_payload(self, request: Dict[str, Any]) -> Dict[str, Any]:
        first = request.get("first_frame_path")
        last = request.get("last_frame_path")
        if request.get("first_frame_url"):
            reject_shop_url(str(request["first_frame_url"]))
        if request.get("last_frame_url"):
            reject_shop_url(str(request["last_frame_url"]))
        if last and not self.spec["last_frame"]:
            raise ValueError("last_frame_not_supported")
        frames = []
        if first:
            frames.append(
                {
                    "type": "image_url",
                    "image_url": {"url": local_image_to_data_uri(str(first))},
                    "frame_type": "first_frame",
                }
            )
        if last:
            frames.append(
                {
                    "type": "image_url",
                    "image_url": {"url": local_image_to_data_uri(str(last))},
                    "frame_type": "last_frame",
                }
            )
        duration = int(request.get("duration") or 6)
        if duration not in self.spec["durations"]:
            raise ValueError("unsupported_duration")
        payload: Dict[str, Any] = {
            "model": self.model,
            "prompt": request.get("prompt") or "",
            "duration": duration,
            "resolution": request.get("resolution") or "1080p",
            "aspect_ratio": request.get("aspect_ratio") or "9:16",
            "generate_audio": False,
        }
        if frames:
            payload["frame_images"] = frames
        if self.spec["size"]:
            payload["size"] = request.get("size") or "1080x1920"
        return payload

    def submit(self, request: Dict[str, Any]) -> Dict[str, Any]:
        duration = float(request.get("duration") or 6)
        estimated = float(
            request.get("estimated_cost_usd")
            or self.estimate(duration, with_image=bool(request.get("first_frame_path")))
        )
        preview = authorize_billable_request(
            campaign=str(request.get("campaign") or ""),
            shot=str(request.get("shot") or ""),
            provider=self.name,
            model=self.model,
            duration_s=duration,
            resolution=str(request.get("resolution") or "1080p"),
            estimated_cost_usd=estimated,
        )
        payload = self.build_payload(request)
        key = load_openrouter_key()
        submitted = _request_json(self.endpoint, key, payload, timeout=90)
        job_id = str(submitted.get("id") or "")
        polling_url = str(submitted.get("polling_url") or f"{self.endpoint}/{job_id}")
        if not job_id:
            raise RuntimeError(f"video_submit_missing_id:{submitted}")
        record_spend(
            campaign=preview["campaign"],
            shot=preview["shot"],
            model=self.model,
            job_id=job_id,
            estimated_cost_usd=estimated,
            status="submitted",
        )
        deadline = time.time() + float(request.get("timeout_s") or 420)
        status = submitted
        while time.time() < deadline:
            time.sleep(float(request.get("poll_s") or 12))
            status = _request_json(polling_url, key, timeout=60)
            state = str(status.get("status") or "")
            if state == "completed":
                urls = status.get("unsigned_urls") or []
                if not urls:
                    raise RuntimeError(f"video_completed_without_url:{job_id}")
                dest = str(request.get("output_path") or "")
                if not dest:
                    raise ValueError("output_path_required")
                download_video(str(urls[0]), dest, key)
                usage = status.get("usage") or {}
                actual = usage.get("cost")
                if actual is None:
                    actual = status.get("cost")
                finalize_job(
                    job_id,
                    status="completed",
                    actual_cost_usd=float(actual) if actual is not None else estimated,
                )
                return {
                    "ok": True,
                    "provider": self.name,
                    "model": self.model,
                    "job_id": job_id,
                    "status": "completed",
                    "preview": preview,
                    "output_path": dest,
                    "estimated_cost_usd": estimated,
                    "actual_cost_usd": float(actual) if actual is not None else estimated,
                    "usage": usage,
                }
            if state in ("failed", "cancelled", "expired"):
                usage = status.get("usage") or {}
                actual = usage.get("cost")
                finalize_job(
                    job_id,
                    status="failed_billed" if actual else "failed",
                    actual_cost_usd=float(actual) if actual is not None else estimated,
                )
                raise RuntimeError(f"video_{state}:{status.get('error') or job_id}")
        finalize_job(job_id, status="failed", actual_cost_usd=estimated)
        raise TimeoutError(f"video_timeout:{job_id}")


def get_provider(name: str) -> VideoProvider:
    if name == "mock":
        return MockVideoProvider()
    if name in ("kling", "kling_openrouter"):
        return KlingOpenRouterProvider()
    if name in ("veo", "veo_openrouter", "google/veo-3.1"):
        return VeoOpenRouterProvider()
    if name in COMPARISON_MODELS:
        return OpenRouterVideoProvider(name)
    for model_id, spec in COMPARISON_MODELS.items():
        if name in spec["aliases"]:
            return OpenRouterVideoProvider(model_id)
    raise KeyError(f"unknown_provider:{name}")
