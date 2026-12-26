"""Video generation provider abstraction. Phase One uses mocks only."""

from __future__ import annotations

import base64
import mimetypes
import os
from typing import Any, Dict, Optional, Protocol

from .cost import SpendBlocked, authorize_billable_request, preview_billable_request
from .validate import inspect_image


class VideoProvider(Protocol):
    name: str

    def submit(self, request: Dict[str, Any]) -> Dict[str, Any]:
        ...


SHOP_HOSTS = ("shopsacredground.com", "www.shopsacredground.com")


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
    """Scaffold only. Live submission is blocked while authorization is $0."""

    name = "kling_openrouter"
    model = "kwaivgi/kling-v3.0-pro"
    endpoint = "https://openrouter.ai/api/v1/videos"

    def build_payload(self, request: Dict[str, Any]) -> Dict[str, Any]:
        first = request.get("first_frame_path")
        last = request.get("last_frame_path")
        if request.get("first_frame_url"):
            reject_shop_url(str(request["first_frame_url"]))
        frames = []
        if first:
            frames.append({"type": "first_frame", "image_url": local_image_to_data_uri(str(first))})
        if last:
            frames.append({"type": "last_frame", "image_url": local_image_to_data_uri(str(last))})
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
        raise SpendBlocked("unreachable")


def get_provider(name: str) -> VideoProvider:
    if name == "mock":
        return MockVideoProvider()
    if name in ("kling", "kling_openrouter"):
        return KlingOpenRouterProvider()
    raise KeyError(f"unknown_provider:{name}")
