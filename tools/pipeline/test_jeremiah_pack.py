import csv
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
FP_EXEMPT_PSUBJ = {
    "2.23#16", "2.35#22", "3.6#12", "7.10#21", "9.12#18", "13.23#15",
    "19.4#2", "19.4#6", "22.9#4", "22.9#10", "22.9#14", "29.19#3",
    "29.23#3", "32.43#16", "44.23#2", "44.23#5", "44.23#9", "44.23#23",
    "47.7#4", "47.7#14",
}
SCRIBA_SHA = "a5763939346239c561bbe37c77b01c40b753538f422faf4f68dda5795fd33f42"
REUSE_SHA = "3393ff39401154f6311b6693bc995f4f8b0b2af138b4f87f8dd383ec4e1592b8"
DRBO_SHA = "c9cc5294a4434b551e5f31e3442a3f5a0786c21c2a703592e94df2433930e2b9"


def load_gz(rel):
    return json.loads(gzip.decompress((DATA / rel).read_bytes()))


CATALOG = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
GLOSSES = load_gz("glosses.json.gz")
JER = load_gz("books/Jer.json.gz")
EARLIER = [load_gz(f"books/{b['osis']}.json.gz") for b in CATALOG["books"] if b["osis"] not in ("Jer", "Lam", "Bar", "Ezek", "Dan", "Hos", "Joel", "Amos", "Obad", "Jonah", "Mic", "Nah", "Hab", "Zeph", "Hag", "Zech", "Mal", "1Macc", "2Macc", "Matt", "Mark", "Luke", "John", "Acts", "Rom", "1Cor", "2Cor", "Gal", "Eph", "Phil", "Col", "1Thess", "2Thess", "1Tim", "2Tim", "Titus", "Phlm", "Heb", "Jas", "1Pet", "2Pet", "1John", "2John", "3John", "Jude", "Rev")]
DRBO = B.load_drbo_douay()
TOKENS = {f"{v['chapter']}.{v['verse']}#{i}": w for v in JER["verses"] for i, w in enumerate(v["words"])}


def words(pack):
    return [w for v in pack["verses"] for w in v["words"]]


