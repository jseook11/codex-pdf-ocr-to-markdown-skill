# Changelog

All notable changes to this project will be documented in this file.

This project follows a simple date-based changelog until versioned releases are introduced.

## 2026-05-04

- Added the `pdf-ocr-to-markdown` Codex skill.
- Added PDF/image validation, text extraction, rendering, page classification, visual-route prompts, merge outputs, cleanup, and dependency setup scripts.
- Added user-facing Markdown sidecar outputs next to source files, with JSON and quality reports kept under `.ocr_work/`.
- Moved internal run artifacts under `.ocr_work/ocr_output`.
- Added cleanup support for removing hidden non-output work artifacts after user confirmation.
- Renamed the skill from `pdf-vision-ocr-batch` to `pdf-ocr-to-markdown`.
- Added public repository docs and a copy/paste Codex installation prompt.
- Changed generated Markdown sidecar names from stacked-dot forms to underscore-separated forms, such as `sample_ocr.md`.
- Moved dependency setup guidance into installation so normal skill use does not run dependency installation on every OCR request.
- Hardened sidecar collision handling, raw visual JSON validation, Markdown path privacy, cleanup path guards, and PDF diff handling.
