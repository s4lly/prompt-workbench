#!/usr/bin/env python3
"""Disposable tests. No user collection or UI access."""
import json
import sqlite3
import tempfile
import unittest
import zipfile
from pathlib import Path

import zstandard

from paper import code_text, highlight_code, preview, wrap_field
from validate_update import validate


def package(path, *, updated=False, mutation=None, modern=True):
    with tempfile.TemporaryDirectory() as temp:
        dbpath = Path(temp)/'fixture.sqlite'
        db = sqlite3.connect(dbpath)
        db.executescript('''
CREATE TABLE notes (id integer PRIMARY KEY, guid text, mid integer, mod integer, usn integer, tags text, flds text, sfld text, csum integer, flags integer, data text);
CREATE TABLE cards (id integer PRIMARY KEY, nid integer, did integer, ord integer, due integer, ivl integer, reps integer, lapses integer, data text);
CREATE TABLE revlog (id integer PRIMARY KEY, cid integer, ease integer, ivl integer);
CREATE TABLE notetypes (id integer PRIMARY KEY, name text, config blob);
''')
        fields = 'A function {{c1::returns}} a value.\x1fExtra'
        if updated:
            fields = '<p>A function {{c1::returns}} a value.</p>\x1f<p>Extra</p>'
        db.execute('INSERT INTO notes VALUES(1,?,?,?,?,?,?,?,?,?,?)',
                   ('original-guid', 10, 101 if updated else 100, 0, ' tag ', fields, 'A function', 5, 0, ''))
        db.execute('INSERT INTO cards VALUES(1,1,1000,0,17,12,8,2,?)', ('{"stability":12.3}',))
        db.execute('INSERT INTO revlog VALUES(99,1,3,12)')
        db.execute('INSERT INTO notetypes VALUES(10,?,?)', ('Cloze', b'unchanged-template'))
        mutations = {
            'schedule': 'UPDATE cards SET due=18',
            'review': 'UPDATE revlog SET ease=4',
            'template': "UPDATE notetypes SET config=x'00'",
            'guid': "UPDATE notes SET guid='different'",
            'cloze': "UPDATE notes SET flds=replace(flds,'c1::','c2::')",
            'added': "INSERT INTO notes SELECT 2,'new-guid',mid,mod,usn,tags,flds,sfld,csum,flags,data FROM notes",
            'mtime': 'UPDATE notes SET mod=100',
        }
        if mutation in mutations:
            db.execute(mutations[mutation])
        db.commit()
        db.close()
        with zipfile.ZipFile(path, 'w') as archive:
            raw = dbpath.read_bytes()
            if modern:
                archive.writestr('meta', b'\x08\x03')
                archive.writestr('collection.anki21b', zstandard.ZstdCompressor().compress(raw))
                archive.writestr('collection.anki2', b'dummy member: must not be selected')
            else:
                archive.writestr('collection.anki2', raw)
            archive.writestr('media', b'{}')
            archive.writestr('0', b'changed' if mutation == 'media' else b'image fixture')


class KitTests(unittest.TestCase):
    def test_code_roundtrip(self):
        examples = {
            'typescript': 'type Box<T> = { value: T };\nconst x: Box<string> = { value: "<&>" };\n',
            'javascript': 'const x = `hello ${name}`;\n// a & b < c\n',
            'html': '<button title="a & b">Go</button>\n',
            'text': "Type 'string' is not assignable to type 'number'.\n",
        }
        for language, source in examples.items():
            with self.subTest(language=language):
                self.assertEqual(code_text(highlight_code(source, language)), source)

    def test_cloze_highlight_rejected(self):
        with self.assertRaises(ValueError):
            highlight_code('const x = {{c1::42}};')

    def test_basic_and_cloze_wrappers(self):
        self.assertIn('display:none', wrap_field('Answer', 'TypeScript', 'back'))
        self.assertNotIn('display:none', wrap_field('{{c1::answer}}', 'TypeScript', 'back', 'cloze'))
        self.assertIn('&lt;Topic&gt;', wrap_field('Question', '<Topic>', 'front'))

    def test_valid_updates(self):
        for modern in (False, True):
            with self.subTest(modern=modern), tempfile.TemporaryDirectory() as temp:
                original, update = Path(temp)/'original.apkg', Path(temp)/'update.apkg'
                package(original, modern=modern)
                package(update, updated=True, modern=modern)
                result = validate(original, update)
                self.assertEqual(result['notes_updated'], 1)
                self.assertEqual(result['cloze_markers_preserved'], 1)

    def test_rejects_protected_changes(self):
        for mutation in ('schedule', 'review', 'template', 'guid', 'cloze', 'added', 'mtime', 'media'):
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as temp:
                original, update = Path(temp)/'original.apkg', Path(temp)/'update.apkg'
                package(original)
                package(update, updated=True, mutation=mutation)
                with self.assertRaises(ValueError):
                    validate(original, update)

    def test_preview(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/'preview.html'
            preview([{'title': 'Example', 'topic': 'TypeScript',
                      'front': [{'type': 'code', 'text': 'type X = string;'}],
                      'back': [{'type': 'text', 'text': 'A type alias.'}]}], path)
            output = path.read_text()
            self.assertEqual(output.count('<iframe sandbox'), 2)
            self.assertIn('375', output)
            self.assertIn('nightMode', output)


if __name__ == '__main__':
    unittest.main(verbosity=2)
