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
SCRIBA_SHA = "09c53eec28d3581170fdb5a10ab1fac7d887330b81740cbb5409a15cc9d72dba"
DRBO_SHA = "c9cc5294a4434b551e5f31e3442a3f5a0786c21c2a703592e94df2433930e2b9"


def load(rel: str):
    return json.loads(gzip.decompress((DATA / rel).read_bytes()))


def words(book):
    return [w for verse in book["verses"] for w in verse["words"]]


GLOSSES = load("glosses.json.gz")
EARLIER_BOOKS = ("Gen", "Exo", "Lev", "Num", "Deut", "Josh", "Judg", "Ruth", "1Sam", "2Sam", "1Kgs", "2Kgs", "1Chr", "2Chr", "Ezra", "Neh", "Tob", "Jdt", "Esth", "Job", "Ps")
EARLIER = [load(f"books/{osis}.json.gz") for osis in EARLIER_BOOKS]
PROV = load("books/Prov.json.gz")
CATALOG = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
TOKENS = {f"{v['chapter']}.{v['verse']}#{i}": w for v in PROV["verses"] for i, w in enumerate(v["words"])}
VERSES = {f"{v['chapter']}.{v['verse']}": v for v in PROV["verses"]}
DRBO = {k: t for k, t in B.load_drbo_douay().items() if k.startswith("Prov.")}
SOURCES = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
PINS = (ROOT / "vendor" / "SOURCE_PINS.md").read_text(encoding="utf-8")

FP_EXEMPT_PSUBJ = {
    "25.17#9": "curated:oderit_prov",
    "25.6#10": "curated:steteris_prov",
    "26.25#5": "curated:credideris_prov",
    "27.10#7": "curated:dimiseris_prov",
    "3.30#10": "curated:fecerit",
    "30.8#12": "curated:dederis_prov",
    "31.3#1": "curated:dederis_prov",
    "6.4#1": "curated:dederis_prov",
    "8.23#9": "curated:fieret_1chr",
    "9.8#4": "curated:oderit_prov"
}

AUDIT_FIXES = {
    "curated:cardine_prov": "hinge",
    "curated:regulus_prov": "basilisk (little snake)",
    "curated:clamosa_prov": "clamorous (noisy)",
    "curated:lactes_prov": "you may entice (deceive)",
    "curated:tibias_prov": "legs (shins)",
    "curated:plantae_prov": "soles (of the feet)",
    "curated:insipientium_prov": "of fools (the foolish)",
    "curated:lectis_prov": "beds (settings)",
    "curated:inspector_prov": "beholder (observer)",
    "curated:laetificabitur_prov": "will be made glad (rejoiced)",
    "curated:roborantur_prov": "they are strengthened",
}


