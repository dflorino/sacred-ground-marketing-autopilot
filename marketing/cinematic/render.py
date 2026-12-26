"""Reusable FFmpeg rendering helpers for cinematic mornings."""

from __future__ import annotations

import os
from typing import Iterable, List, Optional, Sequence

from .ffmpeg_runtime import FFmpegError, probe, run_ffmpeg
from .profiles import profile


def ensure_parent(path: str) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)


def encode_frames_to_mp4(
    frame_pattern: str,
    dest: str,
    *,
    fps: int = 30,
    width: Optional[int] = None,
    height: Optional[int] = None,
) -> str:
    ensure_parent(dest)
    vf: List[str] = []
    if width and height:
        vf.append(f"scale={width}:{height}:flags=lanczos")
    vf.append("format=yuv420p")
    args = [
        "-framerate",
        str(fps),
        "-i",
        frame_pattern,
        "-r",
        str(fps),
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
    ]
    if vf:
        args.extend(["-vf", ",".join(vf)])
    args.append(dest)
    run_ffmpeg(args, timeout=180)
    return dest


def encode_image_hold(src: str, dest: str, *, seconds: float, fps: int = 30) -> str:
    ensure_parent(dest)
    run_ffmpeg(
        [
            "-loop",
            "1",
            "-i",
            src,
            "-t",
            f"{seconds:.3f}",
            "-r",
            str(fps),
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            dest,
        ],
        timeout=120,
    )
    return dest


def scale_video(src: str, dest: str, width: int, height: int) -> str:
    ensure_parent(dest)
    run_ffmpeg(
        [
            "-i",
            src,
            "-vf",
            f"scale={width}:{height}:flags=lanczos,format=yuv420p",
            "-c:v",
            "libx264",
            "-an",
            dest,
        ]
    )
    return dest


def crop_video(src: str, dest: str, width: int, height: int, x: int, y: int) -> str:
    ensure_parent(dest)
    run_ffmpeg(
        [
            "-i",
            src,
            "-vf",
            f"crop={width}:{height}:{x}:{y},format=yuv420p",
            "-c:v",
            "libx264",
            "-an",
            dest,
        ]
    )
    return dest


def extract_frame(src: str, dest: str, *, at_s: float = 0.0) -> str:
    ensure_parent(dest)
    run_ffmpeg(["-ss", f"{at_s:.3f}", "-i", src, "-frames:v", "1", dest])
    return dest


def concat_videos(sources: Sequence[str], dest: str) -> str:
    if not sources:
        raise FFmpegError("concat_requires_sources")
    ensure_parent(dest)
    list_path = dest + ".concat.txt"
    with open(list_path, "w", encoding="utf-8") as fh:
        for src in sources:
            fh.write(f"file '{os.path.abspath(src)}'\n")
    try:
        run_ffmpeg(
            [
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                list_path,
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-an",
                dest,
            ],
            timeout=180,
        )
    finally:
        if os.path.exists(list_path):
            os.remove(list_path)
    return dest


def overlay_rgba_video(base: str, overlay_pattern: str, dest: str, *, fps: int = 30) -> str:
    ensure_parent(dest)
    run_ffmpeg(
        [
            "-i",
            base,
            "-framerate",
            str(fps),
            "-i",
            overlay_pattern,
            "-filter_complex",
            "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p",
            "-c:v",
            "libx264",
            "-an",
            dest,
        ],
        timeout=180,
    )
    return dest


def crossfade(src_a: str, src_b: str, dest: str, *, duration: float = 0.4, offset: float = 2.0) -> str:
    ensure_parent(dest)
    run_ffmpeg(
        [
            "-i",
            src_a,
            "-i",
            src_b,
            "-filter_complex",
            f"[0:v][1:v]xfade=transition=fade:duration={duration}:offset={offset},format=yuv420p",
            "-c:v",
            "libx264",
            "-an",
            dest,
        ]
    )
    return dest


def mix_audio(video: str, audio: str, dest: str) -> str:
    ensure_parent(dest)
    run_ffmpeg(
        [
            "-i",
            video,
            "-i",
            audio,
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-shortest",
            dest,
        ]
    )
    return dest


def normalize_fps(src: str, dest: str, fps: int = 30) -> str:
    ensure_parent(dest)
    run_ffmpeg(["-i", src, "-r", str(fps), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-an", dest])
    return dest


def thumbnail(src: str, dest: str, *, at_s: float = 0.0) -> str:
    return extract_frame(src, dest, at_s=at_s)


def render_profile_mp4(frame_pattern: str, dest: str, profile_id: str) -> str:
    spec = profile(profile_id)
    return encode_frames_to_mp4(
        frame_pattern,
        dest,
        fps=int(spec["fps"]),
        width=int(spec["width"]),
        height=int(spec["height"]),
    )


def verify_output(path: str, profile_id: str) -> dict:
    spec = profile(profile_id)
    info = probe(path)
    ok = (
        info.get("width") == int(spec["width"])
        and info.get("height") == int(spec["height"])
        and str(info.get("video_codec") or "").startswith("h264")
    )
    info["profile"] = profile_id
    info["matches_profile"] = ok
    return info
