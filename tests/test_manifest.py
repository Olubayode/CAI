import json
import os

import pytest

from cai import cli
from cai.manifest import ManifestError, write_manifest


def test_manifest_is_valid_json_and_is_not_overwritten(tmp_path):
    destination = tmp_path / "synthetic.cai-recording.json"
    manifest = {"schema_version": 1, "trial_id": "T01", "camera_id": "A"}

    write_manifest(destination, manifest)

    assert json.loads(destination.read_text(encoding="utf-8")) == manifest
    with pytest.raises(ManifestError, match="already exists"):
        write_manifest(destination, {**manifest, "camera_id": "B"})
    assert json.loads(destination.read_text(encoding="utf-8")) == manifest
    assert list(tmp_path.iterdir()) == [destination]


def test_manifest_writer_refuses_a_concurrent_destination(tmp_path, monkeypatch):
    destination = tmp_path / "synthetic.cai-recording.json"
    manifest = {"schema_version": 1, "trial_id": "T01", "camera_id": "A"}
    link = os.link

    def publish_after_competitor(source, target):
        destination.write_text("other writer", encoding="utf-8")
        link(source, target)

    monkeypatch.setattr("cai.manifest.os.link", publish_after_competitor)
    with pytest.raises(ManifestError, match="already exists"):
        write_manifest(destination, manifest)
    assert destination.read_text(encoding="utf-8") == "other writer"
    assert list(tmp_path.iterdir()) == [destination]


def test_cli_rejects_invalid_id_before_reading_input(tmp_path, monkeypatch, capsys):
    def unexpected_ingest(*args, **kwargs):
        pytest.fail("Input was read before validating identifiers.")

    monkeypatch.setattr(cli, "ingest_video", unexpected_ingest)
    destination = tmp_path / "synthetic.cai-recording.json"
    code = cli.main([
        "ingest", "--trial", "bad id", "--camera", "A",
        "--video", "synthetic.mp4", "--output", str(destination),
    ])

    assert code == 1
    assert "Trial ID" in capsys.readouterr().err
    assert not destination.exists()


def test_manifest_rejects_unknown_schema_version(tmp_path):
    destination = tmp_path / "synthetic.cai-recording.json"
    with pytest.raises(ManifestError, match="Unsupported"):
        write_manifest(destination, {"schema_version": 2, "trial_id": "T01", "camera_id": "A"})
    assert not destination.exists()
