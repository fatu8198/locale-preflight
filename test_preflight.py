import json
import unittest
from datetime import date
from pathlib import Path
from preflight import validate


class ManifestTests(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads(Path(__file__).with_name("example.json").read_text())

    def check(self, rows):
        return validate(rows, {"en", "zh-CN", "zh-Hant"}, date(2025, 1, 1))

    def test_complete(self):
        self.assertEqual(self.check(self.rows), [])

    def test_incomplete(self):
        self.assertEqual(self.check(self.rows[1:]), ["garden: missing en"])

    def test_duplicate(self):
        self.assertIn("duplicate translation", self.check(self.rows * 2)[0])

    def test_rejected(self):
        for change in [dict(status="draft"), dict(date="2025-01-02"),
                       dict(date="2024-02-30"), dict(path="../en.md"),
                       dict(lang="fr"), dict(id="../"), dict(id=None)]:
            with self.subTest(change=change):
                self.assertTrue(self.check([dict(self.rows[0], **change)] + self.rows[1:]))
