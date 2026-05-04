#!/usr/bin/env python3
"""Check raw visual pass outputs against prompt_queue.json files."""

from __future__ import annotations

import argparse
import json
import shlex
from pathlib import Path
from typing import Any


def read_json(path: str | Path) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def resolve_output_path(value: str | None, base_dir: Path) -> Path | None:
    if not value:
        return None
    path = Path(value)
    if path.is_absolute():
        return path
    return base_dir / path


def is_visual_entry(entry: dict[str, Any]) -> bool:
    return entry.get("route") != "text_only"


def validate_raw_json(raw_path: Path, entry: dict[str, Any]) -> str | None:
    try:
        raw = read_json(raw_path)
    except Exception as exc:
        return f"invalid JSON: {exc}"

    if raw.get("source_file") != entry.get("source_file"):
        return (
            "source_file mismatch: "
            f"expected {entry.get('source_file')!r}, got {raw.get('source_file')!r}"
        )
    if int(raw.get("page") or 0) != int(entry.get("page") or 0):
        return f"page mismatch: expected {entry.get('page')!r}, got {raw.get('page')!r}"
    if raw.get("route") != entry.get("route"):
        return f"route mismatch: expected {entry.get('route')!r}, got {raw.get('route')!r}"

    content_blocks = raw.get("content_blocks")
    if not isinstance(content_blocks, list) or not content_blocks:
        return "content_blocks is missing or empty"

    return None


def validate_entry(entry: dict[str, Any], base_dir: Path) -> dict[str, Any]:
    page = int(entry.get("page") or 0)
    json_path = resolve_output_path(entry.get("expected_raw_json"), base_dir)
    md_path = resolve_output_path(entry.get("expected_raw_md"), base_dir)

    if json_path is not None and json_path.exists():
        error = validate_raw_json(json_path, entry)
        return {
            "page": page,
            "status": "invalid" if error else "valid",
            "path": str(json_path),
            "error": error,
        }

    if md_path is not None and md_path.exists():
        text = md_path.read_text(encoding="utf-8").strip()
        return {
            "page": page,
            "status": "valid" if text else "invalid",
            "path": str(md_path),
            "error": None if text else "raw Markdown output is empty",
        }

    expected = [str(path) for path in (json_path, md_path) if path is not None]
    return {
        "page": page,
        "status": "missing",
        "path": None,
        "expected": expected,
        "error": "raw output file is missing",
    }


def page_ranges(pages: list[int]) -> str:
    if not pages:
        return "-"
    pages = sorted(set(pages))
    ranges: list[str] = []
    start = previous = pages[0]
    for page in pages[1:]:
        if page == previous + 1:
            previous = page
            continue
        ranges.append(str(start) if start == previous else f"{start}-{previous}")
        start = previous = page
    ranges.append(str(start) if start == previous else f"{start}-{previous}")
    return ", ".join(ranges)


def infer_work_run_dir(run_out_dir: Path) -> Path | None:
    if run_out_dir.parent.name != "ocr_output":
        return None
    return run_out_dir.parent.parent / run_out_dir.name


