# SPDX-License-Identifier: GPL-3.0-or-later
"""Read a published archive in place or use an explicitly supplied run directory."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import zipfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PROFILE = json.loads(
    (ROOT / "config" / "reproduction.json").read_text(encoding="utf-8")
)
if PROFILE["version"] != 1:
    raise ValueError("Unsupported reproduction profile")

RunPath = Path | zipfile.Path


@contextmanager
def open_run(key: str) -> Iterator[RunPath]:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dir", nargs="?", type=Path, help="Extracted run export")
    args = parser.parse_args()
    if args.run_dir is not None:
        if not args.run_dir.is_dir():
            parser.error(f"Missing export directory {args.run_dir}")
        yield args.run_dir
        return

    run = PROFILE["runs"][key]
    root = ROOT / "experiment-artifacts"
    archive = root / f"{run}-raw-run-data.zip"
    checksum = root / f"{run}-SHA256SUMS.txt"
    expected = checksum.read_text(encoding="utf-8-sig").split()[0]
    with archive.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected.lower():
            raise ValueError(f"Checksum mismatch for {archive.name}")
    with zipfile.ZipFile(archive) as source:
        yield zipfile.Path(source)


def read_rows(run: RunPath, filename: str) -> list[dict[str, str]]:
    with (run / filename).open("r", encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))
