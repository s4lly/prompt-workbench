#!/usr/bin/env python3
"""Strictly compare two field-only Anki update packages. Never opens Anki."""
import argparse
import hashlib
import json
import re
import sqlite3
import tempfile
import zipfile
from pathlib import Path

import zstandard


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_package(path):
    """Return actual database bytes, member name, and hashes of other members."""
    with zipfile.ZipFile(path) as package:
        names = package.namelist()
        require(len(names) == len(set(names)), 'Duplicate ZIP member names.')
        require(package.testzip() is None, 'ZIP integrity check failed.')
        if 'collection.anki21b' in names:
            require('collection.anki21' not in names, 'Ambiguous collection database members.')
            name = 'collection.anki21b'
            with package.open(name) as stream:
                data = zstandard.ZstdDecompressor().stream_reader(stream).read()
        elif 'collection.anki21' in names:
            name = 'collection.anki21'
            data = package.read(name)
        else:
            require('collection.anki2' in names, 'No supported collection database found.')
            name = 'collection.anki2'
            data = package.read(name)
        require(data.startswith(b'SQLite format 3\x00'), 'Collection is not an SQLite database.')
        other = {n: hashlib.sha256(package.read(n)).hexdigest() for n in names if n != name}
    return data, name, other


def connect(path):
    db = sqlite3.connect(f'{path.as_uri()}?mode=ro', uri=True)
    db.create_collation('unicase', lambda a, b: (a.casefold() > b.casefold()) - (a.casefold() < b.casefold()))
    return db


def quote(name):
    return '"' + name.replace('"', '""') + '"'


def rows(db, table):
    return sorted(db.execute('SELECT * FROM ' + quote(table)).fetchall(), key=repr)


def validate(original, updated):
    original, updated = Path(original).resolve(), Path(updated).resolve()
    require(original != updated, 'Original and update must be separate files.')
    hashes = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in (original, updated)}
    before, member, media = read_package(original)
    after, other_member, other_media = read_package(updated)
    require(member == other_member, 'Collection storage format changed.')
    require(media == other_media, 'An archive member other than the database changed.')
    with tempfile.TemporaryDirectory() as temp:
        a, b = Path(temp)/'original.sqlite', Path(temp)/'update.sqlite'
        a.write_bytes(before)
        b.write_bytes(after)
        left, right = connect(a), connect(b)
        try:
            for db in (left, right):
                require(db.execute('PRAGMA integrity_check').fetchall() == [('ok',)], 'SQLite integrity check failed.')
            schema_query = "SELECT type,name,tbl_name,sql FROM sqlite_master ORDER BY type,name"
            require(left.execute(schema_query).fetchall() == right.execute(schema_query).fetchall(), 'Database schema changed.')
            tables = [r[0] for r in left.execute("SELECT name FROM sqlite_master WHERE type='table'")]
            require({'notes', 'cards', 'revlog'} <= set(tables), 'Required Anki tables are missing.')
            for table in tables:
                if table != 'notes':
                    require(rows(left, table) == rows(right, table), f'Protected table changed: {table}')
            columns = [r[1] for r in left.execute('PRAGMA table_info(notes)')]
            permitted = {'flds', 'mod', 'sfld', 'csum'}
            require({'id', 'guid', 'mid', 'flds', 'mod'} <= set(columns), 'Unsupported notes schema.')
            old = {r[0]: r for r in left.execute('SELECT * FROM notes ORDER BY id')}
            new = {r[0]: r for r in right.execute('SELECT * FROM notes ORDER BY id')}
            require(old.keys() == new.keys(), 'Notes were added or removed.')
            field_index, time_index = columns.index('flds'), columns.index('mod')
            changed = 0
            clozes = 0
            pattern = r'\{\{c\d+::[\s\S]*?\}\}'
            for nid, old_row in old.items():
                new_row = new[nid]
                for index, column in enumerate(columns):
                    if column not in permitted:
                        require(old_row[index] == new_row[index], f'Protected note column changed: {column}, note {nid}')
                old_fields, new_fields = old_row[field_index], new_row[field_index]
                require(old_fields.count('\x1f') == new_fields.count('\x1f'), f'Field count changed: note {nid}')
                old_clozes = re.findall(pattern, old_fields)
                require(old_clozes == re.findall(pattern, new_fields), f'Cloze markers changed: note {nid}')
                clozes += len(old_clozes)
                if old_fields != new_fields:
                    changed += 1
                    require(new_row[time_index] > old_row[time_index], f'Changed note lacks newer modification time: {nid}')
            require(changed > 0, 'Update contains no changed note fields.')
            report = {'status': 'pass', 'notes_total': len(old), 'notes_updated': changed,
                      'cards_preserved': left.execute('SELECT count(*) FROM cards').fetchone()[0],
                      'review_entries_preserved': left.execute('SELECT count(*) FROM revlog').fetchone()[0],
                      'cloze_markers_preserved': clozes, 'all_other_tables_unchanged': True,
                      'all_other_archive_members_unchanged': True,
                      'original_sha256': hashes[original], 'update_sha256': hashes[updated],
                      'scope': 'Static package validation; import, rendering, and content accuracy not tested.'}
        finally:
            left.close()
            right.close()
    for path, digest in hashes.items():
        require(hashlib.sha256(path.read_bytes()).hexdigest() == digest, 'A package changed during validation.')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('original', type=Path)
    parser.add_argument('updated', type=Path)
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    try:
        report = validate(args.original, args.updated)
    except (ValueError, sqlite3.Error, zipfile.BadZipFile, OSError, zstandard.ZstdError) as error:
        report = {'status': 'fail', 'error': str(error)}
    result = json.dumps(report, indent=2)
    if args.report:
        args.report.write_text(result + '\n')
    print(result)
    raise SystemExit(0 if report['status'] == 'pass' else 1)


if __name__ == '__main__':
    main()
