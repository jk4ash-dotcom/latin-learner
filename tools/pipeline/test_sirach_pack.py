import gzip
import hashlib
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "pipeline"))
import build_genesis_pack as B
import user_notes

DATA = ROOT / "app" / "src" / "main" / "assets" / "data"
SCRIBA_SHA = "cd3c89e6e42cd1bd9c51fa9f3ea3826b5d398edf8c483cebc417e2fc483e5b73"
DRBO_SHA = "c9cc5294a4434b551e5f31e3442a3f5a0786c21c2a703592e94df2433930e2b9"


def load(rel: str):
    return json.loads(gzip.decompress((DATA / rel).read_bytes()))


def words(book):
    return [w for verse in book["verses"] for w in verse["words"]]


GLOSSES = load("glosses.json.gz")
EARLIER_BOOKS = ("Gen", "Exo", "Lev", "Num", "Deut", "Josh", "Judg", "Ruth", "1Sam", "2Sam", "1Kgs", "2Kgs", "1Chr", "2Chr", "Ezra", "Neh", "Tob", "Jdt", "Esth", "Job", "Ps", "Prov", "Eccl", "Song", "Wis")
EARLIER = [load(f"books/{osis}.json.gz") for osis in EARLIER_BOOKS]
SIR = load("books/Sir.json.gz")
CATALOG = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
TOKENS = {f"{v['chapter']}.{v['verse']}#{i}": w for v in SIR["verses"] for i, w in enumerate(v["words"])}
DRBO = {k: t for k, t in B.load_drbo_douay().items() if k.startswith("Sir.")}
SOURCES = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
PINS = (ROOT / "vendor" / "SOURCE_PINS.md").read_text(encoding="utf-8")
DRAFT = json.loads(B.SIRACH_SCRIBA_FINAL.read_text(encoding="utf-8"))
FP_EXEMPT_PSUBJ = set(DRAFT["fpExemptPsubjRefs"])


