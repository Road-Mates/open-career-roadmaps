"""Shared helper: the repository's tracked text files (what would be published)."""

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEXT_SUFFIXES = {".md", ".html", ".json", ".css", ".js", ".py", ".sh", ".yml", ".yaml", ".txt", ".svg", ".toml", ""}


def tracked_files():
    """Tracked plus untracked-but-not-ignored files, so a check sees a file before it is committed."""
    out = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=ROOT, check=True, capture_output=True,
    ).stdout.decode()
    for rel in sorted(set(p for p in out.split("\0") if p)):
        path = ROOT / rel
        if path.is_file():
            yield rel, path


def read_text(path):
    try:
        return path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return None
