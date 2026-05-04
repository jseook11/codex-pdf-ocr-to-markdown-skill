from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
BATCH_OCR_PATH = ROOT / "pdf-ocr-to-markdown" / "scripts" / "batch_ocr.py"


def load_batch_ocr():
    spec = importlib.util.spec_from_file_location("batch_ocr", BATCH_OCR_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load batch_ocr.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class VisualPassInstructionTests(unittest.TestCase):
    def test_default_internal_output_root_is_hidden_under_work_root(self) -> None:
        batch_ocr = load_batch_ocr()

        with patch.object(sys, "argv", ["batch_ocr.py", "example.pdf"]):
            args = batch_ocr.parse_args()

        self.assertEqual(".ocr_work/ocr_output", args.out_dir)
        self.assertEqual(".ocr_work", args.work_dir)

    def test_visual_instructions_require_codex_image_inspection_not_tesseract(self) -> None:
        batch_ocr = load_batch_ocr()

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            metadata_dir = root / "metadata"
            metadata_dir.mkdir()
            work_run = root / "work" / "run_20260504_120000"
            prompt_queue = [
                {
                    "page": 1,
                    "route": "full_vision_ocr",
                    "prompt_file": "prompts/test_pdf/page_0001_prompt.md",
                    "image_file": "rendered_pages/test_pdf/page_0001.png",
                    "expected_raw_json": "raw_agent_outputs/test_pdf/page_0001.json",
                    "expected_raw_md": "raw_agent_outputs/test_pdf/page_0001.md",
                }
            ]

            batch_ocr.write_visual_instructions(metadata_dir, prompt_queue, work_run)

            instructions = (metadata_dir / "visual_pass_instructions.md").read_text(
                encoding="utf-8"
            )

        self.assertIn("local-image inspection capability", instructions)
        self.assertIn("Do not check for or require tesseract", instructions)
        self.assertIn("local OCR engines are not this visual pass", instructions)


class RawVisualOutputTests(unittest.TestCase):
    def test_raw_visual_json_rejects_identity_mismatch(self) -> None:
        batch_ocr = load_batch_ocr()

        with tempfile.TemporaryDirectory() as tmp:
            raw_dir = Path(tmp)
            (raw_dir / "page_0001.json").write_text(
                json.dumps(
                    {
                        "source_file": "other.pdf",
                        "page": 1,
                        "route": "full_vision_ocr",
                        "content_blocks": [{"type": "paragraph", "text": "text"}],
                    }
                ),
                encoding="utf-8",
            )
            existing = {
                "source_file": "source.pdf",
                "page": 1,
                "route": "full_vision_ocr",
                "content_blocks": [],
            }

            with self.assertRaises(ValueError):
                batch_ocr.load_raw_visual_output(raw_dir, existing)


class SidecarFilenameTests(unittest.TestCase):
    def test_sidecar_filename_uses_underscores_for_non_extension_dots(self) -> None:
        batch_ocr = load_batch_ocr()
        source = Path("/tmp/source.name.v1.pdf")

        self.assertEqual(
            source.with_name("source_name_v1_ocr.md"),
            batch_ocr._sidecar_path(source, ".md", "run_20260504_120000"),
        )

    def test_sidecar_paths_only_include_user_visible_markdown(self) -> None:
        batch_ocr = load_batch_ocr()
        source = Path("/tmp/source.name.v1.pdf")

        sidecars = batch_ocr.sidecar_paths(source, "run_20260504_120000", set())

        self.assertEqual({"markdown"}, set(sidecars))
        self.assertEqual(source.with_name("source_name_v1_ocr.md"), sidecars["markdown"])

    def test_write_sidecar_outputs_copies_only_markdown_next_to_source(self) -> None:
        batch_ocr = load_batch_ocr()

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            internal = root / ".ocr_work" / "ocr_output" / "run" / "files" / "source_pdf"
            internal.mkdir(parents=True)
            final_md = internal / "final.md"
            final_json = internal / "final.json"
            quality_report = internal / "quality_report.md"
            final_md.write_text("markdown", encoding="utf-8")
            final_json.write_text("{}", encoding="utf-8")
            quality_report.write_text("# Quality\n", encoding="utf-8")
            visible_md = root / "source_ocr.md"

            sidecars = batch_ocr.write_sidecar_outputs(
                root / "source.pdf",
                {
                    "final_md": str(final_md),
                    "final_json": str(final_json),
                    "quality_report": str(quality_report),
                },
                "run_20260504_120000",
                {"markdown": str(visible_md)},
            )

            self.assertEqual({"markdown": str(visible_md)}, sidecars)
            self.assertTrue(visible_md.exists())
            self.assertFalse((root / "source_ocr.json").exists())
            self.assertFalse((root / "source_ocr_quality.md").exists())


class CleanupTests(unittest.TestCase):
    def test_cleanup_rejects_paths_outside_ocr_work_run_dirs(self) -> None:
        batch_ocr = load_batch_ocr()

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            unrelated = root / "important" / "run_20260504_120000"
            unrelated.mkdir(parents=True)
            (unrelated / "keep.txt").write_text("do not delete", encoding="utf-8")

            with self.assertRaises(ValueError):
                batch_ocr.cleanup_workdir(unrelated, keep_work=False)

            self.assertTrue(unrelated.exists())
            self.assertTrue((unrelated / "keep.txt").exists())

    def test_cleanup_force_allows_internally_verified_custom_run_dir(self) -> None:
        batch_ocr = load_batch_ocr()

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            custom_run = root / "custom_work" / "run_20260504_120000"
            custom_run.mkdir(parents=True)
            (custom_run / "temporary.txt").write_text("delete me", encoding="utf-8")

            cleanup = batch_ocr.cleanup_workdir(custom_run, keep_work=False, force=True)

            self.assertFalse(custom_run.exists())
            self.assertEqual(str(custom_run), cleanup["work_dir"])

    def test_cleanup_can_remove_internal_run_artifacts_while_preserving_sidecars(self) -> None:
        batch_ocr = load_batch_ocr()

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source_pdf = root / "source.pdf"
            source_pdf.write_text("pdf placeholder", encoding="utf-8")
            sidecar_md = root / "source_ocr.md"
            sidecar_md.write_text("final output", encoding="utf-8")

            work_run = root / ".ocr_work" / "run_20260504_120000"
            out_run = root / ".ocr_work" / "ocr_output" / "run_20260504_120000"
            (work_run / "rendered_pages").mkdir(parents=True)
            (work_run / "rendered_pages" / "page_0001.png").write_text(
                "temporary image",
                encoding="utf-8",
            )
            (out_run / "files" / "source_pdf").mkdir(parents=True)
            (out_run / "files" / "source_pdf" / "final.md").write_text(
                "internal final copy",
                encoding="utf-8",
            )

            cleanup = batch_ocr.cleanup_workdir(
                work_run,
                out_run,
                keep_work=False,
                delete_out_run=True,
            )

            self.assertFalse(work_run.exists())
            self.assertFalse(out_run.exists())
            self.assertTrue(sidecar_md.exists())
            self.assertEqual(str(out_run), cleanup["out_run_dir"])
            self.assertGreaterEqual(cleanup["removed_files"], 2)


if __name__ == "__main__":
    unittest.main()
