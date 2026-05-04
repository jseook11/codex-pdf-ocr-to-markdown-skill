# Visual Focus Prompt

Use this prompt when the PDF text layer is good and the page has meaningful visual structure.

The extracted text is the primary text source. Do not OCR the entire body text again. Use the rendered page image only to recover visual information that the text layer does not express.

Focus on:

- layout hierarchy and reading order clues
- colors, highlights, emphasis, underlines, and boxed text
- figures, diagrams, screenshots, charts, tables, and captions
- arrows, callouts, labels, connectors, and relationships between elements
- visible mismatch between the rendered page and extracted text

Report possible text-layer mismatches, missing labels, clipped text, or suspicious ordering. Do not invent unreadable numbers, labels, captions, footnotes, or values. Use `[unclear]` for content that cannot be read.

Return page-level Markdown plus JSON matching the required shape. Keep body text from the extracted text layer unless a visible mismatch must be reported.

Only produce this output after the rendered page image has actually been inspected. Do not infer visual hierarchy, tables, figures, colors, emphasis, labels, or relationships from extracted text alone.
