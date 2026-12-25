import gzip
import hashlib
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "pipeline"))
import build_genesis_pack as B
import user_notes

DATA = ROOT / "app" / "src" / "main" / "assets" / "data"
SCRIBA_SHA = "f8f82ce1aec3b05b683e636e356e9cfeaf451f15009b00aa59e0bc91594f41ef"
DRBO_SHA = "c9cc5294a4434b551e5f31e3442a3f5a0786c21c2a703592e94df2433930e2b9"


def load(rel: str):
    return json.loads(gzip.decompress((DATA / rel).read_bytes()))


def words(book):
    return [w for verse in book["verses"] for w in verse["words"]]


GLOSSES = load("glosses.json.gz")
EARLIER_BOOKS = ("Gen", "Exo", "Lev", "Num", "Deut", "Josh", "Judg", "Ruth", "1Sam", "2Sam", "1Kgs", "2Kgs", "1Chr", "2Chr", "Ezra", "Neh", "Tob", "Jdt", "Esth", "Job", "Ps", "Prov", "Eccl")
EARLIER = [load(f"books/{osis}.json.gz") for osis in EARLIER_BOOKS]
SONG = load("books/Song.json.gz")
CATALOG = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
TOKENS = {f"{v['chapter']}.{v['verse']}#{i}": w for v in SONG["verses"] for i, w in enumerate(v["words"])}
DRBO = {k: t for k, t in B.load_drbo_douay().items() if k.startswith("Song.")}
SOURCES = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
PINS = (ROOT / "vendor" / "SOURCE_PINS.md").read_text(encoding="utf-8")

PSUBJ_NOT_FP = {"8.7#11": "curated:dederit_song"}

AUDIT_FIXES = {
    "7.1#18": "joints",
    "8.6#22": "jealousy",
    "2.15#1": "catch! (take)",
    "2.3#2": "apple tree",
    "1.6#11": "midday",
    "8.14#1": "flee!",
}


