# Contributing

Contributions are welcome when they keep the skill predictable, honest about vision limits, and easy to install.

## Development Setup

Use Python 3. Optional runtime dependencies are installed by:

```bash
python3 pdf-ocr-to-markdown/scripts/setup_dependencies.py --install
```

## Test Commands

```bash
python3 tests/test_batch_ocr.py -v
python3 tests/test_merge_outputs.py -v
PYTHONPYCACHEPREFIX=/private/tmp/pdf-ocr-to-markdown-pycache python3 -m py_compile \
  pdf-ocr-to-markdown/scripts/batch_ocr.py \
  pdf-ocr-to-markdown/scripts/classify_pages.py \
  pdf-ocr-to-markdown/scripts/cleanup_workdir.py \
  pdf-ocr-to-markdown/scripts/extract_pdf_text.py \
  pdf-ocr-to-markdown/scripts/merge_outputs.py \
  pdf-ocr-to-markdown/scripts/render_pages.py \
  pdf-ocr-to-markdown/scripts/setup_dependencies.py
```

## Skill Rules

- Keep `pdf-ocr-to-markdown/SKILL.md` concise and agent-facing.
- Keep prompt templates under `pdf-ocr-to-markdown/prompts/`; scripts load them at runtime.
- Do not claim visual OCR is complete unless an image-capable pass inspected the rendered page.
- Preserve source PDFs and images.
- Keep generated outputs and `.ocr_work/` artifacts out of git.
- Add focused tests for script behavior changes.

## Pull Requests

Include:

- What changed.
- Why it changed.
- Test commands and results.
- Any migration notes for existing users.

Avoid unrelated refactors in the same pull request.
