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
SCRIBA_SHA = "5c64a411a8ec533fe37ffbb80d5bf97b851f25720d31d377959a1e7ec802f223"
DRBO_SHA = "c9cc5294a4434b551e5f31e3442a3f5a0786c21c2a703592e94df2433930e2b9"


def load(rel: str):
    return json.loads(gzip.decompress((DATA / rel).read_bytes()))


def words(book):
    return [w for verse in book["verses"] for w in verse["words"]]


GLOSSES = load("glosses.json.gz")
EARLIER_BOOKS = ("Gen", "Exo", "Lev", "Num", "Deut", "Josh", "Judg", "Ruth", "1Sam", "2Sam", "1Kgs", "2Kgs", "1Chr", "2Chr", "Ezra", "Neh", "Tob", "Jdt", "Esth", "Job", "Ps", "Prov", "Eccl", "Song")
EARLIER = [load(f"books/{osis}.json.gz") for osis in EARLIER_BOOKS]
WIS = load("books/Wis.json.gz")
CATALOG = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
TOKENS = {f"{v['chapter']}.{v['verse']}#{i}": w for v in WIS["verses"] for i, w in enumerate(v["words"])}
DRBO = {k: t for k, t in B.load_drbo_douay().items() if k.startswith("Wis.")}
SOURCES = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
PINS = (ROOT / "vendor" / "SOURCE_PINS.md").read_text(encoding="utf-8")
ROWS = json.loads(B.WISDOM_SCRIBA_FINAL.read_text(encoding="utf-8"))["rows"]

PSUBJ_NOT_FP = {
    "2.2#11": "curated:fuerimus_wis",
    "4.17#8": "curated:cogitaverit_2chr",
    "4.17#14": "curated:munierit_wis",
    "9.18#14": "curated:didicerint_2_wis",
    "13.11#9": "curated:secuerit_wis",
}

GREEK_APPLIED = {
    "4.12#11": "worthlessness, triviality",
    "5.16#12": "care, concern",
    "6.17#15": "thought, purpose",
    "7.16#11": "understanding, practical wisdom",
    "7.17#15": "workings, activities",
    "8.4#3": "knowledge, understanding",
    "8.18#19": "understanding, practical wisdom",
    "8.21#16": "understanding, practical wisdom",
    "10.5#19": "tender affection, compassion",
    "11.22#8": "might, dominion",
    "15.3#10": "might, power",
    "17.7#7": "understanding, practical wisdom",
    "18.9#7": "divinity, divine nature",
}


