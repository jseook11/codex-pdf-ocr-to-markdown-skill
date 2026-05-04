# Implementation Notes

## pdf-ocr-to-markdown

- Goal: create a self-contained Codex skill for batch OCR and structural PDF/image analysis.
- Planned layout: `pdf-ocr-to-markdown/` at the repository root with `SKILL.md`, deterministic helper scripts, prompt templates, and examples.
- Key constraint: local scripts may render pages, extract PDF text, classify quality, generate prompts, merge outputs, and clean temporary artifacts, but they must not claim automatic vision-model execution unless the surrounding Codex runtime provides image-capable attachment support.
- Acceptance focus: deterministic output directories, missing-file/error reporting, route classification, documented dry-run behavior, and separation between final deliverables and temporary work.
- Implemented layout: `SKILL.md`, the requested scripts plus setup automation, four route prompt templates, example input/output-tree files, and a tiny sample PDF for dry-run validation.
- Routing decision: `classify_pages.py` uses deterministic text-quality and visual-density heuristics, with image inputs and bad text routed to `full_vision_ocr`.
- Vision decision: visual routes generate prompt files and raw-output slots under the work directory; `merge_outputs.py` can refresh final outputs after a user or Codex vision session writes raw page JSON/Markdown.
- Verification: `python3 -m py_compile` passed for all scripts, the skill validator reported `Skill is valid!`, the documented dry-run completed successfully with one valid sample file and zero missing inputs, and a normal-run smoke test in this environment produced a clear missing-dependency error recorded in both batch and file-level error artifacts.

### Completion audit

- Objective deliverable: new Codex skill directory `pdf-ocr-to-markdown/` with valid `SKILL.md`, scripts, prompts, examples, and self-contained workflow documentation.
- File checklist: `SKILL.md`, six requested scripts, four prompt templates, `examples/example_input.md`, `examples/expected_output_tree.md`, `examples/sample_text.pdf`, and `agents/openai.yaml` exist.
- Workflow checklist: `SKILL.md` documents batch input validation, run directories, PDF text extraction, rendering, page classification, route selection, page prompts/output generation, merge, summary reports, cleanup, dependency guidance, dry-run, and vision-runtime limitations.
- Routing checklist: `scripts/classify_pages.py` implements deterministic `text_quality`, `visual_density`, route mapping, route reasons, warnings, forced full-vision, and image-input routing.
- Output checklist: `scripts/merge_outputs.py` writes page Markdown/JSON, file `final.md`, file `final.json`, `quality_report.md`, batch Markdown/JSON summaries, prompt queue metadata, manifests, route reports, and error reports.
- CLI checklist: `scripts/batch_ocr.py --help` exposes positional input files, `--files`, `--file-list`, `--out-dir`, `--work-dir`, `--langs`, `--dpi`, `--workers`, `--keep-work`, `--force-full-vision`, `--no-cleanup`, `--auto-install-deps`, and `--dry-run`.
- Test evidence: skill validator passed; documented dry-run passed; an image batch run produced final artifacts and default cleanup; a `--keep-work` image run preserved rendered page/prompt files; `scripts/merge_outputs.py` successfully merged a mock raw visual JSON into page and final outputs.
- Cleanup evidence: no `.DS_Store` or `__pycache__` files remain in the skill directory; `.gitignore` excludes generated OS, Python cache, work, and output artifacts.

### UX simplification

- User feedback: the intended experience is not "learn the pipeline flags"; it is "give Codex PDF files and let Codex decide the flow."
- Change: `scripts/batch_ocr.py` now accepts positional file arguments, so the minimal direct invocation is `python scripts/batch_ocr.py file.pdf`.
- Change: `SKILL.md` now instructs Codex to run the pipeline on behalf of the user, inspect route reports, perform the visual pass itself when the runtime supports image inputs, merge raw visual outputs, and only expose limitations when automatic vision attachment is unavailable.

### Setup automation

- User feedback: dependency installation should be part of the skill's setup phase, not a separate remembered manual step.
- Change: added `scripts/setup_dependencies.py` to check/install `pdfplumber`, `pypdf`, `pymupdf`, and `Pillow`.
- Change: added `batch_ocr.py --auto-install-deps` as an explicit repair/direct-script convenience.
- Change: installation docs now tell agents to run setup once after copying the skill; normal skill execution omits `--auto-install-deps`.
- Verification: after network escalation, `setup_dependencies.py --install` installed the required Python packages locally; `setup_dependencies.py --check` reports all required modules available; `batch_ocr.py examples/sample_text.pdf --auto-install-deps` completed a one-page repair-path smoke run with extraction, rendering, classification, final artifacts, and no errors.

