# Full Vision OCR Prompt

Use this prompt when the page is scanned, the PDF text layer is empty or poor, or the source is an image file.

OCR all visible text from the rendered page image. Preserve reading order as well as the page layout allows.

Return the page as ordered `content_blocks`, not as a diagnostic report. The final Markdown should read like the original page flow:

- text block
- figure/table/equation block in the position where it appears
- next text block
- footnote/footer block where appropriate

For multi-column pages, keep coherent reading regions together. Do not alternate left-column and right-column lines just because OCR sees them near the same vertical position.

Use this block shape:

```json
{
  "type": "heading | paragraph | list | caption | figure | table | equation | footnote | page_number | unclear_block",
  "text": "visible text or neutral visual transcription",
  "markdown": "optional Markdown when text alone is not enough",
  "label": "optional visible label such as 그림 1",
  "level": 2
}
```

Recover visible structure:

- headings, paragraphs, lists, page numbers, footnotes, and captions
- tables as Markdown tables where possible
- charts, figures, diagrams, screenshots, labels, colors, emphasis, annotations, and relationships
- arrows, connectors, callouts, boxed text, and highlighted regions

For figures and diagrams, transcribe visible labels, captions, and components neutrally. Do not explain the underlying concept beyond what is visible. Place the figure block where it appears in the page reading flow.

Preserve visible page numbers, running headers, and running footers at the page edge where they appear. Do not delete or hide them by heuristic; if you are unsure whether something is page furniture or body content, keep it visible.

Mark unreadable text as `[unclear]`. Do not hallucinate numbers, labels, captions, axis values, legends, footnotes, or small print. If a table or chart is partly readable, include only the readable values and mark unclear cells explicitly.

Return JSON matching the required shape. `content_blocks` is required and is the primary final-Markdown source. Keep legacy fields such as `visual_annotations`, `tables`, and `figures` only as optional metadata.

Do not output final Markdown with sections named `Extracted Text`, `Visual Annotations`, `Tables`, `Figures / Charts / Diagrams`, or `Emphasis / Styling`.

Only produce this output after the rendered page image or source image has actually been inspected. Do not OCR from filenames, prompt context, or extracted text placeholders.
