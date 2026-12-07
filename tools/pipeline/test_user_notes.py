import gzip
import json
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import user_notes

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "app" / "src" / "main" / "assets" / "data"


class UserNotesTest(unittest.TestCase):
    def test_developer_sentences_are_dropped(self):
        self.assertEqual("omnis — all.", user_notes.user_note("curated:omnis", "Gen.2.1 omnis — all. Prefer all over all-men."))
        self.assertEqual(
            user_notes.CURATED_NOTE,
            user_notes.user_note("curated:aqua", "Noun aqua — NEVER aquor fetch/bring water. Unshippable if fetch."),
        )
        self.assertEqual(user_notes.CURATED_NOTE, user_notes.user_note("curated:sua", "Possessive suus — Fill stub."))
        self.assertEqual(
            user_notes.GENERIC_NOTE, user_notes.user_note("w:amo", "POS-preferred (V) over first DICTLINE stem.")
        )

    def test_clean_notes_pass_through(self):
        for note in ("Genitive of Deus.", "Corrected per review; Gloss ≠ verse translation.", "(satum = seah); Gloss ≠ verse translation."):
            self.assertEqual(note, user_notes.user_note("curated:x", note))

    def test_no_shipped_gloss_note_carries_a_developer_marker(self):
        glosses = json.loads(gzip.decompress((ASSETS / "glosses.json.gz").read_bytes()))
        bad = [(g["id"], g["note"]) for g in glosses.values() if g.get("note") and user_notes.DEV_MARKER.search(g["note"])]
        self.assertEqual([], bad[:5])

    def test_no_shipped_asset_names_the_reviewer(self):
        for path in sorted(ASSETS.rglob("*")):
            if not path.is_file():
                continue
            raw = path.read_bytes()
            text = gzip.decompress(raw) if path.suffix == ".gz" else raw
            self.assertNotIn(b"Scriba", text, str(path))


if __name__ == "__main__":
    unittest.main()