class WisdomPackTest(unittest.TestCase):
    def test_counts_and_catalog_totals(self):
        self.assertEqual("0.1.45-poc", WIS["meta"]["version"])
        self.assertEqual("Wisdom", WIS["meta"]["title"])
        self.assertEqual(19, len(WIS["chapters"]))
        self.assertEqual(439, len(WIS["verses"]))
        self.assertTrue(all(v["id"].startswith("Wis.") for v in WIS["verses"]))
        ws = words(WIS)
        self.assertEqual(7285, len(ws))
        self.assertEqual(2832, len({w["lemmaId"] for w in ws}))
        self.assertEqual(0, sum(w["glossId"].startswith("stub:") for w in ws))
        self.assertEqual(0, sum(w["phoneticPending"] for w in ws))
        self.assertEqual(0, len(WIS["meta"]["gaps"]))
        self.assertEqual("0.1.73-poc", CATALOG["version"])
        self.assertEqual(73, CATALOG["totals"]["books"])
        self.assertEqual(35809, CATALOG["totals"]["verses"])
        self.assertEqual(62667, CATALOG["totals"]["glosses"])
        self.assertEqual(612226, CATALOG["totals"]["glossHits"])
        self.assertEqual(594471, CATALOG["totals"]["glossCurated"])
        self.assertEqual(0, CATALOG["totals"]["glossStubs"])
        self.assertEqual(0, CATALOG["totals"]["phoneticPending"])
        self.assertEqual("Rev", CATALOG["books"][-1]["osis"])
        self.assertTrue(CATALOG["scope"].endswith("Canticle of Canticles, Wisdom, Ecclesiasticus, Isaias, Jeremias, Lamentations, Baruch, Ezechiel, Daniel, Osee, Joel, Amos, Abdias, Jonas, Micheas, Nahum, Habacuc, Sophonias, Aggeus, Zacharias, Malachias, 1 Machabees, 2 Machabees, Matthew, Mark, Luke, John, Acts, Romans, 1 Corinthians, 2 Corinthians, Galatians, Ephesians, Philippians, Colossians, 1 Thessalonians, 2 Thessalonians, 1 Timothy, 2 Timothy, Titus, Philemon, Hebrews, James, 1 Peter, 2 Peter, 1 John, 2 John, 3 John, Jude and Revelation (POC)"))
        self.assertTrue(CATALOG["navOrder"].endswith("Canticle of Canticles, Wisdom, Ecclesiasticus, Isaias, Jeremias, Lamentations, Baruch, Ezechiel, Daniel, Osee, Joel, Amos, Abdias, Jonas, Micheas, Nahum, Habacuc, Sophonias, Aggeus, Zacharias, Malachias, 1 Machabees, 2 Machabees, Matthew, Mark, Luke, John, Acts, Romans, 1 Corinthians, 2 Corinthians, Galatians, Ephesians, Philippians, Colossians, 1 Thessalonians, 2 Thessalonians, 1 Timothy, 2 Timothy, Titus, Philemon, Hebrews, James, 1 Peter, 2 Peter, 1 John, 2 John, 3 John, Jude, Revelation)"))
        gradle = (ROOT / "app" / "build.gradle.kts").read_text(encoding="utf-8")
        self.assertIn("versionCode = 74", gradle)
        self.assertIn('versionName = "0.1.73-poc"', gradle)

    def test_source_pins_and_drbo_match(self):
        self.assertEqual(SCRIBA_SHA, hashlib.sha256(B.WISDOM_SCRIBA_FINAL.read_bytes()).hexdigest())
        self.assertEqual(SCRIBA_SHA, B.WISDOM_SCRIBA_SHA256)
        self.assertEqual(DRBO_SHA, B.DRBO_DOUAY_SHA256)
        self.assertIn(DRBO_SHA, SOURCES)
        self.assertIn(DRBO_SHA, PINS)
        self.assertEqual(439, len(DRBO))
        for v in WIS["verses"]:
            self.assertEqual(DRBO[v["id"]], v["english"]["text"], v["id"])

    def test_scriba_rows_and_reuse(self):
        self.assertEqual(2916, len(ROWS))
        self.assertEqual(1834, sum(r["section"] == "wis_reused" for r in ROWS))
        self.assertEqual(1082, sum(r["section"] != "wis_reused" for r in ROWS))
        for r in ROWS:
            if r["section"] != "wis_reused":
                continue
            for ref in r["tokenRefs"].split():
                self.assertEqual(r["glossKey"], TOKENS[ref]["glossId"], ref)
        own = {r["glossKey"] for r in ROWS if r["section"] != "wis_reused"}
        self.assertEqual(1082, len(own))
        self.assertTrue(all(gid in GLOSSES for gid in own))
        self.assertEqual(own, {gid for gid in GLOSSES if "(Wisdom)" in GLOSSES[gid]["source"]})

    def test_future_perfects_and_perfect_subjunctive_exemptions(self):
        fp = [ref for ref, w in TOKENS.items() if GLOSSES[w["glossId"]].get("note") == "Future perfect."]
        self.assertEqual(18, len(fp))
        self.assertEqual(16, len({TOKENS[ref]["glossId"] for ref in fp}))
        for ref in fp:
            self.assertIn("will have", GLOSSES[TOKENS[ref]["glossId"]]["primary"], ref)
        for ref, gid in PSUBJ_NOT_FP.items():
            self.assertEqual(gid, TOKENS[ref]["glossId"], ref)
            self.assertNotEqual("Future perfect.", GLOSSES[gid].get("note") or "", ref)
            self.assertNotIn("will have", GLOSSES[gid]["primary"], ref)
        for r in ROWS:
            if "fut. perf" in (r["parse"] or "") and r["note"] == "Future perfect.":
                for ref in r["tokenRefs"].split():
                    self.assertIn("will have", GLOSSES[TOKENS[ref]["glossId"]]["primary"], ref)

    def test_greek_checks(self):
        applied = [gid for gid, g in GLOSSES.items() if g.get("source") == B.WISDOM_GREEK_SOURCE]
        self.assertEqual(13, len(applied))
        for ref, primary in GREEK_APPLIED.items():
            g = GLOSSES[TOKENS[ref]["glossId"]]
            self.assertEqual(primary, g["primary"], ref)
            self.assertEqual(B.WISDOM_GREEK_SOURCE, g["source"], ref)
            self.assertTrue(g["note"].startswith("Latin is broader; Greek check:"), ref)
        ids = {w["glossId"] for w in words(WIS)}
        self.assertEqual(108, len([gid for gid in ids if "Greek check:" in (GLOSSES[gid].get("note") or "")]))
        self.assertEqual(110, sum("Greek check:" in (GLOSSES[w["glossId"]].get("note") or "") for w in TOKENS.values()))
        self.assertEqual(1058, sum("Greek check" in g["source"] for g in GLOSSES.values()))
        self.assertEqual(2378, sum("Greek check:" in (g.get("note") or "") for g in GLOSSES.values()))

    def test_gloss_hygiene(self):
        for gid in {w["glossId"] for w in words(WIS)}:
            g = GLOSSES[gid]
            self.assertIn("senses", g, gid)
            if "(Wisdom)" in g["source"]:
                for fld in ("primary", "definition", "note"):
                    val = g.get(fld) or ""
                    self.assertIsNone(user_notes.DRAFT_OR_AGENT_WORDS.search(val), (gid, fld, val))
                    self.assertNotIn("skin disease", val.lower(), (gid, fld))
        self.assertEqual([], [w["la"] for w in words(WIS) if "lepr" in w["la"].lower()])

    def test_earlier_books_keep_their_gloss_entries(self):
        for b in EARLIER:
            for w in words(b):
                self.assertNotIn("(Wisdom)", GLOSSES[w["glossId"]]["source"], w["glossId"])

    def test_proper_names(self):
        ids = {w["glossId"] for w in words(WIS)}
        self.assertEqual([], [gid for gid in ids if re.search(r"\([^()]*\(", GLOSSES[gid]["primary"] + " " + (GLOSSES[gid].get("note") or ""))])
        self.assertEqual([], [ref for ref, w in TOKENS.items() if w["la"][0].islower() and "proper name" in GLOSSES[w["glossId"]]["primary"]])
        cap = sorted({w["glossId"] for ref, w in TOKENS.items() if w["la"][0].islower() and GLOSSES[w["glossId"]]["primary"][:1].isupper() and not GLOSSES[w["glossId"]]["primary"].startswith("I")})
        self.assertEqual(["curated:deum_3_wis", "curated:deum_num", "curated:deus_num", "curated:o"], cap)


if __name__ == "__main__":
    unittest.main()
