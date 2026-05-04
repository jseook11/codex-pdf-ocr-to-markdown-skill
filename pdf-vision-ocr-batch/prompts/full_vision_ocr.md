# Full Vision OCR Prompt

Use this prompt when the page is scanned, the PDF text layer is empty or poor, or the source is an image file.

OCR all visible text from the rendered page image. Preserve reading order as well as the page layout allows.

Recover structure:

- headings, paragraphs, lists, page numbers, footnotes, and captions
- tables as Markdown tables where possible
- charts, figures, diagrams, screenshots, labels, colors, emphasis, annotations, and relationships
- arrows, connectors, callouts, boxed text, and highlighted regions

Mark unreadable text as `[unclear]`. Do not hallucinate numbers, labels, captions, axis values, legends, footnotes, or small print. If a table or chart is partly readable, include only the readable values and mark unclear cells explicitly.

Return page-level Markdown plus JSON matching the required shape.

Only produce this output after the rendered page image or source image has actually been inspected. Do not OCR from filenames, prompt context, or extracted text placeholders.
