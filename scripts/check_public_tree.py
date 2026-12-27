"""Reject tracked files that match the repository's ignore rules."""

import subprocess
import sys
from pathlib import Path


def main() -> int:
    repository = Path(__file__).resolve().parents[1]
    result = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--ignored", "--exclude-from=.gitignore"],
        cwd=repository,
        capture_output=True,
        check=False,
    )
    if result.returncode:
        print("Unable to check the public Git index.", file=sys.stderr)
        return 1

    count = result.stdout.count(b"\0")
    if count:
        print(f"Public Git index contains {count} ignored path(s). Review locally.", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