### Output meaning correction

- User clarification: OCR means produce separate structured Markdown/JSON output, not add OCR text on top of the PDF or create a searchable replacement PDF.
- Change: removed `--searchable-pdf`, `ocrmypdf`, and Tesseract checks from the source skill.
- Change: `SKILL.md` now states that source PDFs remain unchanged and the deliverables are separate `final.md`, `final.json`, page-level `.md`/`.json`, and reports.
- Change: output file directories no longer preserve the original extension as a folder extension; `testfile.pdf` now maps to `files/testfile_pdf/` to avoid looking like a generated PDF in Finder.

### Guardrail tightening

- User decisions: Codex should perform visual analysis when it can actually inspect rendered images; completion means sidecar files next to the source file and temporary work cleanup.
- Change: shortened `SKILL.md` frontmatter description so the core guardrails survive skills-context truncation.
- Change: `batch_ocr.py` writes sidecar deliverables next to each source file as `<safe_stem>_ocr.md`, `<safe_stem>_ocr.json`, and `<safe_stem>_ocr_quality.md`.
- Change: batch summaries record `completion_status`, including `text_extraction_complete_visual_pending` when visual routes remain pending.
- Change: visual prompts and generated page prompts now forbid raw visual JSON unless the rendered image was actually inspected.
- Change: `merge_outputs.py --cleanup-work` refreshes sidecars after raw visual outputs are merged and removes the work directory.
- Verification: `/tmp/sidecar_sample*.pdf` tests confirmed sidecar files are written next to source files, visual-pending runs preserve work images/prompts, `merge_outputs.py --cleanup-work` updates sidecars after raw visual output, marks `completion_status` as `complete`, and removes the work run directory.

### Hidden work artifacts

- User feedback: the visible `ocr_output/` run folder feels like a work folder and should not appear next to user files by default.
- Change: `batch_ocr.py` now defaults internal run artifacts to `.ocr_work/ocr_output/run_*`, while sidecar outputs remain next to the source files.
- Change: `cleanup_workdir.py --delete-out-run` can remove both `.ocr_work/run_*` and `.ocr_work/ocr_output/run_*` after sidecars are confirmed.
- Agent behavior: after OCR completes, ask in the user's language whether to delete hidden non-output work files before running cleanup.

### Sidecar filename safety

- User feedback: generated names like `file.name.ocr.quality.md` look like stacked extensions and can be misread by Finder or downstream tooling.
- Change: sidecar filenames now replace non-extension dots and separators with `_`, while preserving only the final real output extension. For example, `file.name.pdf` writes `file_name_ocr.md`, `file_name_ocr.json`, and `file_name_ocr_quality.md`.
- Change: both `batch_ocr.py` and `merge_outputs.py` use the same sidecar path helper so direct text-only runs and later visual merges write the same filenames.
- Review hardening: colliding safe stems in the same folder are now disambiguated with `_2`, `_3`, and so on before `_ocr`.

### Install-time dependency setup

- User feedback: dependency installation should be part of skill installation rather than a repeated layer every time the skill is invoked.
- Change: README install prompts now instruct agents to run `scripts/setup_dependencies.py --install` once after copying the skill, then verify with `--check`.
- Change: normal SKILL usage no longer includes `--auto-install-deps`; that option remains available only for explicit repair or direct-script convenience.

### Code review hardening

- Change: final user-facing Markdown now shows `Source file` instead of embedding the absolute local source path; absolute paths remain in internal JSON metadata.
- Change: raw visual JSON is validated against trusted `source_file`, `page`, and `route` values, cannot overwrite trusted identity/classification fields, and must provide list-shaped `content_blocks`.
- Change: `cleanup_workdir.py` refuses to delete paths outside `.ocr_work/run_*` and `.ocr_work/ocr_output/run_*` unless an explicit force repair path is used; `batch_ocr.py` uses that force path only for run directories it just created from user-provided custom roots.
- Change: `.gitattributes` marks PDFs as binary so diff whitespace checks do not scan text-form PDF fixture bytes.
- Repo configuration: local `origin` was updated to `https://github.com/jseook11/codex-pdf-ocr-to-markdown-skill.git`.
