"""Run with: python -m unittest discover -s tests/localization -v"""
import gettext
import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "utils"))

from extract_game_pot import extract
from prepare_language import encode, parse_po, validate_placeholders
from repair_catalog import field, numbered, repair


class CatalogToolsTest(unittest.TestCase):
    def test_restore_named_tokens_and_reordered_translation(self):
        source = '\tHello <first> <last>.'
        original, _ = numbered(source)
        po = 'msgid "' + encode(original) + '"\nmsgstr "{1}{3} {2}"\n'
        restored, changed, unresolved = repair(po, {original: {source: {('data/test.txt', 1)}}})
        self.assertEqual(len(changed), 1)
        self.assertFalse(unresolved)
        self.assertEqual(field(restored, 'msgid'), source)
        self.assertEqual(field(restored, 'msgstr'), '\t<last> <first>')
        self.assertFalse(repair(restored, {})[1])

    def test_first_marker_can_be_a_command_not_a_tab(self):
        source = 'Press <View star map>.'
        key, _ = numbered(source)
        po = 'msgid "' + key + '"\nmsgstr "Appuyer sur {1}."\n'
        restored, _, unresolved = repair(po, {key: {source: set()}})
        self.assertFalse(unresolved)
        self.assertEqual(field(restored, 'msgstr'), 'Appuyer sur <View star map>.')

    def test_ambiguous_sources_and_missing_markers_are_refused(self):
        key = 'Visit {1}.'
        po = 'msgid "' + key + '"\nmsgstr "Visiter {1}."\n'
        index = {key: {'Visit <planet>.': {('data/a.txt', 1)}, 'Visit <destination>.': {('data/b.txt', 1)}}}
        self.assertEqual(repair(po, index)[2][0][2], 2)
        referenced = '#: data/b.txt:1\n' + po
        self.assertEqual(field(repair(referenced, index)[0], 'msgid'), 'Visit <destination>.')
        missing = po.replace('Visiter {1}.', 'Visiter.')
        self.assertTrue(repair(missing, {key: {'Visit <planet>.': set()}})[2])

    def test_compiler_rejects_changed_named_tokens(self):
        validate_placeholders({'Hello <name>': 'Bonjour <name>'})
        for translated in ('Bonjour', 'Bonjour <planet>', 'Bonjour <name> <name>'):
            with self.assertRaises(ValueError):
                validate_placeholders({'Hello <name>': translated})

    def test_extractor_retains_plurals_and_avoids_overridden_mission_ids(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            (root / 'data').mkdir()
            (root / 'source').mkdir()
            (root / 'data/test.txt').write_text('mission "internal-id"\n\tname "Visit <planet>"\n'
                                              'mission "Fallback to <planet>"\n\tjob\n', encoding='utf-8')
            (root / 'source/Test.cpp').write_text('Translations::GetPlural("<n> ton", "<n> tons", n);', encoding='utf-8')
            entries = extract(root)
            self.assertNotIn(('', 'internal-id'), entries)
            self.assertIn(('', 'Visit <planet>'), entries)
            self.assertIn(('', 'Fallback to <planet>'), entries)
            self.assertEqual(entries[('', '<n> ton')]['plural'], '<n> tons')

    def test_bundled_japanese_po_and_mo_agree(self):
        path = ROOT / 'languages/Ja/LC_MESSAGES/endless-sky.po'
        entries = parse_po(path.read_text(encoding='utf-8').splitlines())
        validate_placeholders(entries)
        with path.with_suffix('.mo').open('rb') as stream:
            catalog = gettext.GNUTranslations(stream)
        for key, value in entries.items():
            context, _, text = key.rpartition('\x04')
            singular, separator, plural = text.partition('\0')
            if not text:
                continue
            with self.subTest(context=context, source=singular[:60]):
                self.assertNotRegex(singular, r'\{[0-9]+\}')
                if separator:
                    for n in (0, 1, 2, 100):
                        self.assertEqual(catalog.npgettext(context, singular, plural, n) if context
                                         else catalog.ngettext(singular, plural, n), value.split('\0')[0])
                else:
                    self.assertEqual(catalog.pgettext(context, text) if context else catalog.gettext(text), value)

    def test_extractor_assigns_system_contexts_from_english_source_names(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            (root / 'data').mkdir()
            (root / 'data/map.txt').write_text(
                'system Sol\n\tlink Sirius\n'
                'system "Kor En\'lakfar"\n\tpos 100 200\n'
                'system "1 Axis"\n\tlink Sol\n'
                'event "Later change"\n\tsystem "Not a new system"\n', encoding='utf-8')
            entries = extract(root)
            self.assertEqual(set(entries), {('System-' + name, name)
                                           for name in ('Sol', "Kor En'lakfar", '1 Axis')})
            self.assertEqual(entries[('System-Sol', 'Sol')]['refs'], {'data/map.txt:1'})


if __name__ == '__main__':
    unittest.main()
