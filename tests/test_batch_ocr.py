from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BATCH_OCR_PATH = ROOT / "pdf-vision-ocr-batch" / "scripts" / "batch_ocr.py"


def load_batch_ocr():
    spec = importlib.util.spec_from_file_location("batch_ocr", BATCH_OCR_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load batch_ocr.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class VisualPassInstructionTests(unittest.TestCase):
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


if __name__ == "__main__":
    unittest.main()
