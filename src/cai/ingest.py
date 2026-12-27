"""Offline ingestion of local MP4 and MOV recording timing."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess

from cai.manifest import SCHEMA_VERSION, ManifestError, validate_identifier


class IngestError(ValueError):
    """A recording could not be ingested without losing timing information."""


def ingest_video(
    path: str | Path, *, trial_id: str, camera_id: str
) -> dict:
    """Return a recording manifest for one video stream, leaving the source untouched."""
    try:
        validate_identifier(trial_id, "trial ID")
        validate_identifier(camera_id, "camera ID")
    except ManifestError as exc:
        raise IngestError(str(exc)) from None

    source_path = Path(path)
    if source_path.suffix.lower() not in {".mp4", ".mov"}:
        raise IngestError("The video must be a local MP4 or MOV file.")

    try:
        source_path = source_path.resolve(strict=True)
        initial = source_path.stat()
        if not stat.S_ISREG(initial.st_mode):
            raise IngestError("The video must be a readable regular file.")
        with source_path.open("rb") as source:
            _require_unchanged(initial, os.fstat(source.fileno()))
            sha256 = hashlib.file_digest(source, "sha256").hexdigest()
            _require_unchanged(initial, os.fstat(source.fileno()))
        _require_unchanged(initial, source_path.stat())
        probe = _probe_video(source_path)
        _require_unchanged(initial, source_path.stat())
    except (OSError, RuntimeError):
        raise IngestError("Could not read the local video file.") from None

    video, frames, probe_version = _read_timing(probe)
    return {
        "schema_version": SCHEMA_VERSION,
        "trial_id": trial_id,
        "camera_id": camera_id,
        "source": {"sha256": sha256, "size_bytes": initial.st_size},
        "video": video,
        "provenance": {"probe": "ffprobe", "probe_version": probe_version},
        "frames": frames,
    }


def _require_unchanged(initial: os.stat_result, current: os.stat_result) -> None:
    fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")
    if any(getattr(initial, field) != getattr(current, field) for field in fields):
        raise IngestError("The video changed during ingestion. Use a completed recording.")


def _probe_video(path: Path) -> dict:
    entries = (
        "program_version=version"
        ":stream=index,codec_name,width,height,time_base"
        ":stream_side_data=side_data_type,rotation"
        ":frame=stream_index,pts,width,height"
    )
    # Force the MP4/MOV demuxer and disable external track references. V selects
    # video streams excluding attached pictures and thumbnails.
    command = [
        "ffprobe",
        "-v", "error",
        "-f", "mov",
        "-protocol_whitelist", "file",
        "-enable_drefs", "0",
        "-use_absolute_path", "0",
        "-fflags", "+nofillin",
        "-err_detect", "explode",
        "-select_streams", "V",
        "-show_entries", entries,
        "-of", "json",
        "-i", str(path),
    ]
    try:
        result = subprocess.run(command, stdin=subprocess.DEVNULL, capture_output=True)
    except FileNotFoundError:
        raise IngestError("FFprobe is required. Install FFmpeg and put ffprobe on PATH.") from None
    except OSError:
        raise IngestError("Could not run FFprobe.") from None

    # Decoder errors may appear on stderr even when FFprobe exits successfully.
    # Diagnostics can include private source paths and metadata.
    if result.returncode or result.stderr.strip():
        raise IngestError("FFprobe could not read or decode the MP4/MOV recording.")
    try:
        probe = json.loads(result.stdout)
    except ValueError:
        raise IngestError("FFprobe returned invalid metadata.") from None
    if not isinstance(probe, dict):
        raise IngestError("FFprobe returned invalid metadata.")
    return probe


def _read_timing(probe: dict) -> tuple[dict, list[dict], str]:
    streams = probe.get("streams")
    if not isinstance(streams, list) or len(streams) != 1:
        raise IngestError("The recording must contain exactly one ordinary video stream.")
    stream = streams[0]
    index = stream.get("index")
    width = stream.get("width")
    height = stream.get("height")
    codec = stream.get("codec_name")
    if (
        type(index) is not int or index < 0
        or type(width) is not int or width < 1
        or type(height) is not int or height < 1
        or not isinstance(codec, str) or not codec or codec == "unknown"
    ):
        raise IngestError("FFprobe did not identify the video codec or dimensions.")

    clock = re.fullmatch(r"([1-9][0-9]*)/([1-9][0-9]*)", str(stream.get("time_base")))
    if clock is None:
        raise IngestError("The video stream lacks a valid time base.")
    numerator, denominator = map(int, clock.groups())

    rotations = [
        data.get("rotation")
        for data in stream.get("side_data_list", [])
        if data.get("side_data_type") == "Display Matrix"
    ]
    if len(rotations) > 1 or (rotations and type(rotations[0]) is not int):
        raise IngestError("The video has unsupported display rotation metadata.")
    rotation = rotations[0] if rotations else None

    version = probe.get("program_version", {}).get("version")
    if not isinstance(version, str) or not version:
        raise IngestError("FFprobe did not provide its program version.")

    frames = []
    previous_pts = None
    for frame_index, frame in enumerate(probe.get("frames", [])):
        if frame.get("stream_index") != index:
            raise IngestError("A decoded frame has an unexpected stream index.")
        if (frame.get("width"), frame.get("height")) != (width, height):
            raise IngestError("The decoded frame dimensions change or are unavailable.")
        pts = frame.get("pts")
        if type(pts) is not int:
            raise IngestError(f"Frame {frame_index} is missing an integer presentation timestamp.")
        if previous_pts is not None and pts <= previous_pts:
            raise IngestError(f"Frame {frame_index} has a non-increasing presentation timestamp.")
        frames.append({
            "frame_index": frame_index,
            "pts": pts,
            "pts_ns": pts * numerator * 1_000_000_000 // denominator,
        })
        previous_pts = pts
    if not frames:
        raise IngestError("The video stream contains no decoded frames.")

    video = {
        "stream_index": index,
        "codec": codec,
        "width": width,
        "height": height,
        "time_base": {"numerator": numerator, "denominator": denominator},
        "display_rotation_degrees": rotation,
    }
    return video, frames, version
