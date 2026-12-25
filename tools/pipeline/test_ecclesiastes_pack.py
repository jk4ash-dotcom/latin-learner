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
SCRIBA_SHA = "7b822be48403624ea96a40f718db228d480c1cb3ea0a26e73459ebf34497b8cc"
DRBO_SHA = "c9cc5294a4434b551e5f31e3442a3f5a0786c21c2a703592e94df2433930e2b9"


def load(rel: str):
    return json.loads(gzip.decompress((DATA / rel).read_bytes()))


def words(book):
    return [w for verse in book["verses"] for w in verse["words"]]


GLOSSES = load("glosses.json.gz")
EARLIER_BOOKS = ("Gen", "Exo", "Lev", "Num", "Deut", "Josh", "Judg", "Ruth", "1Sam", "2Sam", "1Kgs", "2Kgs", "1Chr", "2Chr", "Ezra", "Neh", "Tob", "Jdt", "Esth", "Job", "Ps", "Prov")
EARLIER = [load(f"books/{osis}.json.gz") for osis in EARLIER_BOOKS]
ECCL = load("books/Eccl.json.gz")
CATALOG = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
TOKENS = {f"{v['chapter']}.{v['verse']}#{i}": w for v in ECCL["verses"] for i, w in enumerate(v["words"])}
DRBO = {k: t for k, t in B.load_drbo_douay().items() if k.startswith("Eccl.")}
SOURCES = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
PINS = (ROOT / "vendor" / "SOURCE_PINS.md").read_text(encoding="utf-8")

FP_EXEMPT_PSUBJ = {
    "5.5#1": "curated:dederis_eccl",
    "7.14#9": "curated:despexerit_eccl",
    "7.30#4": "curated:fecerit",
    "7.30#12": "curated:miscuerit_eccl",
    "8.14#15": "curated:egerint_eccl",
    "10.4#10": "curated:demiseris_eccl",
    "10.14#8": "curated:fuerit_eccl",
    "10.20#12": "curated:maledixeris_eccl",
}

AUDIT_FIXES = {
    "1.1#2": "of the son",
    "1.15#4": "of fools",
    "5.12#13": "of its owner (master)",
    "7.4#7": "countenance (face)",
    "8.13#16": "of the LORD (YHWH)",
}