class CanticlePackTest(unittest.TestCase):
    def test_counts_and_catalog_totals(self):
        self.assertEqual("0.1.44-poc", SONG["meta"]["version"])
        self.assertEqual("Canticle of Canticles", SONG["meta"]["title"])
        self.assertEqual(8, len(SONG["chapters"]))
        self.assertEqual(116, len(SONG["verses"]))
        self.assertTrue(all(v["id"].startswith("Song.") for v in SONG["verses"]))
        ws = words(SONG)
        self.assertEqual(1844, len(ws))
        self.assertEqual(0, sum(w["glossId"].startswith("stub:") for w in ws))
        self.assertEqual(0, sum(w["phoneticPending"] for w in ws))
        self.assertEqual(0, len(SONG["meta"]["gaps"]))
        self.assertEqual("0.1.73-poc", CATALOG["version"])
        self.assertEqual(73, CATALOG["totals"]["books"])
        self.assertEqual(35809, CATALOG["totals"]["verses"])
        self.assertEqual(62667, CATALOG["totals"]["glosses"])
        self.assertEqual(612226, CATALOG["totals"]["glossHits"])
        self.assertEqual(594471, CATALOG["totals"]["glossCurated"])
        self.assertEqual(0, CATALOG["totals"]["glossStubs"])
        self.assertEqual(0, CATALOG["totals"]["phoneticPending"])
        self.assertTrue(CATALOG["scope"].endswith("Psalms, Proverbs, Ecclesiastes, Canticle of Canticles, Wisdom, Ecclesiasticus, Isaias, Jeremias, Lamentations, Baruch, Ezechiel, Daniel, Osee, Joel, Amos, Abdias, Jonas, Micheas, Nahum, Habacuc, Sophonias, Aggeus, Zacharias, Malachias, 1 Machabees, 2 Machabees, Matthew, Mark, Luke, John, Acts, Romans, 1 Corinthians, 2 Corinthians, Galatians, Ephesians, Philippians, Colossians, 1 Thessalonians, 2 Thessalonians, 1 Timothy, 2 Timothy, Titus, Philemon, Hebrews, James, 1 Peter, 2 Peter, 1 John, 2 John, 3 John, Jude and Revelation (POC)"))
        self.assertTrue(CATALOG["navOrder"].endswith("Psalms, Proverbs, Ecclesiastes, Canticle of Canticles, Wisdom, Ecclesiasticus, Isaias, Jeremias, Lamentations, Baruch, Ezechiel, Daniel, Osee, Joel, Amos, Abdias, Jonas, Micheas, Nahum, Habacuc, Sophonias, Aggeus, Zacharias, Malachias, 1 Machabees, 2 Machabees, Matthew, Mark, Luke, John, Acts, Romans, 1 Corinthians, 2 Corinthians, Galatians, Ephesians, Philippians, Colossians, 1 Thessalonians, 2 Thessalonians, 1 Timothy, 2 Timothy, Titus, Philemon, Hebrews, James, 1 Peter, 2 Peter, 1 John, 2 John, 3 John, Jude, Revelation)"))

    def test_source_pins_and_drbo_match(self):
        self.assertEqual(SCRIBA_SHA, hashlib.sha256(B.CANTICLE_SCRIBA_FINAL.read_bytes()).hexdigest())
        self.assertEqual(DRBO_SHA, B.DRBO_DOUAY_SHA256)
        self.assertIn(DRBO_SHA, SOURCES)
        self.assertIn(DRBO_SHA, PINS)
        self.assertEqual(116, len(DRBO))
        for v in SONG["verses"]:
            self.assertEqual(DRBO[v["id"]], v["english"]["text"], v["id"])
        by_id = {v["id"]: v["english"]["text"] for v in SONG["verses"]}
        for ref, bad, good in (
            ("Song.3.8", "war : every", "war: every"),
            ("Song.3.10", "purple : the", "purple: the"),
            ("Song.6.12", "Sulamitess : return", "Sulamitess: return"),
        ):
            self.assertIn(good, by_id[ref], ref)
            self.assertNotIn(bad, by_id[ref], ref)
            self.assertIn(f"| {ref.split('.', 1)[1]} | {bad} | {good} | 1 |", SOURCES)

    def test_no_future_perfects_and_conditional_perfect_subjunctive(self):
        for ref, gid in PSUBJ_NOT_FP.items():
            self.assertEqual(gid, TOKENS[ref]["glossId"], ref)
        for ref, w in TOKENS.items():
            g = GLOSSES[w["glossId"]]
            self.assertNotEqual("Future perfect.", g.get("note") or "", ref)
            self.assertNotIn("will have", g["primary"], ref)

    def test_hebrew_checks(self):
        song_heb = [gid for gid, g in GLOSSES.items() if g.get("source") == B.CANTICLE_HEBREW_SOURCE]
        self.assertEqual(2, len(song_heb))
        for ref, primary in (("8.6#21", "Sheol (realm of the dead)"), ("1.7#19", "dwelling (tabernacle)")):
            g = GLOSSES[TOKENS[ref]["glossId"]]
            self.assertEqual(primary, g["primary"], ref)
            self.assertTrue(g["note"].startswith("Latin is broader; Hebrew check:"), ref)
        notes = [ref for ref, w in TOKENS.items() if "Hebrew check:" in (GLOSSES[w["glossId"]].get("note") or "")]
        self.assertEqual(50, len(notes))
        self.assertEqual(1773, sum(g["source"].endswith("Hebrew check") for g in GLOSSES.values()))

    def test_gloss_audit_fixes_and_hygiene(self):
        for ref, primary in AUDIT_FIXES.items():
            self.assertEqual(primary, GLOSSES[TOKENS[ref]["glossId"]]["primary"], ref)
        for gid in {w["glossId"] for w in words(SONG)}:
            g = GLOSSES[gid]
            self.assertIn("senses", g, gid)
            if gid.endswith("_song"):
                for fld in ("primary", "definition", "note"):
                    val = g.get(fld) or ""
                    self.assertIsNone(user_notes.DRAFT_OR_AGENT_WORDS.search(val), (gid, fld, val))
                    self.assertNotIn("skin disease", val.lower(), (gid, fld))

    def test_earlier_books_keep_their_gloss_entries(self):
        for b in EARLIER:
            for w in words(b):
                self.assertNotIn("(Canticle of Canticles)", GLOSSES[w["glossId"]]["source"], w["glossId"])

    def test_proper_names(self):
        ids = {w["glossId"] for w in words(SONG)}
        self.assertEqual([], [gid for gid in ids if re.search(r"\([^()]*\(", GLOSSES[gid]["primary"] + " " + (GLOSSES[gid].get("note") or ""))])
        self.assertEqual([], [ref for ref, w in TOKENS.items() if w["la"][0].islower() and "proper name" in GLOSSES[w["glossId"]]["primary"]])
        cap = sorted({w["glossId"] for ref, w in TOKENS.items() if w["la"][0].islower() and GLOSSES[w["glossId"]]["primary"][:1].isupper() and not GLOSSES[w["glossId"]]["primary"].startswith("I")})
        self.assertEqual(["curated:infernus_song", "curated:o"], cap)


if __name__ == "__main__":
    unittest.main()
