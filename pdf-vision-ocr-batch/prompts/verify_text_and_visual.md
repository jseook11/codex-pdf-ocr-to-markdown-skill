# Verify Text And Visual Prompt

Use this prompt when extracted PDF text exists but appears unreliable.

Compare the extracted text with the rendered page image. Correct obvious extraction errors, broken characters, missing spaces, ordering issues, and table/list structure when the visible page makes the correction clear.

Preserve uncertainty:

- write `[unclear]` for unreadable text
- do not fabricate values, labels, captions, or footnotes
- record uncertainty and confidence notes in warnings or uncertainties

Also analyze visual elements: layout, colors, emphasis, highlights, figures, diagrams, charts, tables, arrows, callouts, captions, and relationships between text and visuals.

Return page-level Markdown plus JSON matching the required shape. Include confidence and warnings for corrections that are plausible but not certain.

Only produce visual corrections or visual-structure claims after the rendered page image has actually been inspected. Do not fill visual fields from extracted text alone.
