# Ordered OCR Markdown Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Produce user-facing OCR Markdown as a natural page reading flow instead of a diagnostic report with separated visual sections.

**Architecture:** Add an ordered `content_blocks` page JSON field. Vision prompts produce blocks in visible reading order, and `merge_outputs.py` renders those blocks directly. Legacy `text_markdown`, `visual_annotations`, `figures`, and related fields remain as fallback metadata.

**Tech Stack:** Python 3 standard library, existing prompt Markdown files, existing Codex skill contract.

---

### Task 1: Renderer Contract

**Files:**
- Create: `tests/test_merge_outputs.py`
- Modify: `pdf-vision-ocr-batch/scripts/merge_outputs.py`

- [x] Add a failing unittest proving `content_blocks` render in order without `## Extracted Text`, `## Visual Annotations`, or `## Figures / Charts / Diagrams`.
- [x] Run `python3 tests/test_merge_outputs.py -v` and confirm the test fails because `content_blocks` are ignored.
- [x] Implement ordered block rendering in `merge_outputs.py`.
- [x] Re-run the unittest and confirm it passes.

### Task 2: Prompt Contract

**Files:**
- Modify: `pdf-vision-ocr-batch/scripts/batch_ocr.py`
- Modify: `pdf-vision-ocr-batch/prompts/full_vision_ocr.md`
- Modify: `pdf-vision-ocr-batch/prompts/verify_text_and_visual.md`
- Modify: `pdf-vision-ocr-batch/prompts/visual_focus.md`
- Modify: `pdf-vision-ocr-batch/prompts/text_only.md`

- [x] Update generated prompt JSON shape to require `content_blocks`.
- [x] Update route prompts to forbid analysis-section output and require visible reading-order blocks.
- [x] Keep interpretation guardrails strict: preserve visible order, mark uncertainty, do not smooth meaning.

### Task 3: Skill Contract

**Files:**
- Modify: `pdf-vision-ocr-batch/SKILL.md`

- [x] Replace the old Page Markdown Contract with natural-flow Markdown.
- [x] Replace the Page JSON example with `content_blocks`.
- [x] Document that diagnostic visual fields are fallback metadata, not the primary final Markdown structure.

### Task 4: Verification

**Files:**
- Test command only.

- [x] Run `python3 tests/test_merge_outputs.py -v`.
- [x] Run `PYTHONPYCACHEPREFIX=/private/tmp/ocr-skill-pycache python3 -m py_compile pdf-vision-ocr-batch/scripts/batch_ocr.py pdf-vision-ocr-batch/scripts/classify_pages.py pdf-vision-ocr-batch/scripts/cleanup_workdir.py pdf-vision-ocr-batch/scripts/extract_pdf_text.py pdf-vision-ocr-batch/scripts/merge_outputs.py pdf-vision-ocr-batch/scripts/render_pages.py pdf-vision-ocr-batch/scripts/setup_dependencies.py`.
- [x] Inspect generated Markdown shape from the renderer test for natural flow.
