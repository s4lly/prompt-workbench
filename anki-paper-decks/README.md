# Anki Paper deck prompt kit

Three prompts share one formatting specification:

- [Update an existing deck](prompt-update-existing-deck.md): prepare a formatting update while preserving original cards and study progress.
- [Apply Paper formatting](prompt-formatting.md): style new decks or supplied card content. Used by both workflow prompts.
- [Create cards from supplied content](prompt-create-cards-from-content.md): turn pasted questions, answers, notes, code, or screenshots into a new card batch using the formatting prompt. For an existing destination, look up decks and suggest matches for approximate names.

## Use the kit

Give an agent access to this directory and one of these requests. Replace the example paths and topic.

### Update an existing deck

```text
Read ~/public-prompts/anki-paper-decks/prompt-update-existing-deck.md and follow it.
Original export: /absolute/path/TypeScript.apkg
Output directory: /absolute/path/deliverables
Use the Paper style. Preserve my existing cards and study progress.
Transcribe code screenshots into highlighted text where readable.
Prepare the import file; leave Anki disconnected.
```

### Create a new deck

```text
Read ~/public-prompts/anki-paper-decks/prompt-create-cards-from-content.md and follow it.
Create a new Anki deck named [name] from [attached material or source path].
Language: [JavaScript, TypeScript, or another language].
Output directory: /absolute/path/deliverables
Use Paper formatting, wrapped code, and offline syntax highlighting.
```

### Add cards to an existing deck

```text
Read ~/public-prompts/anki-paper-decks/prompt-create-cards-from-content.md and follow it.
Add these cards to my typescript deck. Look up my decks and suggest matches
if the name is not exact. Use Paper formatting and prepare a manual import package.
Content: [paste questions, answers, and code]
```

Deck discovery uses a read-only API or the official library on a consistent local snapshot when available, with an export or supplied deck list as fallback. Approximate matches are presented for selection before package routing is finalized.

The formatting prompt specifies presentation. Supply the topic, source material, and desired scope when creating new questions.

## Collection access

All workflows prefer the official `anki` Python library on disposable collections. Read [official-anki-workflow.md](official-anki-workflow.md) for version selection, deck lookup, package creation, and progress checks. Existing helper requirements cover formatting and strict archive validation. Install a compatible pinned `anki` version separately as described in that workflow.

The strict validator below remains useful for the earlier field-only package format. Official exports also require the documented preservation comparisons and disposable import tests; the kit does not yet bundle a semantic comparator for them.

## Files

- `templates/paper.css`: the approved layout and syntax colors, including night mode.
- `templates/basic-front.html`, `basic-back.html`: templates for a new, dedicated Basic note type.
- `templates/cloze-front.html`, `cloze-back.html`: templates for a new, dedicated Cloze note type.
- `scripts/paper.py`: highlight code, wrap fields for an existing shared template, and generate a phone-width preview.
- `scripts/validate_update.py`: compare original and updated packages without opening Anki.
- `scripts/test_kit.py`: test highlighting, field wrapping, and validator failure cases using disposable synthetic data.
- `examples/`: synthetic examples and a generated preview, with no user deck data.

## Set up and verify

Run from this directory:

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/test_kit.py
.venv/bin/python scripts/paper.py preview examples/cards.json --output examples/preview.html
```

Run the optional strict archive check for an update:

```sh
.venv/bin/python scripts/validate_update.py /path/original.apkg /path/update.apkg --report /path/validation.json
```

The validator is deliberately strict. It permits only note field content and its modification/checksum/sort metadata to change. It checks the exported package, not Anki's eventual import result or the accuracy of the questions. The agent must separately inspect content, transcriptions, and rendering.

The strict validator supports ordinary SQLite `.anki2`/`.anki21` package databases and Zstandard-compressed `.anki21b` databases. They reject ambiguous database selection. They do not modify your live collection, import a package, or automate Anki.

## References

- [Anki official Python library](https://docs.ankiweb.net/addons/command-line-use)
- [Anki packaged-deck updating](https://docs.ankiweb.net/importing/packaged-decks.html)
- [Anki styling and HTML](https://docs.ankiweb.net/templates/styling.html)
- [Pygments HTML formatting](https://pygments.org/docs/formatters/)
- [Reported macOS accessibility crash in Anki Browse](https://forums.ankiweb.net/t/macos-accessibility-scan-can-crash-browse-when-a-row-is-selected/70882)

Anki import labels and package formats can change. Check the installed version's behavior before relying on unfamiliar options.