def check_run_outputs(run_out_dir: str | Path, base_dir: str | Path = ".") -> dict[str, Any]:
    run_out = Path(run_out_dir)
    base = Path(base_dir)
    files_root = run_out / "files"
    file_reports: list[dict[str, Any]] = []
    all_missing: list[dict[str, Any]] = []
    all_invalid: list[dict[str, Any]] = []
    visual_entries = 0
    queue_entries = 0
    valid = 0

    for metadata_path in sorted(files_root.glob("*/metadata/prompt_queue.json")):
        file_dir = metadata_path.parents[1]
        file_slug = file_dir.name
        queue = read_json(metadata_path)
        queue_entries += len(queue)
        visual_items = [entry for entry in queue if is_visual_entry(entry)]
        visual_entries += len(visual_items)

        valid_pages: list[int] = []
        missing_pages: list[int] = []
        invalid_pages: list[int] = []
        file_missing: list[dict[str, Any]] = []
        file_invalid: list[dict[str, Any]] = []

        for entry in visual_items:
            result = validate_entry(entry, base)
            page = int(result["page"])
            if result["status"] == "valid":
                valid += 1
                valid_pages.append(page)
            elif result["status"] == "missing":
                missing_pages.append(page)
                record = {
                    "file_slug": file_slug,
                    "source_file": entry.get("source_file"),
                    "page": page,
                    "route": entry.get("route"),
                    "expected": result.get("expected", []),
                }
                file_missing.append(record)
                all_missing.append(record)
            else:
                invalid_pages.append(page)
                record = {
                    "file_slug": file_slug,
                    "source_file": entry.get("source_file"),
                    "page": page,
                    "route": entry.get("route"),
                    "path": result.get("path"),
                    "error": result.get("error"),
                }
                file_invalid.append(record)
                all_invalid.append(record)

        file_reports.append(
            {
                "file_slug": file_slug,
                "prompt_queue": str(metadata_path),
                "queue_entries": len(queue),
                "visual_entries": len(visual_items),
                "valid": len(valid_pages),
                "missing": len(missing_pages),
                "invalid": len(invalid_pages),
                "valid_pages": sorted(valid_pages),
                "missing_pages": sorted(missing_pages),
                "invalid_pages": sorted(invalid_pages),
                "missing_outputs": file_missing,
                "invalid_outputs": file_invalid,
            }
        )

    work_run = infer_work_run_dir(run_out)
    report = {
        "run_out_dir": str(run_out),
        "base_dir": str(base),
        "work_run_dir": str(work_run) if work_run is not None else None,
        "queue_entries": queue_entries,
        "visual_entries": visual_entries,
        "valid": valid,
        "missing_count": len(all_missing),
        "invalid_count": len(all_invalid),
        "ready_to_merge": visual_entries == valid and not all_missing and not all_invalid,
        "missing": all_missing,
        "invalid": all_invalid,
        "files": file_reports,
    }
    if report["ready_to_merge"] and work_run is not None:
        merge_script = Path(__file__).resolve().parent / "merge_outputs.py"
        report["merge_command"] = (
            f"python3 {shlex.quote(str(merge_script))} "
            f"--run-out-dir {shlex.quote(str(run_out))} "
            f"--work-run-dir {shlex.quote(str(work_run))}"
        )
    return report


def format_report(report: dict[str, Any]) -> str:
    lines = [
        "Visual raw output status",
        f"Run out: {report['run_out_dir']}",
        f"Visual pages: {report['visual_entries']}",
        f"Valid: {report['valid']}",
        f"Missing: {report['missing_count']}",
        f"Invalid: {report['invalid_count']}",
        f"Ready to merge: {'yes' if report['ready_to_merge'] else 'no'}",
        "",
        "By file:",
    ]

    if not report["files"]:
        lines.append("- No prompt_queue.json files found.")

    for file_report in report["files"]:
        lines.append(
            "- {file_slug}: valid {valid}/{visual_entries}, missing {missing}, invalid {invalid}".format(
                **file_report
            )
        )
        if file_report["missing_pages"]:
            lines.append(f"  missing pages: {page_ranges(file_report['missing_pages'])}")
        if file_report["invalid_pages"]:
            lines.append(f"  invalid pages: {page_ranges(file_report['invalid_pages'])}")

    if report.get("invalid"):
        lines.extend(["", "Invalid outputs:"])
        for item in report["invalid"][:20]:
            lines.append(
                "- {file_slug} page {page}: {error}".format(
                    file_slug=item["file_slug"],
                    page=item["page"],
                    error=item["error"],
                )
            )
        if len(report["invalid"]) > 20:
            lines.append(f"- ... {len(report['invalid']) - 20} more")

    if report.get("missing"):
        lines.extend(["", "Next missing outputs:"])
        for item in report["missing"][:30]:
            lines.append(
                "- {file_slug} page {page} ({route})".format(
                    file_slug=item["file_slug"],
                    page=item["page"],
                    route=item["route"],
                )
            )
        if len(report["missing"]) > 30:
            lines.append(f"- ... {len(report['missing']) - 30} more")

    if report.get("merge_command"):
        lines.extend(["", "Merge command:", report["merge_command"]])

    return "\n".join(lines).rstrip() + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Check visual raw outputs against prompt_queue.json files."
    )
    parser.add_argument("run_out_dir", nargs="?", help="OCR output run directory")
    parser.add_argument("--run-out-dir", dest="run_out_dir_option", help="OCR output run directory")
    parser.add_argument(
        "--base-dir",
        default=".",
        help="Base directory for relative expected_raw_json/md paths",
    )
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit 1 when visual outputs are missing or invalid",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    run_out_dir = args.run_out_dir_option or args.run_out_dir
    if not run_out_dir:
        raise SystemExit("error: provide run_out_dir or --run-out-dir")

    report = check_run_outputs(run_out_dir, args.base_dir)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(format_report(report), end="")
    if args.strict and not report["ready_to_merge"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
