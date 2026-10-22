# Use the official Anki Python library

Read this reference before deck discovery, collection changes, or package creation. Prefer the `anki` Python package and its collection, note, deck, media, import, and export APIs. Keep `scripts/paper.py` for HTML/CSS generation. It does not manage collections.

## Environment and isolation

Use an isolated virtual environment. Determine a library version compatible with the user's Anki version and source package, install `anki==VERSION`, and record the exact version and Python version in the task's validation report. Resolve VERSION before running the install command. Inspect that version's documented API signatures instead of assuming examples from another release apply. Do not silently upgrade a collection to make an incompatible version work.

Open only disposable working collections with `anki.collection.Collection`. Opening a collection may write metadata or migrate its schema, so a Collection object is not a read-only connection. Keep the original export and live profile untouched. Close every Collection in a finally block before inspecting its database or packaging artifacts.

For deck lookup, obtain a consistent snapshot of the selected local profile through SQLite's backup mechanism with a read-only source connection, then use the official library on the snapshot. A read-only backup is the narrow exception to the library-first rule. Do not copy only the main database while a WAL may contain changes. An existing read-only deck-list API is also suitable. With multiple profiles, keep their inventories separate. Use an export or supplied list if a consistent snapshot cannot be obtained.

## Existing-note updates

1. Hash and preserve the original export. Import it with the official package API into an isolated collection, retaining scheduling and media for the preservation audit. Disable unwanted note-type merging. Verify the import against the source, including original note/card identities, review history, scheduling, and templates. If the importer changes them, stop and investigate before transforming fields.
2. Capture a baseline after import. Load existing notes by ID, change only the intended fields, and save through the official note-update API. Let Anki compute field metadata and sync bookkeeping. Keep shared note types and card templates unchanged. Never delete/recreate notes to restyle them or invoke scheduling operations.
3. Export the selected scope through the official package API with scheduling and media retained for comparison. Preserve source media, including replaced screenshots, in working sources. Check whether the exporter includes unused media; record any omitted unreferenced files and deliver a recovery media copy if needed. All still-referenced media must be included.
4. Reimport the final package into another disposable collection and compare its contents with the baseline and the original source. Also test importing it over a disposable copy of the original with the intended user import options. Require the expected note updates and zero added or removed notes/cards. Check progress again after that update import. Do not test against the live collection.

## New cards

Create a disposable collection, dedicated note types, and new notes through the official APIs. Use the shared templates and highlighted field content. Save stable batch GUIDs and destination metadata in the manifest, and reuse them for revisions. Export only the new batch, with media and without scheduling history or deck presets. Do not export unrelated cards from a profile snapshot used for discovery. Verify destination routing and batch identities by importing into a disposable collection.

## Validation with official exports

The library may change collection metadata, sync counters, schema representation, ZIP metadata, or compression. Those differences require an explicit report; they do not justify ignoring changes to user data.

For existing updates, compare original and final note IDs/GUIDs, note-type assignments, tags, flags, field count, and exact cloze markers. Compare card identities, ordinals, deck assignments, scheduling, flags and custom data, every review-history entry, shared templates, note types, and deck settings. Compare referenced media by content hash. List every changed field and every other difference, with its reason. Allow bookkeeping differences only when traced to the selected library's behavior. Fail on unexplained differences, added/removed cards, changed progress, or altered shared templates. Verify the source hash remains unchanged.

`scripts/validate_update.py` is an additional strict checker for the earlier field-only archive workflow. It requires identical schemas, all other tables, and archive members. It may reject a valid official export because of bookkeeping or packaging differences. Keep it strict. Do not claim it passed when it did not, and do not treat a failure as permission to waive preservation checks. The kit does not yet include an automated semantic comparator for official exports. Implement and run version-appropriate comparisons and the disposable import checks above, saving the report with each output. If those checks cannot be completed, label the output unverified and do not present it as ready to update the original deck.

## Fallbacks and handoff

If the official library cannot handle the source, report the concrete compatibility problem and try a compatible isolated version. Do not silently fall back to raw SQL writes or a third-party generator for existing-note updates. Read-only database inspection remains useful for independent validation. Keep the original package for recovery.

Deliver an `.apkg` for manual import. This workflow does not authorize changing the live collection, launching the interface, installing an add-on, or syncing. Report which import, preservation, and rendering checks actually ran.

## References

- [Official command-line use](https://docs.ankiweb.net/addons/command-line-use)
- [Official collection, note, import, and export APIs](https://docs.ankiweb.net/addons/the-anki-module)
- [Documentation source](https://github.com/ankitects/anki/blob/main/docs-site/addons/the-anki-module.mdx)
