#!/usr/bin/env python3
"""Cleanup temporary OCR working directories while preserving final outputs."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from typing import Any


def count_files(path: Path) -> int:
    if not path.exists():
        return 0
    if path.is_file():
        return 1
    return sum(1 for child in path.rglob("*") if child.is_file())


def count_final_artifacts(out_run_dir: str | Path) -> int:
    return count_files(Path(out_run_dir))


def cleanup_workdir(
    work_run_dir: str | Path,
    out_run_dir: str | Path | None = None,
    keep_work: bool = False,
) -> dict[str, Any]:
    work = Path(work_run_dir)
    final_count = count_final_artifacts(out_run_dir) if out_run_dir is not None else None

    if keep_work:
        return {
            "kept_work": True,
            "removed_files": 0,
            "removed_dirs": 0,
            "work_dir": str(work),
            "final_artifacts": final_count,
        }

    removed_files = count_files(work)
    removed_dirs = sum(1 for child in work.rglob("*") if child.is_dir()) if work.exists() else 0
    if work.exists():
        shutil.rmtree(work)

    return {
        "kept_work": False,
        "removed_files": removed_files,
        "removed_dirs": removed_dirs + (1 if removed_files or removed_dirs else 0),
        "work_dir": str(work),
        "final_artifacts": final_count,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Remove a run working directory.")
    parser.add_argument("work_run_dir")
    parser.add_argument("--out-run-dir", default=None)
    parser.add_argument("--keep-work", action="store_true")
    args = parser.parse_args()

    result = cleanup_workdir(args.work_run_dir, args.out_run_dir, args.keep_work)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
