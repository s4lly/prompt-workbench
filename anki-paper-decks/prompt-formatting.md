# Paper formatting for Anki programming cards

Apply the established Paper style to the supplied card content. This file is the presentation specification for both new decks and updates. For updates to an existing deck, also follow [prompt-update-existing-deck.md](prompt-update-existing-deck.md); this formatting prompt alone does not preserve card identity or progress.

## Visual specification

Read `templates/paper.css` and reuse it as the source of truth for sizes, spacing, colors, and night mode. The approved design has:

- An off-white background, dark slate text, and a blue topic label.
- Left-aligned text with a system sans-serif font and a centered content column up to 680 CSS pixels wide.
- A semibold question and normal-weight answer prose.
- Code in a pale bordered panel, with a monospace font, rounded corners, and preserved indentation.
- A compact answer with an “Answer” label and blue separator. Basic cards show the answer without repeating the entire question.
- Smaller margins and type sizes below 480 CSS pixels. Text and code remain selectable.

Use the supplied topic, such as JavaScript or TypeScript, as the question label. Production labels omit prototype names such as “A · Paper”.

## Code layout and highlighting

Use semantic `<pre><code>` blocks. Preserve line breaks and indentation with `white-space: pre-wrap`, wrap unusually long tokens with `overflow-wrap: anywhere`, and keep code blocks at the available width. Keep the full code visible in the document flow. Avoid fixed-height inner code scrollers, horizontal scrolling, clipped overflow, and auto-shrinking text to fit a long function.

Long cards may still require vertical scrolling. Formatting cannot disable native Anki swipe actions or guarantee an entire function fits on a phone. For a formatting-only request, keep all content; propose splitting long cards separately.

Use `scripts/paper.py highlight` or its `highlight_code()` function to generate static HTML spans with Pygments. Choose the actual language: TypeScript for types/generics, JavaScript for JavaScript, HTML for markup, and text for compiler messages. Preserve the exact source text through tokenization and HTML escaping. Comments, strings, numbers, keywords, operators, and built-ins receive theme-aware colors.

Highlighting is embedded in the saved HTML/CSS, so it works offline without a runtime JavaScript highlighter, CDN, add-on, or font download. Editing code later requires regenerating the affected highlighting. Keep inline API names in `<code>` without turning entire explanations into code blocks.

## Content transformation

Inspect each field. Pasted code may use `<br>` or nested `<div>` elements instead of `<pre>`. Reconstruct those line breaks before highlighting. Strip pasted colors, background colors, font sizes, and irrelevant editor attributes while preserving links, emphasis, lists, tables, and code characters.

Separate explanatory text accidentally pasted into a code panel. Keep compiler output readable as plain monospace text. Preserve code and meaning; do not silently correct examples during a formatting-only pass. Report any factual or syntax concerns separately.

If the user requests screenshot transcription, view every referenced image. Transcribe code into text, preserve error messages where useful, and remove only the replaced image references from card fields. Call out cropped or reconstructed sections. Keep original images in the update package for recovery. Non-code diagrams remain responsive images.

Preserve cloze markers and hints verbatim. The highlighting helper rejects cloze syntax; handle such fields with the Cloze workflow instead.

## Choose the packaging path

### New deck

Create a dedicated note type for the deck. Use `basic-front.html`, `basic-back.html`, and `paper.css` for Front/Back notes; use the corresponding cloze templates for Text/Extra notes. Replace the `TOPIC` label in templates with the escaped topic name. Allocate fresh stable note GUIDs and model/deck IDs. Existing users' Basic or Cloze types are not a place to install these templates.

Populate the fields with sanitized prose and highlighted HTML. Package any required media. Follow [official-anki-workflow.md](official-anki-workflow.md) and prefer the official Anki library for note creation and package export; create new IDs only for genuinely new cards. The progress validator in this kit applies to updates, not new decks.

### Existing deck

Follow the update prompt. For compatible standard Basic or Cloze templates, `wrap_field()` puts the same CSS and layout in fields while leaving shared templates unchanged. Replacing a shared template or generating new cards is not equivalent to updating existing cards.

## Verification

1. Run the helper tests using the README commands.
2. Confirm that highlighting round-trips to the original code, including `<`, `>`, `&`, quotes, template literals, and newlines.
3. Generate a preview using `scripts/paper.py preview CARDS.json --output preview.html`. Its JSON format is demonstrated in `examples/cards.json`. It provides 320, 375, and 430-pixel cards and a light/night toggle.
4. Inspect question/answer separation, syntax contrast, wrapping, lists, tables, long code, and any transcription. Where browser tools are permitted, check that document scroll width does not exceed client width. Respect tool URL restrictions; if rendering cannot be checked, state that limitation and provide the preview for manual inspection.
5. For updates, run the package validator. For new decks, inspect note/card counts, field mappings, templates, media, and cloze-generated cards in a disposable import when available.

Completion means a saved package and validation evidence, with mobile/device limitations stated accurately. A generated HTML preview is a layout aid; it does not execute Anki's template or cloze engine.