class EcclesiastesPackTest(unittest.TestCase):
    def test_counts_and_catalog_totals(self):
        self.assertEqual("0.1.43-poc", ECCL["meta"]["version"])
        self.assertEqual("Ecclesiastes", ECCL["meta"]["title"])
        self.assertEqual(12, len(ECCL["chapters"]))
        self.assertEqual(222, len(ECCL["verses"]))
        ws = words(ECCL)
        self.assertEqual(3823, len(ws))
        self.assertEqual(0, sum(w["glossId"].startswith("stub:") for w in ws))
        self.assertEqual(0, sum(w["phoneticPending"] for w in ws))
        self.assertEqual(0, len(ECCL["meta"]["gaps"]))
        self.assertEqual("0.1.73-poc", CATALOG["version"])
        self.assertEqual(73, CATALOG["totals"]["books"])
        self.assertEqual(35809, CATALOG["totals"]["verses"])
        self.assertEqual(62585, CATALOG["totals"]["glosses"])
        self.assertEqual(612226, CATALOG["totals"]["glossHits"])
        self.assertEqual(594471, CATALOG["totals"]["glossCurated"])
        self.assertEqual(0, CATALOG["totals"]["glossStubs"])
        self.assertEqual(0, CATALOG["totals"]["phoneticPending"])
        self.assertIn("Ecclesiastes", CATALOG["scope"])
        self.assertIn("Esther, Job, Psalms, Proverbs, Ecclesiastes, Canticle of Canticles, Wisdom, Ecclesiasticus, Isaias, Jeremias, Lamentations, Baruch, Ezechiel, Daniel, Osee, Joel, Amos, Abdias, Jonas, Micheas, Nahum, Habacuc, Sophonias, Aggeus, Zacharias, Malachias, 1 Machabees, 2 Machabees, Matthew, Mark, Luke, John, Acts, Romans, 1 Corinthians, 2 Corinthians, Galatians, Ephesians, Philippians, Colossians, 1 Thessalonians, 2 Thessalonians, 1 Timothy, 2 Timothy, Titus, Philemon, Hebrews, James, 1 Peter, 2 Peter, 1 John, 2 John, 3 John, Jude, Revelation)", CATALOG["navOrder"])

    def test_source_pins_and_drbo_match(self):
        self.assertEqual(SCRIBA_SHA, hashlib.sha256(B.ECCLESIASTES_SCRIBA_FINAL.read_bytes()).hexdigest())
        self.assertEqual(DRBO_SHA, B.DRBO_DOUAY_SHA256)
        self.assertIn(DRBO_SHA, SOURCES)
        self.assertIn(DRBO_SHA, PINS)
        self.assertEqual(222, len(DRBO))
        for v in ECCL["verses"]:
            self.assertEqual(DRBO[v["id"]], v["english"]["text"], v["id"])
        by_id = {v["id"]: v["english"]["text"] for v in ECCL["verses"]}
        self.assertIn("defence: but", by_id["Eccl.7.13"])
        self.assertNotIn("defence : but", by_id["Eccl.7.13"])
        self.assertIn("| 7.13 | defence : but | defence: but | 1 |", SOURCES)

    def test_future_perfects_and_perfect_subjunctives(self):
        fp = 0
        for ref, w in TOKENS.items():
            g = GLOSSES[w["glossId"]]
            df = g.get("definition") or ""
            nt = g.get("note") or ""
            if ref in FP_EXEMPT_PSUBJ:
                self.assertEqual(FP_EXEMPT_PSUBJ[ref], w["glossId"], ref)
                self.assertNotEqual("Future perfect.", nt, ref)
                self.assertNotIn("will have", g["primary"], ref)
            elif "fut. perf" in df or nt == "Future perfect.":
                fp += 1
                self.assertIn("will have", g["primary"], (ref, w["glossId"]))
                self.assertEqual("Future perfect.", nt, (ref, w["glossId"]))
        self.assertEqual(25, fp)

    def test_hebrew_checks(self):
        eccl_heb = [gid for gid, g in GLOSSES.items() if g.get("source") == B.ECCLESIASTES_HEBREW_SOURCE]
        self.assertEqual(1, len(eccl_heb))
        g = GLOSSES[TOKENS["9.10#18"]["glossId"]]
        self.assertEqual("Sheol (realm of the dead)", g["primary"])
        self.assertTrue(g["note"].startswith("Latin is broader; Hebrew check:"))
        g93 = GLOSSES[TOKENS["9.3#29"]["glossId"]]
        self.assertEqual("the dead", g93["primary"])
        self.assertIn("Hebrew check:", g93["note"])
        notes = [ref for ref, w in TOKENS.items() if "Hebrew check:" in (GLOSSES[w["glossId"]].get("note") or "")]
        self.assertEqual(40, len(notes))

    def test_gloss_audit_fixes_and_hygiene(self):
        for ref, primary in AUDIT_FIXES.items():
            self.assertEqual(primary, GLOSSES[TOKENS[ref]["glossId"]]["primary"], ref)
        for gid in {w["glossId"] for w in words(ECCL)}:
            g = GLOSSES[gid]
            self.assertIn("senses", g, gid)
            if gid.endswith("_eccl"):
                for fld in ("primary", "definition", "note"):
                    val = g.get(fld) or ""
                    self.assertIsNone(user_notes.DRAFT_OR_AGENT_WORDS.search(val), (gid, fld, val))
                    self.assertNotIn("skin disease", val.lower(), (gid, fld))

    def test_earlier_books_keep_their_gloss_entries(self):
        for b in EARLIER:
            for w in words(b):
                self.assertNotIn("(Ecclesiastes)", GLOSSES[w["glossId"]]["source"], w["glossId"])

    def test_proper_names(self):
        ids = {w["glossId"] for w in words(ECCL)}
        self.assertEqual([], [gid for gid in ids if re.search(r"\([^()]*\(", GLOSSES[gid]["primary"] + " " + (GLOSSES[gid].get("note") or ""))])
        self.assertEqual([], [ref for ref, w in TOKENS.items() if w["la"][0].islower() and "proper name" in GLOSSES[w["glossId"]]["primary"]])
        cap = sorted({w["glossId"] for ref, w in TOKENS.items() if w["la"][0].islower() and GLOSSES[w["glossId"]]["primary"][:1].isupper() and not GLOSSES[w["glossId"]]["primary"].startswith("I")})
        self.assertEqual(["curated:inferos_2_eccl"], cap)


if __name__ == "__main__":
    unittest.main()
