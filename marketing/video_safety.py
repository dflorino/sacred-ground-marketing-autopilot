"""Run the morning safety detector on video frames.

A video is checked frame by frame with the same detector used for stills.
When this machine cannot decode video, only bytes that were already checked
frame by frame, matched by SHA-256, are accepted. Anything else fails closed.
"""
from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
import tempfile
from typing import Any, Callable, Dict, Optional

from .paths import CONFIG_DIR, read_json, write_json

VERIFIED_PATH = os.path.join(CONFIG_DIR, "verified_morning_videos.json")
CHECK_VERSION = 1
SAMPLE_FRAMES = 8
VIDEO_SUFFIXES = (".mp4", ".mov", ".m4v", ".webm")

_RESULTS: Dict[str, bool] = {}


class VideoCheckFailed(RuntimeError):
    """The video could not be inspected, so it must not publish."""


def url_is_video(url: str) -> bool:
    return str(url or "").split("?", 1)[0].lower().endswith(VIDEO_SUFFIXES)


def bytes_are_video(head: bytes) -> bool:
    return head[4:8] in (b"ftyp", b"moov", b"mdat", b"wide", b"free") or head[:4] == b"\x1aE\xdf\xa3"


def file_is_video(path: str) -> bool:
    with open(path, "rb") as fh:
        return bytes_are_video(fh.read(16))


def file_sha256(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _decoder() -> Optional[str]:
    try:
        import PIL  # noqa: F401
    except ImportError:
        return None
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


def _verified() -> Dict[str, Any]:
    data = read_json(VERIFIED_PATH, {})
    videos = data.get("videos") if isinstance(data, dict) else None
    return videos if isinstance(videos, dict) else {}


def inspect_frames(path: str, detector: Callable[[str], bool], exe: str) -> bool:
    """True when any sampled frame trips the detector."""
    try:
        probe = subprocess.run(
            [exe, "-hide_banner", "-i", path], capture_output=True, text=True, timeout=60
        )
        found = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", probe.stderr or "")
        if not found:
            raise VideoCheckFailed("video_duration_unknown")
        hours, minutes, seconds = found.groups()
        duration = int(hours) * 3600 + int(minutes) * 60 + float(seconds)
        if duration <= 0:
            raise VideoCheckFailed("video_duration_unknown")
        with tempfile.TemporaryDirectory(prefix="sg-video-gate-") as tmp:
            for i in range(SAMPLE_FRAMES):
                at = duration * i / SAMPLE_FRAMES
                frame = os.path.join(tmp, f"{i}.png")
                proc = subprocess.run(
                    [exe, "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{at:.3f}",
                     "-i", path, "-frames:v", "1", frame],
                    capture_output=True, text=True, timeout=60,
                )
                if proc.returncode != 0 or not os.path.isfile(frame):
                    raise VideoCheckFailed("video_frame_unreadable")
                if detector(frame):
                    return True
    except VideoCheckFailed:
        raise
    except Exception as exc:
        raise VideoCheckFailed(f"video_unreadable:{type(exc).__name__}") from exc
    return False


def video_is_banned(path: str, detector: Callable[[str], bool]) -> bool:
    digest = file_sha256(path)
    if digest in _RESULTS:
        return _RESULTS[digest]
    exe = _decoder()
    if exe:
        banned = inspect_frames(path, detector, exe)
    else:
        record = _verified().get(digest) or {}
        if record.get("check_version") != CHECK_VERSION or record.get("banned") is not False:
            raise VideoCheckFailed("video_decoder_unavailable")
        banned = False
    _RESULTS[digest] = banned
    return banned


def record_verified(path: str, detector: Callable[[str], bool], *, label: str) -> str:
    """Inspect a video here and remember the result for machines without a decoder."""
    exe = _decoder()
    if not exe:
        raise VideoCheckFailed("video_decoder_unavailable")
    if inspect_frames(path, detector, exe):
        raise VideoCheckFailed("video_banned")
    digest = file_sha256(path)
    data = read_json(VERIFIED_PATH, {}) or {}
    data.setdefault(
        "notes",
        "Videos whose sampled frames passed the morning safety detector. Keyed by SHA-256 of the exact file.",
    )
    data.setdefault("videos", {})[digest] = {
        "label": label,
        "check_version": CHECK_VERSION,
        "frames_checked": SAMPLE_FRAMES,
        "banned": False,
    }
    write_json(VERIFIED_PATH, data)
    return digest
