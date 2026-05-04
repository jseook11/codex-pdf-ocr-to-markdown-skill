from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CHECK_VISUAL_OUTPUTS_PATH = (
    ROOT / "pdf-ocr-to-markdown" / "scripts" / "check_visual_outputs.py"
)


def load_check_visual_outputs():
    spec = importlib.util.spec_from_file_location(
        "check_visual_outputs", CHECK_VISUAL_OUTPUTS_PATH
    )
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load check_visual_outputs.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class CheckVisualOutputsTests(unittest.TestCase):
    def test_reports_valid_missing_and_invalid_raw_outputs(self) -> None:
        check_visual_outputs = load_check_visual_outputs()

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run_out = root / ".ocr_work" / "ocr_output" / "run_20260504_120000"
            metadata = run_out / "files" / "benchmark_pdf" / "metadata"
            metadata.mkdir(parents=True)
            raw_root = root / ".ocr_work" / "run_20260504_120000" / "raw_agent_outputs"
            raw_dir = raw_root / "benchmark_pdf"
            raw_dir.mkdir(parents=True)

            prompt_queue = [
                {
                    "file_slug": "benchmark_pdf",
                    "source_file": "benchmark.pdf",
                    "page": 1,
                    "route": "visual_focus",
                    "expected_raw_json": str(
                        Path(".ocr_work")
                        / "run_20260504_120000"
                        / "raw_agent_outputs"
                        / "benchmark_pdf"
                        / "page_0001.json"
                    ),
                    "expected_raw_md": str(
                        Path(".ocr_work")
                        / "run_20260504_120000"
                        / "raw_agent_outputs"
                        / "benchmark_pdf"
                        / "page_0001.md"
                    ),
                },
                {
                    "file_slug": "benchmark_pdf",
                    "source_file": "benchmark.pdf",
                    "page": 2,
                    "route": "full_vision_ocr",
                    "expected_raw_json": str(
                        Path(".ocr_work")
                        / "run_20260504_120000"
                        / "raw_agent_outputs"
                        / "benchmark_pdf"
                        / "page_0002.json"
                    ),
                    "expected_raw_md": str(
                        Path(".ocr_work")
                        / "run_20260504_120000"
                        / "raw_agent_outputs"
                        / "benchmark_pdf"
                        / "page_0002.md"
                    ),
                },
                {
                    "file_slug": "benchmark_pdf",
                    "source_file": "benchmark.pdf",
                    "page": 3,
                    "route": "verify_text_and_visual",
                    "expected_raw_json": str(
                        Path(".ocr_work")
                        / "run_20260504_120000"
                        / "raw_agent_outputs"
                        / "benchmark_pdf"
                        / "page_0003.json"
                    ),
                    "expected_raw_md": str(
                        Path(".ocr_work")
                        / "run_20260504_120000"
                        / "raw_agent_outputs"
                        / "benchmark_pdf"
                        / "page_0003.md"
                    ),
                },
                {
                    "file_slug": "benchmark_pdf",
                    "source_file": "benchmark.pdf",
                    "page": 4,
                    "route": "text_only",
                    "expected_raw_json": str(
                        Path(".ocr_work")
                        / "run_20260504_120000"
                        / "raw_agent_outputs"
                        / "benchmark_pdf"
                        / "page_0004.json"
                    ),
                    "expected_raw_md": str(
                        Path(".ocr_work")
                        / "run_20260504_120000"
                        / "raw_agent_outputs"
                        / "benchmark_pdf"
                        / "page_0004.md"
                    ),
                },
            ]
            (metadata / "prompt_queue.json").write_text(
                json.dumps(prompt_queue),
                encoding="utf-8",
            )
            (raw_dir / "page_0001.json").write_text(
                json.dumps(
                    {
                        "source_file": "benchmark.pdf",
                        "page": 1,
                        "route": "visual_focus",
                        "content_blocks": [{"type": "paragraph", "text": "ok"}],
                    }
                ),
                encoding="utf-8",
            )
            (raw_dir / "page_0003.json").write_text(
                json.dumps(
                    {
                        "source_file": "wrong.pdf",
                        "page": 3,
                        "route": "verify_text_and_visual",
                        "content_blocks": [{"type": "paragraph", "text": "bad"}],
                    }
                ),
                encoding="utf-8",
            )

            report = check_visual_outputs.check_run_outputs(run_out, root)

        self.assertEqual(3, report["visual_entries"])
        self.assertEqual(1, report["valid"])
        self.assertFalse(report["ready_to_merge"])
        self.assertEqual([1], report["files"][0]["valid_pages"])
        self.assertEqual([2], report["files"][0]["missing_pages"])
        self.assertEqual([3], report["files"][0]["invalid_pages"])

    def test_reports_ready_to_merge_when_all_visual_outputs_are_valid(self) -> None:
        check_visual_outputs = load_check_visual_outputs()

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run_out = root / ".ocr_work" / "ocr_output" / "run_20260504_120000"
            metadata = run_out / "files" / "benchmark_pdf" / "metadata"
            metadata.mkdir(parents=True)
            raw_dir = (
                root
                / ".ocr_work"
                / "run_20260504_120000"
                / "raw_agent_outputs"
                / "benchmark_pdf"
            )
            raw_dir.mkdir(parents=True)
            prompt_queue = [
                {
                    "file_slug": "benchmark_pdf",
                    "source_file": "benchmark.pdf",
                    "page": 1,
                    "route": "full_vision_ocr",
                    "expected_raw_json": str(
                        Path(".ocr_work")
                        / "run_20260504_120000"
                        / "raw_agent_outputs"
                        / "benchmark_pdf"
                        / "page_0001.json"
                    ),
                    "expected_raw_md": str(
                        Path(".ocr_work")
                        / "run_20260504_120000"
                        / "raw_agent_outputs"
                        / "benchmark_pdf"
                        / "page_0001.md"
                    ),
                }
            ]
            (metadata / "prompt_queue.json").write_text(
                json.dumps(prompt_queue),
                encoding="utf-8",
            )
            (raw_dir / "page_0001.json").write_text(
                json.dumps(
                    {
                        "source_file": "benchmark.pdf",
                        "page": 1,
                        "route": "full_vision_ocr",
                        "content_blocks": [{"type": "paragraph", "text": "ok"}],
                    }
                ),
                encoding="utf-8",
            )

            report = check_visual_outputs.check_run_outputs(run_out, root)

        self.assertTrue(report["ready_to_merge"])
        self.assertEqual(1, report["valid"])
        self.assertEqual([], report["missing"])
        self.assertEqual([], report["invalid"])


if __name__ == "__main__":
    unittest.main()
