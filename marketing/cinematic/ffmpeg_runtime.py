"""Discover and validate FFmpeg without requiring a system-wide install."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
from typing import Any, Dict, List, Optional, Sequence

_DURATION_RE = re.compile(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)")
_VIDEO_RE = re.compile(
    r"Video:\s*([a-zA-Z0-9_]+).*?,\s*(\d+)x(\d+).*?(?:(\d+(?:\.\d+)?)\s*fps)?",
    re.DOTALL,
)
_AUDIO_RE = re.compile(r"Audio:\s*([a-zA-Z0-9_]+)")


class FFmpegError(RuntimeError):
    pass


def discover_ffmpeg() -> Dict[str, Any]:
    """Return the first working FFmpeg executable.

    Order: PATH, then the imageio_ffmpeg bundled binary.
    """
    candidates: List[Dict[str, str]] = []
    path_exe = shutil.which("ffmpeg")
    if path_exe:
        candidates.append({"source": "PATH", "path": path_exe})
    try:
        import imageio_ffmpeg

        bundled = imageio_ffmpeg.get_ffmpeg_exe()
        if bundled:
            candidates.append({"source": "imageio_ffmpeg", "path": bundled})
    except Exception as exc:  # pragma: no cover - import failure is reported
        candidates.append({"source": "imageio_ffmpeg", "path": "", "error": str(exc)})

    for item in candidates:
        exe = item.get("path") or ""
        if not exe or not os.path.isfile(exe):
            continue
        try:
            proc = subprocess.run(
                [exe, "-version"],
                capture_output=True,
                text=True,
                timeout=20,
                check=False,
            )
        except OSError:
            continue
        if proc.returncode == 0 and "ffmpeg version" in (proc.stdout or "").lower():
            first = (proc.stdout or "").splitlines()[0] if proc.stdout else ""
            return {
                "ok": True,
                "source": item["source"],
                "path": exe,
                "version_line": first,
            }
    return {
        "ok": False,
        "source": None,
        "path": None,
        "error": "no_working_ffmpeg",
        "candidates": candidates,
    }


def ffmpeg_exe() -> str:
    found = discover_ffmpeg()
    if not found.get("ok"):
        raise FFmpegError("FFmpeg is not available from PATH or imageio_ffmpeg")
    return str(found["path"])


def run_ffmpeg(args: Sequence[str], *, timeout: int = 120) -> subprocess.CompletedProcess:
    cmd = [ffmpeg_exe(), "-hide_banner", "-y", *list(args)]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, check=False)
    if proc.returncode != 0:
        raise FFmpegError(proc.stderr[-2000:] if proc.stderr else "ffmpeg_failed")
    return proc


def probe(path: str) -> Dict[str, Any]:
    """Inspect actual media. Does not trust requested generation parameters."""
    if not os.path.isfile(path):
        raise FFmpegError(f"missing_media:{path}")
    proc = subprocess.run(
        [ffmpeg_exe(), "-hide_banner", "-i", path],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    text = (proc.stderr or "") + "\n" + (proc.stdout or "")
    info: Dict[str, Any] = {
        "path": path,
        "exists": True,
        "bytes": os.path.getsize(path),
        "raw": text,
    }
    dur = _DURATION_RE.search(text)
    if dur:
        hours, minutes, seconds = dur.groups()
        info["duration_s"] = int(hours) * 3600 + int(minutes) * 60 + float(seconds)
    video = _VIDEO_RE.search(text)
    if video:
        codec, width, height, fps = video.groups()
        info["video_codec"] = codec
        info["width"] = int(width)
        info["height"] = int(height)
        info["aspect_ratio"] = round(int(width) / int(height), 4) if int(height) else None
        if fps:
            info["fps"] = float(fps)
    audio = _AUDIO_RE.search(text)
    if audio:
        info["audio_codec"] = audio.group(1)
        info["has_audio"] = True
    else:
        info["has_audio"] = False
    return info
