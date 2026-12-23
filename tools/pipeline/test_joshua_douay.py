import hashlib
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "pipeline"))
import build_genesis_pack as B

SOURCES = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
DRBO = B.load_drbo_douay()
LATIN = B.parse_vulgate(B.VULGATE_JOSHUA, "JOS")
ENG = B.parse_douay(B.DOUAY_JOSHUA)
JOSH = {tuple(map(int, k.split(".")[1:])): t for k, t in DRBO.items() if k.startswith("Josh.")}


def section(title: str) -> str:
    start = SOURCES.index(title)
    return SOURCES[start:SOURCES.index("\n###", start + 1)]


def whole_word(wrong: str, text: str) -> int:
    return len(re.findall(rf"(?<!\w){re.escape(wrong)}(?!\w)", text))


class JoshuaDouayTest(unittest.TestCase):
    def test_the_joshua_sources_are_pinned_and_match_the_drbo_verses(self):
        self.assertEqual("58ee4a4ba877c2310ce6b7b0e643dadec2b1e8c1b32d0b9f998298a5715fb8e2", hashlib.sha256(B.VULGATE_JOSHUA.read_bytes()).hexdigest())
        self.assertEqual("34bfab101c649c07e7ba0e8502ffc753cfbd42ab0e27db2ed959acf36cab9148", hashlib.sha256(B.DOUAY_JOSHUA.read_bytes()).hexdigest())
        self.assertEqual((24, 658, 659), (len({c for c, _ in LATIN}), len(LATIN), len(ENG)))
        self.assertEqual(sorted(LATIN), sorted(JOSH))
        self.assertFalse([k for k in DRBO if k.startswith(("Jos.", "JOS."))])

    def test_the_source_table_takes_each_verse_from_the_eng_dra_verse_that_holds_it(self):
        table = B.JOSHUA_DOUAY_SOURCE
        self.assertEqual(40, len(table))
        self.assertEqual({2: 15, 18: 25}, {c: sum(k[0] == c for k in table) for c in (2, 18)})
        self.assertEqual((2, 11), table[(2, 9)])
        self.assertEqual({(2, v): (2, v + 2) for v in range(11, 25)}, {k: s for k, s in table.items() if k[0] == 2 and k != (2, 9)})
        self.assertEqual({(18, v): (18, v + 1) for v in (*range(3, 21), *range(22, 29))}, {k: s for k, s in table.items() if k[0] == 18})
        self.assertNotIn((18, 22), table.values())
        rows = re.findall(r"^\| (\d+)\.(\d+) \| (\d+)\.(\d+) \|$", section("### Source table, Joshua"), re.M)
        self.assertEqual(table, {(int(a), int(b)): (int(c), int(d)) for a, b, c, d in rows})

    def test_2_10_and_18_21_are_restored_verbatim_from_drbo_where_eng_dra_has_no_whole_verse(self):
        restores = B.DRBO_RESTORES["Josh"]
        self.assertEqual({(2, 10), (18, 21)}, set(restores))
        for key, text in restores.items():
            self.assertEqual(JOSH[key], text)
            self.assertEqual((text, B.DRBO_RESTORE_SOURCE, [{"vulgate": f"Josh.{key[0]}.{key[1]}", "reason": "eng-dra has no text for this verse", "resolution": "drbo_restore"}]),
                             B.douay_english("Josh", *key, ENG))
            self.assertNotIn(key, B.JOSHUA_DOUAY_SOURCE)
            self.assertIn(f"| Josh {key[0]}.{key[1]} | https://www.drbo.org/chapter/060{key[0]:02d}.htm |", SOURCES)
        self.assertEqual(1, sum(t == JOSH[(2, 10)] for t in restores.values()))
        self.assertEqual(1, sum(t == JOSH[(18, 21)] for t in restores.values()))
        self.assertTrue(JOSH[(2, 10)].startswith("We have heard that "))
        self.assertEqual(JOSH[(2, 10)], "We have heard that " + ENG[(2, 10)])
        self.assertEqual("We have heard that", ENG[(2, 12)])
        self.assertNotIn((2, 10), B.JOSHUA_DOUAY_SOURCE)
        self.assertEqual("And their cities were, Jericho and Bethhagla and Vale-Casis,", JOSH[(18, 21)])
        self.assertNotIn(JOSH[(18, 21)], ENG.values())

    def test_the_dummy_eng_dra_verse_18_22_is_never_a_source_and_stops_the_build_if_read(self):
        self.assertEqual("dummy verses inserted by amos", ENG[(18, 22)])
        self.assertEqual([(18, 22)], [k for k, t in ENG.items() if B.DOUAY_PLACEHOLDER.search(t)])
        self.assertNotIn((18, 22), B.JOSHUA_DOUAY_SOURCE.values())
        self.assertEqual((18, 23), B.JOSHUA_DOUAY_SOURCE[(18, 22)])
        with self.assertRaises(ValueError):
            B.douay_english("Josh", 18, 3, {(18, 3): "dummy verses inserted by amos"})
        for key in JOSH:
            text = B.douay_english("Josh", *key, ENG)[0]
            self.assertFalse(B.DOUAY_PLACEHOLDER.search(text), key)

    def test_every_fix_is_counted_and_logged_in_sources_md(self):
        for fixes in B.DOUAY_FIXES["Josh"]:
            for key, entries in fixes.items():
                text = ENG[B.JOSHUA_DOUAY_SOURCE.get(key, key)]
                for wrong, right, count in entries:
                    self.assertEqual(count, whole_word(wrong, text), (key, wrong))
                    self.assertIn(f"| {key[0]}.{key[1]} | {wrong} | {right} | {count} |", SOURCES)
        counts = [(len(t), sum(len(f) for f in t.values())) for t in B.DOUAY_FIXES["Josh"]]
        self.assertEqual([(37, 39), (21, 22)], counts)
        self.assertEqual(61, sum(n for _, n in counts))

    def test_every_joshua_verse_reads_as_drbo_word_for_word(self):
        for key in JOSH:
            self.assertEqual(JOSH[key], B.douay_english("Josh", *key, ENG)[0], key)
        sources = {key: B.douay_english("Josh", *key, ENG)[1] for key in JOSH}
        self.assertEqual(2, sum(s == B.DRBO_RESTORE_SOURCE for s in sources.values()))
        self.assertEqual(40, sum(s.startswith("Douay-Rheims Challoner (eng-dra Josh.") for s in sources.values()))

    def test_joshua_ships_at_0_1_26_and_the_catalog_takes_it(self):
        self.assertEqual("0.1.47-poc", B.PACK_VERSION)
        self.assertEqual("0.1.26-poc", B.BOOK_VERSIONS["Josh"])


    def test_the_deuteronomy_hebrew_check_is_verse_bound_for_later_books(self):
        self.assertIn(B.DEUTERONOMY_HEBREW_SOURCE, B.VERSE_BOUND_SOURCES)
        hebrew = {"source": B.DEUTERONOMY_HEBREW_SOURCE, "primary": "plains", "note": None}
        self.assertEqual("curated:new", B.scriba_row_id("curated:new", "curated:old", "plains", None, {"curated:old": hebrew}, set(), "_josh"))


if __name__ == "__main__":
    unittest.main()
