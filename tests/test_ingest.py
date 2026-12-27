"""Synthetic tests for capture timing and local source handling."""

import hashlib
import json
import subprocess

import pytest

from cai import ingest
from cai.ingest import IngestError, ingest_video


@pytest.fixture
def probe_result():
    return {
        "program_version": {"version": "7.1.5"},
        "streams": [{
            "index": 2,
            "codec_name": "mpeg4",
            "width": 64,
            "height": 48,
            "time_base": "1/3",
            "side_data_list": [{"side_data_type": "Display Matrix", "rotation": 90}],
        }],
        "frames": [
            {"stream_index": 2, "width": 64, "height": 48, "pts": pts}
            for pts in (-1, 0, 3)
        ],
    }


def test_signed_pts_and_rotation(probe_result):
    video, frames, version = ingest._read_timing(probe_result)

    assert video == {
        "stream_index": 2,
        "codec": "mpeg4",
        "width": 64,
        "height": 48,
        "time_base": {"numerator": 1, "denominator": 3},
        "display_rotation_degrees": 90,
    }
    assert [frame["pts"] for frame in frames] == [-1, 0, 3]
    assert [frame["pts_ns"] for frame in frames] == [-333_333_334, 0, 1_000_000_000]
    assert version == "7.1.5"


@pytest.mark.parametrize("pts", [None, "0", 1.0, True])
def test_no_synthesized_pts(probe_result, pts):
    frame = probe_result["frames"][1]
    frame["pts"] = pts
    frame["best_effort_timestamp"] = 0
    frame["pkt_dts"] = 0
    with pytest.raises(IngestError, match="missing an integer presentation timestamp"):
        ingest._read_timing(probe_result)


@pytest.mark.parametrize("pts", [0, -1])
def test_non_increasing_pts_rejected(probe_result, pts):
    probe_result["frames"][2]["pts"] = pts
    with pytest.raises(IngestError, match="non-increasing presentation timestamp"):
        ingest._read_timing(probe_result)


def test_resolution_change_rejected(probe_result):
    probe_result["frames"][2]["width"] = 128
    with pytest.raises(IngestError, match="frame dimensions"):
        ingest._read_timing(probe_result)


@pytest.mark.parametrize("streams", [0, 2])
def test_exactly_one_video_stream_required(probe_result, streams):
    probe_result["streams"] *= streams
    with pytest.raises(IngestError, match="exactly one ordinary video stream"):
        ingest._read_timing(probe_result)


def test_probe_error_redacts_diagnostics(tmp_path, monkeypatch):
    source = tmp_path / "private-video-path.mp4"
    source.write_bytes(b"synthetic invalid video")

    def fake_run(command, **kwargs):
        return subprocess.CompletedProcess(command, 0, b"{}", str(source).encode())

    monkeypatch.setattr(ingest.subprocess, "run", fake_run)
    with pytest.raises(IngestError, match="could not read or decode") as error:
        ingest_video(source, trial_id="T01", camera_id="A")
    assert str(source) not in str(error.value)


def test_source_rewrite_rejected(tmp_path, monkeypatch, probe_result):
    source = tmp_path / "source.mov"
    source.write_bytes(b"before")

    def rewrite(path):
        path.write_bytes(b"after probe started")
        return probe_result

    monkeypatch.setattr(ingest, "_probe_video", rewrite)
    with pytest.raises(IngestError, match="changed during ingestion"):
        ingest_video(source, trial_id="T01", camera_id="A")


@pytest.mark.parametrize("source", ["https://example.invalid/video.mp4", "other.mkv"])
def test_nonlocal_or_unsupported_input_rejected(source):
    with pytest.raises(IngestError, match="local"):
        ingest_video(source, trial_id="T01", camera_id="A")


def test_ingest_preserves_vfr_pts_through_b_frame_reordering(tmp_path):
    source = tmp_path / "local_source_name.mp4"
    subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin",
            "-f", "lavfi", "-i", "testsrc2=size=64x48:rate=10:duration=0.5",
            "-vf", "setpts=N*N+2", "-fps_mode", "passthrough",
            "-c:v", "mpeg4", "-bf", "2", "-video_track_timescale", "1000",
            "-use_editlist", "0", "-metadata", "title=local_metadata_title",
            str(source),
        ],
        check=True,
        capture_output=True,
    )
    original_bytes = source.read_bytes()

    manifest = ingest_video(source, trial_id="T01", camera_id="A")

    assert manifest["schema_version"] == 1
    assert manifest["trial_id"] == "T01"
    assert manifest["camera_id"] == "A"
    assert manifest["video"]["time_base"] == {"numerator": 1, "denominator": 1000}
    assert manifest["video"]["display_rotation_degrees"] is None
    assert manifest["source"] == {
        "sha256": hashlib.sha256(original_bytes).hexdigest(),
        "size_bytes": len(original_bytes),
    }
    assert source.read_bytes() == original_bytes
    assert manifest["frames"] == [
        {"frame_index": idx, "pts": pts, "pts_ns": pts * 1_000_000}
        for idx, pts in enumerate([100, 200, 500, 1_000, 1_700])
    ]
    assert manifest["provenance"]["probe"] == "ffprobe"
    serialized = json.dumps(manifest)
    assert source.name not in serialized
    assert "local_metadata_title" not in serialized
