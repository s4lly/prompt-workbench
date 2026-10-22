# Update an existing Anki deck and preserve progress

Apply the Paper formatting to the supplied original `.apkg` export. Deliver an update package for those same notes and cards. Use [prompt-formatting.md](prompt-formatting.md) as the authoritative formatting specification and read it before transforming content.

## Inputs

Use the source export and output directory supplied by the user. Infer the programming language from the cards where clear. Ask only for missing required inputs or ambiguous content that cannot be resolved from the export.

If the original export is missing, ask the user to export the named original deck as **Anki Deck Package (.apkg)** with scheduling information and media included. Deck presets and older-version compatibility can remain unchecked. A plain-text export or a separately created review deck cannot supply the original card identity and progress.

## Work on the exported package

Read [official-anki-workflow.md](official-anki-workflow.md) and use the official library on disposable collections for import, note updates, and export. Follow its version selection, baseline comparison, and import verification requirements.

1. Inventory notes, cards, review entries, decks, note types, templates, and media. Report note and card counts separately. Inspect every used template before wrapping fields.
2. Map each transformation to the original note ID and GUID. If a review copy supplies formatted content, verify a one-to-one match against the original and resolve ambiguity before applying it.
3. Format selected fields using the formatting prompt. Separate prose, code, and compiler output. Keep factual corrections separate unless authorized.
4. Inspect each code screenshot and compare its transcription with the image. Preserve the original image in recovery materials and flag cropped or unreadable text.
5. Update existing notes through the official API, export the intended scope, and verify the final artifact and update-import behavior as required by the library workflow.

## Existing templates and shared note types

Keep the original note-type IDs, names, fields, and templates. Editing a shared Basic or Cloze template could restyle unrelated decks.

For the standard Basic templates `{{Front}}` and `{{FrontSide}}<hr id=answer>{{Back}}`, use `scripts/paper.py`'s `wrap_field()` helper. It embeds the CSS and field wrappers. On the answer side it hides the duplicated question wrapper and the stock separator, leaving the compact answer layout. This is HTML/CSS only.

For standard Cloze, preserve `{{c1::...}}`, `{{c2::...}}`, hints, and their contents exactly. Wrap Text and Extra independently; leave the original cloze template responsible for revealing the answer. Preserve each cloze card's ID and scheduling. Keep cloze markup out of the syntax tokenizer because inserting spans into a deletion marker can break it.

For reverse cards, typed answers, custom scripts, image occlusion, or other templates, inspect both sides and field filters first. The stock wrappers are not a universal adapter. Implement and verify a compatible field-level approach, or explain the concrete incompatibility instead of altering shared templates.

## Validation and completion

Use the preservation comparisons and disposable import tests in [official-anki-workflow.md](official-anki-workflow.md). Require unchanged original identities, scheduling, review history, cloze markers, shared templates, and source hash. Record all metadata and packaging differences separately.

The bundled `scripts/validate_update.py` remains an optional strict check for packages with the original schema and archive layout. It is not a substitute for the official workflow's comparisons, and its assumptions must not force direct database writes.

Additionally compare extracted code text before/after highlighting, inspect every transcription, and inspect representative long and short cards in phone-width previews. Test light and night modes, question and answer sides, and cloze rendering where applicable. Static previews do not prove native gestures or real-device behavior. State clearly which checks were actually run.

Reopen the final package and validate it, not only the intermediate database. Deliver the package, its full path, the validation summary, and any unresolved content issues. Do not claim an import happened unless it was observed.

## Anki interaction and import handoff

Default to preparing a file for manual import. In the originating workflow, macOS accessibility inspection repeatedly crashed Anki's Browse window. Leave Anki disconnected; the package can be processed without launching it. If UI access causes a crash, stop those calls rather than retrying them.

For the field-only update produced by this workflow, instruct the user to import with:

- Update notes: **Always**.
- Update note types: **Never**.
- Import any learning progress: **unchecked**, so the export does not overwrite progress earned since export.
- Import any deck presets: **unchecked**.

Report the expected number of updated notes and **zero new notes/cards**. If the import reports new notes instead, have the user stop before syncing and investigate the identity mismatch. Keep the untouched source export as the recovery artifact. The validator proves package preservation, not a guarantee about unknown import settings or future Anki versions.
