import json
import tempfile
import unittest
from pathlib import Path
from corpus import build, words


class CorpusTests(unittest.TestCase):
    def test_tokens(self):
        self.assertEqual(words("A-b, HI! a’b 12 ‘Hi’"), ["a-b", "hi", "a'b", "hi"])

    def test_ranges(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for lang in ('ctd', 'eng'):
                verses = {'1': {'text': 'Test', 'title': 'Ignore'}, '3': {'text': 'Other'}}
                if lang == 'ctd':
                    verses['1']['merge'] = '2'
                doc = {'info': {'identify': lang, 'language': {'iso': {'639-3': lang}}},
                       'book': {'1': {'chapter': {'1': {'verse': verses}}}}}
                (root / lang).write_text(json.dumps(doc))
            args = root/'ctd', root/'eng', None, root/'out'
            result = build(*args)
            self.assertEqual(result['tokens'], 2)
            self.assertEqual(result['parallel_candidates'], 1)
            self.assertEqual(json.loads((root/'out/parallel.jsonl').read_text())['id'], '01.001.003')
            with self.assertRaises(FileExistsError):
                build(*args)