class SirachPackTest(unittest.TestCase):
    def test_pins_and_catalog_totals(self):
        self.assertEqual(SCRIBA_SHA, hashlib.sha256(B.SIRACH_SCRIBA_FINAL.read_bytes()).hexdigest())
        self.assertEqual(DRBO_SHA, hashlib.sha256(B.DRBO_DOUAY.read_bytes()).hexdigest())
        self.assertIn(DRBO_SHA, SOURCES)
        self.assertIn(DRBO_SHA, PINS)
        self.assertEqual("0.1.73-poc", CATALOG["version"])
        self.assertEqual("0.1.46-poc", SIR["meta"]["version"])
        self.assertTrue(CATALOG["scope"].endswith("Canticle of Canticles, Wisdom, Ecclesiasticus, Isaias, Jeremias, Lamentations, Baruch, Ezechiel, Daniel, Osee, Joel, Amos, Abdias, Jonas, Micheas, Nahum, Habacuc, Sophonias, Aggeus, Zacharias, Malachias, 1 Machabees, 2 Machabees, Matthew, Mark, Luke, John, Acts, Romans, 1 Corinthians, 2 Corinthians, Galatians, Ephesians, Philippians, Colossians, 1 Thessalonians, 2 Thessalonians, 1 Timothy, 2 Timothy, Titus, Philemon, Hebrews, James, 1 Peter, 2 Peter, 1 John, 2 John, 3 John, Jude and Revelation (POC)"))
        self.assertEqual(73, len(CATALOG["books"]))
        self.assertEqual(73, CATALOG["totals"]["books"])
        self.assertEqual(35809, CATALOG["totals"]["verses"])
        self.assertEqual(62667, len(GLOSSES))
        self.assertEqual(62667, CATALOG["totals"]["glosses"])
        self.assertEqual(0, CATALOG["totals"]["glossStubs"])
        self.assertEqual(0, CATALOG["totals"]["phoneticPending"])
        self.assertEqual(177, CATALOG["totals"]["englishGaps"])

    def test_sirach_structure_and_counts(self):
        self.assertEqual("Sir", SIR["meta"]["book"])
        self.assertEqual("Ecclesiasticus", SIR["meta"]["title"])
        self.assertEqual(51, len(SIR["chapters"]))
        self.assertEqual(1592, len(SIR["verses"]))
        ws = words(SIR)
        self.assertEqual(20752, len(ws))
        self.assertEqual(5608, len({w["lemmaId"] for w in ws}))
        self.assertEqual(0, sum(w["glossId"].startswith("stub:") for w in ws))
        self.assertEqual(0, sum(w["phoneticPending"] for w in ws))
        self.assertEqual(1, len(SIR["meta"]["gaps"]))

    def test_douay_matches_drbo_and_join(self):
        self.assertEqual(1591, len(DRBO))
        for v in SIR["verses"]:
            c, n = v["chapter"], v["verse"]
            if (c, n) == (29, 17):
                self.assertEqual("", v["english"]["text"])
                self.assertEqual("Sir.29.16", v["english"]["joinedWith"])
                continue
            sc, sn = B.SIRACH_DOUAY_SOURCE.get((c, n), (c, n))
            self.assertEqual(DRBO[f"Sir.{sc}.{sn}"], v["english"]["text"])

    def test_every_gloss_id_resolves_and_none_unused(self):
        used = {w["glossId"] for bk in EARLIER + [SIR, load("books/Isa.json.gz"), load("books/Jer.json.gz"), load("books/Lam.json.gz"), load("books/Bar.json.gz"), load("books/Ezek.json.gz"), load("books/Dan.json.gz")] + [load("books/Hos.json.gz")] + [load("books/Joel.json.gz")] + [load("books/Amos.json.gz")] + [load("books/Obad.json.gz")] + [load("books/Jonah.json.gz")] + [load("books/Mic.json.gz")] + [load("books/Nah.json.gz")] + [load("books/Hab.json.gz")] + [load("books/Zeph.json.gz")] + [load("books/Hag.json.gz")] + [load("books/Zech.json.gz")] + [load("books/Mal.json.gz")] + [load("books/1Macc.json.gz")] + [load("books/2Macc.json.gz")] + [load("books/Matt.json.gz")] + [load("books/Mark.json.gz")] + [load("books/Luke.json.gz")] + [load("books/John.json.gz")] + [load("books/Acts.json.gz")] + [load("books/Rom.json.gz")] + [load("books/1Cor.json.gz")] + [load("books/2Cor.json.gz")] + [load("books/Gal.json.gz")] + [load("books/Eph.json.gz")] + [load("books/Phil.json.gz")] + [load("books/Col.json.gz")] + [load("books/1Thess.json.gz")] + [load("books/2Thess.json.gz")] + [load("books/1Tim.json.gz")] + [load("books/2Tim.json.gz")] + [load("books/Titus.json.gz")] + [load("books/Phlm.json.gz")] + [load("books/Heb.json.gz")] + [load("books/Jas.json.gz")] + [load("books/1Pet.json.gz")] + [load("books/2Pet.json.gz")] + [load("books/1John.json.gz")] + [load("books/2John.json.gz")] + [load("books/3John.json.gz")] + [load("books/Jude.json.gz")] + [load("books/Rev.json.gz")] for w in words(bk)}
        self.assertEqual(set(), used - set(GLOSSES))
        self.assertEqual(set(), set(GLOSSES) - used)

    def test_greek_check_notes_and_sources(self):
        greek_applied = [g for g in GLOSSES.values() if g.get("source") == B.SIRACH_GREEK_SOURCE]
        self.assertEqual(29, len(greek_applied))
        self.assertTrue(all("Latin is broader; Greek check:" in (g.get("note") or "") for g in greek_applied))
        sir_greek_notes = [g for gid, g in GLOSSES.items() if gid.endswith("_sir") and "Greek check:" in (g.get("note") or "")]
        self.assertEqual(408, len(sir_greek_notes))
        total_greek_notes = [g for g in GLOSSES.values() if "Greek check:" in (g.get("note") or "")]
        self.assertEqual(2378, len(total_greek_notes))

    def test_future_perfect_and_agent_hygiene(self):
        fp_tokens = 0
        for ref, w in TOKENS.items():
            g = GLOSSES[w["glossId"]]
            note = g.get("note") or ""
            defn = g.get("definition") or ""
            if note == "Future perfect." or "fut. perf" in defn:
                self.assertNotIn(ref, FP_EXEMPT_PSUBJ)
                self.assertEqual("Future perfect.", note)
                self.assertIn("will have", g["primary"])
                self.assertNotIn("Greek check:", note)
                fp_tokens += 1
        self.assertEqual(96, fp_tokens)
        self.assertEqual(36, len(FP_EXEMPT_PSUBJ))
        for gid, g in GLOSSES.items():
            if not gid.endswith("_sir"):
                continue
            self.assertTrue(g.get("senses"))
            for fld in ("primary", "definition", "note"):
                val = g.get(fld) or ""
                self.assertIsNone(user_notes.DRAFT_OR_AGENT_WORDS.search(val), (gid, fld, val))
                self.assertNotIn("skin disease", val.lower(), (gid, fld, val))


if __name__ == "__main__":
    unittest.main()