class ProverbsPackTest(unittest.TestCase):
    def test_counts_and_catalog_totals(self):
        self.assertEqual("0.1.42-poc", PROV["meta"]["version"])
        self.assertEqual("Proverbs", PROV["meta"]["title"])
        self.assertEqual(31, len(PROV["chapters"]))
        self.assertEqual(915, len(PROV["verses"]))
        ws = words(PROV)
        self.assertEqual(10197, len(ws))
        self.assertEqual(0, sum(w["glossId"].startswith("stub:") for w in ws))
        self.assertEqual(0, sum(w["phoneticPending"] for w in ws))
        self.assertEqual(0, len(PROV["meta"]["gaps"]))
        self.assertEqual("0.1.73-poc", CATALOG["version"])
        self.assertEqual(73, CATALOG["totals"]["books"])
        self.assertEqual(35809, CATALOG["totals"]["verses"])
        self.assertEqual(62667, CATALOG["totals"]["glosses"])
        self.assertEqual(612226, CATALOG["totals"]["glossHits"])
        self.assertEqual(594471, CATALOG["totals"]["glossCurated"])
        self.assertEqual(0, CATALOG["totals"]["glossStubs"])
        self.assertEqual(0, CATALOG["totals"]["phoneticPending"])
        self.assertIn("Esther, Job, Psalms, Proverbs, Ecclesiastes, Canticle of Canticles, Wisdom, Ecclesiasticus, Isaias, Jeremias, Lamentations, Baruch, Ezechiel, Daniel, Osee, Joel, Amos, Abdias, Jonas, Micheas, Nahum, Habacuc, Sophonias, Aggeus, Zacharias, Malachias, 1 Machabees, 2 Machabees, Matthew, Mark, Luke, John, Acts, Romans, 1 Corinthians, 2 Corinthians, Galatians, Ephesians, Philippians, Colossians, 1 Thessalonians, 2 Thessalonians, 1 Timothy, 2 Timothy, Titus, Philemon, Hebrews, James, 1 Peter, 2 Peter, 1 John, 2 John, 3 John, Jude, Revelation)", CATALOG["navOrder"])

    def test_source_pins_and_drbo_match(self):
        self.assertEqual(SCRIBA_SHA, hashlib.sha256(B.PROVERBS_SCRIBA_FINAL.read_bytes()).hexdigest())
        self.assertEqual(DRBO_SHA, B.DRBO_DOUAY_SHA256)
        self.assertIn(DRBO_SHA, SOURCES)
        self.assertIn(DRBO_SHA, PINS)
        self.assertEqual(915, len(DRBO))
        for v in PROV["verses"]:
            got = B.douay_tokens(v["english"]["text"])
            want = B.douay_tokens(DRBO[v["id"]])
            self.assertEqual(want, got, v["id"])

    def test_future_perfects_and_prohibitives(self):
        for ref, w in TOKENS.items():
            gid = w["glossId"]
            g = GLOSSES[gid]
            df = g.get("definition") or ""
            nt = g.get("note") or ""
            if ref in FP_EXEMPT_PSUBJ:
                self.assertEqual(FP_EXEMPT_PSUBJ[ref], gid, ref)
                self.assertNotEqual("Future perfect.", nt, ref)
            elif "fut. perf" in df or nt == "Future perfect.":
                self.assertIn("will have", g["primary"], (ref, gid))
                self.assertEqual("Future perfect.", nt, (ref, gid))

    def test_hebrew_checks_and_chesed_ruling(self):
        prov_heb = [gid for gid, g in GLOSSES.items() if g.get("source") == B.PROVERBS_HEBREW_SOURCE]
        self.assertEqual(27, len(prov_heb))
        self.assertEqual("Sheol (realm of the dead)", GLOSSES[TOKENS["1.12#3"]["glossId"]]["primary"])
        self.assertEqual("Abaddon (destruction)", GLOSSES[TOKENS["15.11#2"]["glossId"]]["primary"])
        self.assertEqual("Rephaim (shades of the dead)", GLOSSES[TOKENS["9.18#5"]["glossId"]]["primary"])
        self.assertEqual("kinsman-redeemer (go'el)", GLOSSES[TOKENS["23.11#0"]["glossId"]]["primary"])
        for ref in ("3.3#0", "14.22#4", "16.6#0", "20.28#0", "21.21#4"):
            g = GLOSSES[TOKENS[ref]["glossId"]]
            self.assertEqual("mercy", g["primary"], ref)
            self.assertIn("Hebrew check:", g["note"], ref)
        g830 = GLOSSES[TOKENS["8.30#4"]["glossId"]]
        self.assertIn("Hebrew check:", g830["note"])

    def test_gloss_audit_fixes_and_hygiene(self):
        for gid, primary in AUDIT_FIXES.items():
            self.assertEqual(primary, GLOSSES[gid]["primary"], gid)
        ids = {w["glossId"] for w in words(PROV)}
        for gid in ids:
            if gid.endswith("_prov"):
                g = GLOSSES[gid]
                for fld in ("primary", "definition", "note"):
                    val = g.get(fld) or ""
                    self.assertIsNone(user_notes.DRAFT_OR_AGENT_WORDS.search(val), (gid, fld, val))
                    self.assertNotIn("skin disease", val.lower(), (gid, fld))

    def test_earlier_books_keep_their_gloss_entries(self):
        for b in EARLIER:
            for w in words(b):
                self.assertNotIn("(Proverbs)", GLOSSES[w["glossId"]]["source"], w["glossId"])

    def test_proper_names_and_no_lowercase_proper_names(self):
        ids = {w["glossId"] for w in words(PROV)}
        self.assertEqual([], [gid for gid in ids if re.search(r"\([^()]*\(", GLOSSES[gid]["primary"] + " " + (GLOSSES[gid].get("note") or ""))])
        self.assertEqual([], [ref for ref, w in TOKENS.items() if w["la"][0].islower() and "proper name" in GLOSSES[w["glossId"]]["primary"]])
        cap = sorted({w["glossId"] for ref, w in TOKENS.items() if w["la"][0].islower() and GLOSSES[w["glossId"]]["primary"][:1].isupper() and not GLOSSES[w["glossId"]]["primary"].startswith("I")})
        self.assertEqual(["curated:gigantes_prov", "curated:inferno_prov", "curated:infernus_prov", "curated:inferos_2_prov", "curated:inferos_prov", "curated:o", "curated:perditio_2_prov", "curated:perditio_prov"], cap)


if __name__ == "__main__":
    unittest.main()