class JeremiahPackTest(unittest.TestCase):
    def test_catalog_and_book_metadata(self):
        self.assertEqual("0.1.73-poc", CATALOG["version"])
        self.assertEqual(73, CATALOG["totals"]["books"])
        self.assertEqual(35809, CATALOG["totals"]["verses"])
        self.assertEqual(62667, CATALOG["totals"]["glosses"])
        self.assertEqual(612226, CATALOG["totals"]["glossHits"])
        self.assertEqual(594471, CATALOG["totals"]["glossCurated"])
        self.assertEqual(0, CATALOG["totals"]["glossStubs"])
        self.assertEqual(0, CATALOG["totals"]["phoneticPending"])
        self.assertEqual(177, CATALOG["totals"]["englishGaps"])
        self.assertEqual("Rev", CATALOG["books"][-1]["osis"])
        self.assertEqual("Acts", CATALOG["books"][-23]["osis"])
        self.assertTrue(CATALOG["scope"].endswith("Wisdom, Ecclesiasticus, Isaias, Jeremias, Lamentations, Baruch, Ezechiel, Daniel, Osee, Joel, Amos, Abdias, Jonas, Micheas, Nahum, Habacuc, Sophonias, Aggeus, Zacharias, Malachias, 1 Machabees, 2 Machabees, Matthew, Mark, Luke, John, Acts, Romans, 1 Corinthians, 2 Corinthians, Galatians, Ephesians, Philippians, Colossians, 1 Thessalonians, 2 Thessalonians, 1 Timothy, 2 Timothy, Titus, Philemon, Hebrews, James, 1 Peter, 2 Peter, 1 John, 2 John, 3 John, Jude and Revelation (POC)"))
        self.assertTrue(CATALOG["navOrder"].endswith("Wisdom, Ecclesiasticus, Isaias, Jeremias, Lamentations, Baruch, Ezechiel, Daniel, Osee, Joel, Amos, Abdias, Jonas, Micheas, Nahum, Habacuc, Sophonias, Aggeus, Zacharias, Malachias, 1 Machabees, 2 Machabees, Matthew, Mark, Luke, John, Acts, Romans, 1 Corinthians, 2 Corinthians, Galatians, Ephesians, Philippians, Colossians, 1 Thessalonians, 2 Thessalonians, 1 Timothy, 2 Timothy, Titus, Philemon, Hebrews, James, 1 Peter, 2 Peter, 1 John, 2 John, 3 John, Jude, Revelation)"))
        self.assertEqual("0.1.48-poc", JER["meta"]["version"])
        self.assertEqual("Jer", JER["meta"]["book"])
        self.assertEqual("Jeremias", JER["meta"]["title"])
        self.assertEqual("Prophetic books", JER["meta"]["division"])
        isa = load_gz("books/Isa.json.gz")
        self.assertEqual("0.1.47-poc", isa["meta"]["version"])
        gradle = (ROOT / "app" / "build.gradle.kts").read_text(encoding="utf-8")
        self.assertIn("versionCode = 74", gradle)
        self.assertIn('versionName = "0.1.73-poc"', gradle)

    def test_counts_and_zero_stubs_or_pending_phonetics(self):
        self.assertEqual(52, len(JER["chapters"]))
        self.assertEqual(1363, len(JER["verses"]))
        ws = words(JER)
        self.assertEqual(29585, len(ws))
        self.assertEqual(5468, len({w["lemmaId"] for w in ws}))
        self.assertEqual(0, sum(w["glossId"].startswith("stub:") for w in ws))
        self.assertEqual(0, sum(w["phoneticPending"] for w in ws))
        self.assertEqual([], JER["meta"]["gaps"])
        report = json.loads((ROOT / "reports" / "pack_jer.json").read_text(encoding="utf-8"))
        self.assertEqual((52, 1363, 29585, 5468, 5529, 4371, 1158, 0, 0, 0), tuple(report[k] for k in (
            "chapters", "verses", "tokens", "distinctForms", "scribaRows", "scribaRowsOnEarlierIds",
            "newGlossEntries", "glossStubTokens", "phoneticPending", "metaGaps")))

    def test_source_pins(self):
        self.assertEqual(SCRIBA_SHA, hashlib.sha256(B.JEREMIAH_SCRIBA_FINAL.read_bytes()).hexdigest())
        reuse = B.JEREMIAH_KEY_REUSE.read_bytes()
        self.assertEqual(REUSE_SHA, hashlib.sha256(reuse).hexdigest())
        self.assertNotIn(b"\r", reuse)
        rows = list(csv.DictReader(reuse.decode("utf-8").splitlines()))
        self.assertEqual(126, len(rows))
        self.assertEqual({"False"}, {r["same wording"] for r in rows})
        self.assertEqual(DRBO_SHA, hashlib.sha256(B.DRBO_DOUAY.read_bytes()).hexdigest())
        self.assertIn(DRBO_SHA, (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8"))
        self.assertIn(DRBO_SHA, (ROOT / "vendor" / "SOURCE_PINS.md").read_text(encoding="utf-8"))

    def test_douay_matches_drbo_exactly_through_the_source_table(self):
        self.assertEqual(1363, sum(k.startswith("Jer.") for k in DRBO))
        self.assertEqual({
            (21, 13): (21, 14), (21, 14): (21, 15), (31, 32): (31, 33), (31, 33): (31, 35),
            (31, 34): (31, 36), (31, 35): (31, 37), (31, 36): (31, 38), (31, 37): (31, 39),
            (31, 38): (31, 40), (31, 39): (31, 41), (31, 40): (31, 42),
        }, B.JEREMIAH_DOUAY_SOURCE)
        self.assertEqual({}, B.DRBO_RESTORES["Jer"])
        self.assertEqual((196, 230), (len(B.JEREMIAH_DOUAY_FIXES), sum(len(f) for f in B.JEREMIAH_DOUAY_FIXES.values())))
        for v in JER["verses"]:
            c, n = v["chapter"], v["verse"]
            self.assertEqual(DRBO[v["id"]], v["english"]["text"], (c, n))
            src = B.JEREMIAH_DOUAY_SOURCE.get((c, n), (c, n))
            label = "Douay-Rheims Challoner (eng-dra)" if src == (c, n) else f"Douay-Rheims Challoner (eng-dra Jer.{src[0]}.{src[1]})"
            self.assertEqual(label, v["english"]["source"], (c, n))

    def test_every_gloss_id_resolves_and_none_unused(self):
        used = {w["glossId"] for bk in EARLIER + [JER, load_gz("books/Lam.json.gz"), load_gz("books/Bar.json.gz"), load_gz("books/Ezek.json.gz"), load_gz("books/Dan.json.gz")] + [load_gz("books/Hos.json.gz")] + [load_gz("books/Joel.json.gz")] + [load_gz("books/Amos.json.gz")] + [load_gz("books/Obad.json.gz")] + [load_gz("books/Jonah.json.gz")] + [load_gz("books/Mic.json.gz")] + [load_gz("books/Nah.json.gz")] + [load_gz("books/Hab.json.gz")] + [load_gz("books/Zeph.json.gz")] + [load_gz("books/Hag.json.gz")] + [load_gz("books/Zech.json.gz")] + [load_gz("books/Mal.json.gz")] + [load_gz("books/1Macc.json.gz")] + [load_gz("books/2Macc.json.gz")] + [load_gz("books/Matt.json.gz")] + [load_gz("books/Mark.json.gz")] + [load_gz("books/Luke.json.gz")] + [load_gz("books/John.json.gz")] + [load_gz("books/Acts.json.gz")] + [load_gz("books/Rom.json.gz")] + [load_gz("books/1Cor.json.gz")] + [load_gz("books/2Cor.json.gz")] + [load_gz("books/Gal.json.gz")] + [load_gz("books/Eph.json.gz")] + [load_gz("books/Phil.json.gz")] + [load_gz("books/Col.json.gz")] + [load_gz("books/1Thess.json.gz")] + [load_gz("books/2Thess.json.gz")] + [load_gz("books/1Tim.json.gz")] + [load_gz("books/2Tim.json.gz")] + [load_gz("books/Titus.json.gz")] + [load_gz("books/Phlm.json.gz")] + [load_gz("books/Heb.json.gz")] + [load_gz("books/Jas.json.gz")] + [load_gz("books/1Pet.json.gz")] + [load_gz("books/2Pet.json.gz")] + [load_gz("books/1John.json.gz")] + [load_gz("books/2John.json.gz")] + [load_gz("books/3John.json.gz")] + [load_gz("books/Jude.json.gz")] + [load_gz("books/Rev.json.gz")] for w in words(bk)}
        self.assertEqual(set(), used - set(GLOSSES))
        self.assertEqual(set(), set(GLOSSES) - used)

    def test_own_ids_are_jer_suffixed_and_earlier_books_do_not_use_them(self):
        own = {gid for gid in GLOSSES if gid.endswith("_jer")}
        self.assertEqual(1158, len(own))
        jer_ids = {w["glossId"] for w in words(JER)}
        self.assertEqual(5529, len(jer_ids))
        self.assertEqual(own, {gid for gid in jer_ids if gid.endswith("_jer")})
        earlier_ids = {w["glossId"] for bk in EARLIER for w in words(bk)}
        self.assertEqual(set(), own & earlier_ids)
        self.assertEqual(4371, len(jer_ids - own))

    def test_hebrew_and_aramaic_check_notes_and_sources(self):
        applied = [g for g in GLOSSES.values() if g.get("source") == B.JEREMIAH_HEBREW_SOURCE]
        self.assertEqual(38, len(applied))
        self.assertTrue(all("Latin is broader; Hebrew check:" in (g.get("note") or "") for g in applied))
        jer_hebrew = [g for gid, g in GLOSSES.items() if gid.endswith("_jer") and "Hebrew check:" in (g.get("note") or "")]
        self.assertEqual(85, len(jer_hebrew))
        jer_aramaic = [gid for gid, g in GLOSSES.items() if gid.endswith("_jer") and "Aramaic check:" in (g.get("note") or "")]
        self.assertEqual(7, len(jer_aramaic))
        self.assertEqual(2019, sum("Hebrew check:" in (g.get("note") or "") for g in GLOSSES.values()))
        self.assertEqual(13, sum("Aramaic check:" in (g.get("note") or "") for g in GLOSSES.values()))
        verse = [w for ref, w in TOKENS.items() if ref.startswith("10.11#")]
        aramaic_tokens = [i for i, w in enumerate(verse) if "Aramaic check:" in (GLOSSES[w["glossId"]].get("note") or "")]
        self.assertEqual([4, 6, 8, 10, 11, 13, 19], aramaic_tokens)
        self.assertEqual(set(jer_aramaic), {verse[i]["glossId"] for i in aramaic_tokens})
        self.assertFalse(any("Hebrew check:" in (GLOSSES[verse[i]["glossId"]].get("note") or "") for i in aramaic_tokens))

    def test_future_perfect_exemptions_lepra_and_agent_hygiene(self):
        fp_tokens = 0
        for ref, w in TOKENS.items():
            g = GLOSSES[w["glossId"]]
            note = g.get("note") or ""
            defn = (g.get("definition") or "").lower()
            if note == "Future perfect." or re.search(r"fut\. ?perf", defn):
                fp_tokens += 1
                self.assertNotIn(ref, FP_EXEMPT_PSUBJ, ref)
                self.assertIn("will have", g["primary"].lower(), (ref, g))
                self.assertEqual("Future perfect.", note, (ref, g))
        self.assertEqual(123, fp_tokens)
        self.assertEqual(20, len(FP_EXEMPT_PSUBJ))
        for ref in sorted(FP_EXEMPT_PSUBJ):
            g = GLOSSES[TOKENS[ref]["glossId"]]
            self.assertNotEqual("Future perfect.", g.get("note") or "", ref)
            self.assertNotIn("will have", g["primary"].lower(), (ref, g))
            self.assertIn("perf. subj", g.get("definition") or "", (ref, g))
        lepra = [(ref, w["glossId"]) for ref, w in TOKENS.items() if "lepr" in (w["lemmaId"] or "")]
        self.assertEqual([], lepra)
        leaks = []
        for gid, g in GLOSSES.items():
            if not gid.endswith("_jer"):
                continue
            for field in ("primary", "note", "definition"):
                val = g.get(field) or ""
                if user_notes.DRAFT_OR_AGENT_WORDS.search(val):
                    leaks.append((gid, field, val))
                self.assertNotIn("skin disease", val.lower(), (gid, field, val))
                self.assertNotIn("narrative", val.lower(), (gid, field, val))
        self.assertEqual([], leaks)


if __name__ == "__main__":
    unittest.main()
