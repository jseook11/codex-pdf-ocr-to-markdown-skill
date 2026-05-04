from __future__ import annotations

import importlib.util
import json
import tempfile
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

    def test_sidecar_paths_only_include_user_visible_markdown(self) -> None:
        merge_outputs = load_merge_outputs()
        source = Path("/tmp/source.name.v1.pdf")

        sidecars = merge_outputs.sidecar_paths(source, "run_20260504_120000", set())

        self.assertEqual({"markdown"}, set(sidecars))
        self.assertEqual(source.with_name("source_name_v1_ocr.md"), sidecars["markdown"])

    def test_write_sidecar_outputs_keeps_json_and_quality_internal_only(self) -> None:
        merge_outputs = load_merge_outputs()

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

            sidecars = merge_outputs.write_sidecar_outputs(
                {
                    "source_path": str(root / "source.pdf"),
                    "run_id": "run_20260504_120000",
                    "planned_sidecars": {"markdown": str(visible_md)},
                },
                {
                    "final_md": str(final_md),
                    "final_json": str(final_json),
                    "quality_report": str(quality_report),
                },
            )

            self.assertEqual({"markdown": str(visible_md)}, sidecars)
            self.assertTrue(visible_md.exists())
            self.assertFalse((root / "source_ocr.json").exists())
            self.assertFalse((root / "source_ocr_quality.md").exists())

    def test_sidecar_paths_disambiguate_colliding_safe_stems(self) -> None:
        merge_outputs = load_merge_outputs()
        used: set[Path] = set()

        first = merge_outputs.sidecar_paths(Path("/tmp/a.b.png"), "run", used)
        second = merge_outputs.sidecar_paths(Path("/tmp/a_b.png"), "run", used)

        self.assertEqual(Path("/tmp/a_b_ocr.md"), first["markdown"])
        self.assertEqual(Path("/tmp/a_b_2_ocr.md"), second["markdown"])
        self.assertEqual({"markdown"}, set(first))
        self.assertEqual({"markdown"}, set(second))


class BuildPageMarkdownTests(unittest.TestCase):
    def test_final_markdown_uses_source_filename_not_absolute_path(self) -> None:
        merge_outputs = load_merge_outputs()

        with tempfile.TemporaryDirectory() as tmp:
            file_dir = Path(tmp)
            pages_dir = file_dir / "pages"
            pages_dir.mkdir()
            (pages_dir / "page_0001.json").write_text(
                json.dumps({"source_file": "client.pdf", "page": 1, "route": "text_only"}),
                encoding="utf-8",
            )
            (pages_dir / "page_0001.md").write_text("visible text\n", encoding="utf-8")
            manifest = {
                "source_file": "client.pdf",
                "source_path": "/Users/person/client/client.pdf",
                "status": "processed",
            }

            output = merge_outputs.merge_file_outputs(file_dir, manifest, [], [])
            markdown = Path(output["final_md"]).read_text(encoding="utf-8")

        self.assertIn("- Source file: `client.pdf`", markdown)
        self.assertNotIn("/Users/person/client/client.pdf", markdown)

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


class RawVisualOutputTests(unittest.TestCase):
    def test_raw_visual_json_rejects_identity_mismatch(self) -> None:
        merge_outputs = load_merge_outputs()

        with tempfile.TemporaryDirectory() as tmp:
            raw_path = Path(tmp) / "page_0001.json"
            raw_path.write_text(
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
                merge_outputs._raw_to_page_json(raw_path, existing)

    def test_raw_visual_json_rejects_invalid_content_blocks_shape(self) -> None:
        merge_outputs = load_merge_outputs()

        with tempfile.TemporaryDirectory() as tmp:
            raw_path = Path(tmp) / "page_0001.json"
            raw_path.write_text(
                json.dumps(
                    {
                        "source_file": "source.pdf",
                        "page": 1,
                        "route": "full_vision_ocr",
                        "content_blocks": {"type": "paragraph", "text": "text"},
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
                merge_outputs._raw_to_page_json(raw_path, existing)


if __name__ == "__main__":
    unittest.main()
