import gzip
import hashlib
import json
import re
import shutil
import tempfile
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "pipeline"))
import build_genesis_pack
import extract_drbo_douay

DATA = ROOT / "app" / "src" / "main" / "assets" / "data"
PIN = json.loads(build_genesis_pack.DRBO_DOUAY.read_text(encoding="utf-8"))
DRBO = build_genesis_pack.load_drbo_douay()
SOURCES = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")


def book(osis: str) -> dict:
    return json.loads(gzip.decompress((DATA / "books" / f"{osis}.json.gz").read_bytes()))


class DrboPinTest(unittest.TestCase):
    def test_the_pin_matches_its_sha256_and_lists_every_page_in_sources(self):
        self.assertEqual(build_genesis_pack.DRBO_DOUAY_SHA256, hashlib.sha256(build_genesis_pack.DRBO_DOUAY.read_bytes()).hexdigest())
        self.assertIn(build_genesis_pack.DRBO_DOUAY_SHA256, SOURCES)
        expected = [extract_drbo_douay.url(n, c) for _, n, chapters in extract_drbo_douay.BOOKS for c in range(1, chapters + 1)]
        self.assertEqual(expected, list(PIN["pages"]))
        self.assertEqual(1163, len(expected))
        for url, digest in PIN["pages"].items():
            self.assertRegex(digest, r"^[0-9a-f]{64}$")
            self.assertIn(f"| {url} | {digest} |", SOURCES)

    def test_the_pin_has_exactly_the_verses_the_packs_ship(self):
        for osis, count in (("Gen", 1530), ("Exo", 1211), ("Lev", 858), ("Num", 1288), ("Deut", 959)):
            ids = [v["id"] for v in book(osis)["verses"]]
            self.assertEqual(count, len(ids))
            self.assertEqual(ids, [k for k in DRBO if k.startswith(f"{osis}.")])
        self.assertEqual(658, len([k for k in DRBO if k.startswith("Josh.")]))
        self.assertEqual(618, len([k for k in DRBO if k.startswith("Judg.")]))
        self.assertEqual(85, len([k for k in DRBO if k.startswith("Ruth.")]))
        self.assertEqual(811, len([k for k in DRBO if k.startswith("1Sam.")]))
        self.assertEqual(694, len([k for k in DRBO if k.startswith("2Sam.")]))
        self.assertEqual(817, len([k for k in DRBO if k.startswith("1Kgs.")]))
        self.assertEqual(719, len([k for k in DRBO if k.startswith("2Kgs.")]))
        self.assertEqual(940, len([k for k in DRBO if k.startswith("1Chr.")]))
        self.assertEqual(822, len([k for k in DRBO if k.startswith("2Chr.")]))
        self.assertEqual(280, len([k for k in DRBO if k.startswith("Ezra.")]))
        self.assertEqual(404, len([k for k in DRBO if k.startswith("Neh.")]))
        self.assertEqual(298, len([k for k in DRBO if k.startswith("Tob.")]))
        self.assertEqual(345, len([k for k in DRBO if k.startswith("Jdt.")]))
        self.assertEqual(275, len([k for k in DRBO if k.startswith("Esth.")]))
        self.assertEqual(1070, len([k for k in DRBO if k.startswith("Job.")]))
        self.assertEqual(2528, len([k for k in DRBO if k.startswith("Ps.")]))
        self.assertEqual(915, len([k for k in DRBO if k.startswith("Prov.")]))
        self.assertEqual(1591, len([k for k in DRBO if k.startswith("Sir.")]))
        self.assertEqual(1292, len([k for k in DRBO if k.startswith("Isa.")]))
        self.assertEqual(31632, len(DRBO))
        self.assertFalse([k for k, t in DRBO.items() if not t or t != t.strip() or "  " in t or re.search(r"<|&\w+;", t)])

    def test_chapter_notes_are_dropped_from_a_page(self):
        page = ('<td class=textarea><p><a class=vn href="/x?l=1-#x">1</a>In the beginning &amp; end.'
                '<p class=note>[1] a note</p><a class=vn href="/x?l=2-#x">2</a> And\xa0the  earth.</table>')
        self.assertEqual({1: "In the beginning & end.", 2: "And the earth."}, extract_drbo_douay.chapter_verses(page))


    def test_a_leading_byte_order_mark_does_not_change_a_page_hash(self):
        from unittest import mock
        raw = b'<td class=textarea><p><a class=vn href="/x?l=1-#x">1</a>In the beginning.</table>'
        url = extract_drbo_douay.url(7, 1)
        pinned = hashlib.sha256(raw).hexdigest()
        self.assertEqual(pinned, extract_drbo_douay.page_sha256(raw, pinned))
        self.assertEqual(pinned, extract_drbo_douay.page_sha256(b"\xef\xbb\xbf" + raw, pinned))
        self.assertNotEqual(pinned, extract_drbo_douay.page_sha256(b"\xef\xbb\xbf" + raw + b" ", pinned))
        with tempfile.TemporaryDirectory() as tmp:
            plain = Path(tmp) / "plain"
            marked = Path(tmp) / "marked"
            plain.mkdir()
            marked.mkdir()
            (plain / "07001.htm").write_bytes(raw)
            (marked / "07001.htm").write_bytes(b"\xef\xbb\xbf" + raw)
            with mock.patch.object(extract_drbo_douay, "BOOKS", (("Judg", 7, 1),)), mock.patch.object(extract_drbo_douay, "PINNED_PAGES", {url: pinned}):
                self.assertEqual({url: pinned}, extract_drbo_douay.extract(plain)["pages"])
                self.assertEqual({url: pinned}, extract_drbo_douay.extract(marked)["pages"])
                (marked / "07001.htm").write_bytes(b"\xef\xbb\xbf" + raw + b" ")
                self.assertNotEqual(pinned, extract_drbo_douay.extract(marked)["pages"][url])
        self.assertEqual(21, len([u for u in PIN["pages"] if "/chapter/07" in u]))


if __name__ == "__main__":
    unittest.main()
