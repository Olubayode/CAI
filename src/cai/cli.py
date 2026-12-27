"""Command-line entry point for the local research runner."""

import argparse
import sys
from pathlib import Path

from cai.ingest import IngestError, ingest_video
from cai.manifest import ManifestError, validate_destination, validate_identifier, write_manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="cai")
    commands = parser.add_subparsers(dest="command", required=True)
    ingest = commands.add_parser("ingest", help="index presentation timestamps from a recording")
    ingest.add_argument("--trial", required=True, help="opaque trial identifier")
    ingest.add_argument("--camera", required=True, help="opaque camera identifier")
    ingest.add_argument("--video", required=True, type=Path, help="local MP4 or MOV file")
    ingest.add_argument("--output", required=True, type=Path, help="new .cai-recording.json file")
    args = parser.parse_args(argv)

    try:
        validate_identifier(args.trial, "Trial ID")
        validate_identifier(args.camera, "Camera ID")
        validate_destination(args.output)
        manifest = ingest_video(args.video, trial_id=args.trial, camera_id=args.camera)
        write_manifest(args.output, manifest)
    except (IngestError, ManifestError) as error:
        print(f"cai ingest: {error}", file=sys.stderr)
        return 1
    print(f"Manifest written for {len(manifest['frames'])} frames.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
