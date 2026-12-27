"""Publish immutable recording manifests as local JSON artifacts."""

import json
import os
import re
from pathlib import Path
from tempfile import NamedTemporaryFile

SCHEMA_VERSION = 1
MANIFEST_SUFFIX = ".cai-recording.json"
_IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}")


class ManifestError(ValueError):
    """A manifest or its destination does not meet the recording contract."""


def validate_identifier(value: str, label: str) -> None:
    """Require an opaque, portable identifier without whitespace or separators."""
    if not isinstance(value, str) or _IDENTIFIER.fullmatch(value) is None:
        raise ManifestError(
            f"{label} must be 1–64 ASCII letters, digits, underscores or hyphens "
            "and start with a letter or digit."
        )


def validate_destination(path: Path) -> None:
    if not path.name.endswith(MANIFEST_SUFFIX):
        raise ManifestError(f"Manifest output must end with {MANIFEST_SUFFIX}.")
    if os.path.lexists(path):
        raise ManifestError("Manifest output already exists. Choose a new path.")


def write_manifest(path: Path, manifest: dict) -> None:
    """Publish a complete manifest, failing if the target already exists."""
    validate_destination(path)
    version = manifest.get("schema_version")
    if type(version) is not int or version != SCHEMA_VERSION:
        raise ManifestError("Unsupported recording manifest schema version.")
    validate_identifier(manifest.get("trial_id"), "Trial ID")
    validate_identifier(manifest.get("camera_id"), "Camera ID")

    temporary_path = None
    try:
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="\n", dir=path.parent,
            prefix=".cai-ingest-", suffix=".tmp", delete=False,
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)
            json.dump(manifest, temporary_file, indent=2, allow_nan=False)
            temporary_file.write("\n")
            temporary_file.flush()
            os.fsync(temporary_file.fileno())
        # Same-directory hard linking publishes atomically and cannot replace a
        # manifest written concurrently or a file behind a destination symlink.
        os.link(temporary_path, path)
    except FileExistsError:
        raise ManifestError("Manifest output already exists. Choose a new path.") from None
    except OSError:
        raise ManifestError(
            "Cannot write manifest. Use an existing writable directory on a "
            "filesystem that supports hard links."
        ) from None
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
