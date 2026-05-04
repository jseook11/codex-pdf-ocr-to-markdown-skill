from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MERGE_OUTPUTS_PATH = ROOT / "pdf-ocr-to-markdown" / "scripts" / "merge_outputs.py"


def load_merge_outputs():
    spec = importlib.util.spec_from_file_location("merge_outputs", MERGE_OUTPUTS_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load merge_outputs.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class SidecarFilenameTests(unittest.TestCase):
    def test_sidecar_filename_uses_underscores_for_non_extension_dots(self) -> None:
        merge_outputs = load_merge_outputs()
        source = Path("/tmp/source.name.v1.pdf")

        self.assertEqual(
            source.with_name("source_name_v1_ocr.md"),
            merge_outputs._sidecar_path(source, ".md", "run_20260504_120000"),
        )
        self.assertEqual(
            source.with_name("source_name_v1_ocr.json"),
            merge_outputs._sidecar_path(source, ".json", "run_20260504_120000"),
        )
        self.assertEqual(
            source.with_name("source_name_v1_ocr_quality.md"),
            merge_outputs._sidecar_path(source, ".quality.md", "run_20260504_120000"),
        )


class BuildPageMarkdownTests(unittest.TestCase):
    def test_content_blocks_render_as_natural_reading_flow(self) -> None:
        merge_outputs = load_merge_outputs()
        page_json = {
            "source_file": "test.pdf",
            "page": 1,
            "route": "full_vision_ocr",
            "text_quality": "bad",
            "visual_density": "high",
            "text_markdown": "본문 전체가 여기에 있으면 안 된다.",
            "content_blocks": [
                {
                    "type": "paragraph",
                    "text": "그림 1  피스톤을 앞뒤로 움직이면 종파가 관 내의 공기를 통해서 전달된다.",
                },
                {
                    "type": "figure",
                    "label": "그림 1",
                    "text": "피스톤, 관, 공기 라벨, 압축 영역과 희박 영역이 보인다.",
                },
                {
                    "type": "paragraph",
                    "text": "공기는 앞으로 밀려 다음 칸의 유체를 압축하고 압축의 펄스는 관을 따라 진행한다.",
                },
            ],
            "visual_annotations": [{"summary": "뒤에 몰리면 안 되는 도식 설명"}],
            "figures": [{"label": "그림 1", "summary": "뒤에 몰리면 안 되는 도식 요약"}],
            "warnings": [],
        }

        markdown = merge_outputs.build_page_markdown(page_json)

        self.assertIn("<!-- page: 0001 -->", markdown)
        self.assertNotIn("<!-- source:", markdown)
        self.assertNotIn("<!-- route:", markdown)
        self.assertNotIn("## Extracted Text", markdown)
        self.assertNotIn("## Visual Annotations", markdown)
        self.assertNotIn("## Figures / Charts / Diagrams", markdown)
        self.assertNotIn("본문 전체가 여기에 있으면 안 된다.", markdown)
        self.assertNotIn("뒤에 몰리면 안 되는 도식 설명", markdown)

        first = markdown.index("그림 1  피스톤")
        figure = markdown.index("[Figure: 그림 1]")
        after = markdown.index("공기는 앞으로")
        self.assertLess(first, figure)
        self.assertLess(figure, after)

    def test_text_markdown_fallback_is_plain_flow_not_diagnostic_sections(self) -> None:
        merge_outputs = load_merge_outputs()
        page_json = {
            "source_file": "text.pdf",
            "page": 2,
            "route": "text_only",
            "text_markdown": "첫 문단\n\n둘째 문단",
            "warnings": [],
        }

        markdown = merge_outputs.build_page_markdown(page_json)

        self.assertIn("첫 문단\n\n둘째 문단", markdown)
        self.assertNotIn("## Extracted Text", markdown)
        self.assertNotIn("## Warnings", markdown)


if __name__ == "__main__":
    unittest.main()
