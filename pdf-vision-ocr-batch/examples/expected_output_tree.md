# Expected Output Tree

```text
ocr_output/
  run_YYYYMMDD_HHMMSS/
    batch_summary.md
    batch_summary.json
    files/
      sample_text_pdf/
        final.md
        final.json
        quality_report.md
        pages/
          page_0001.md
          page_0001.json
        metadata/
          manifest.json
          route_report.json
          errors.json
          prompt_queue.json
          visual_pass_instructions.md
```

Sidecar deliverables are copied next to the source:

```text
examples/
  sample_text.pdf
  sample_text.ocr.md
  sample_text.ocr.json
  sample_text.ocr.quality.md
```

Temporary files are written under `.ocr_work/run_YYYYMMDD_HHMMSS/` and are removed by default after the run. Use `--keep-work` or `--no-cleanup` to preserve rendered pages, generated prompts, raw visual-output slots, and logs.

Minimal invocation:

```bash
python scripts/batch_ocr.py examples/sample_text.pdf --auto-install-deps
```
