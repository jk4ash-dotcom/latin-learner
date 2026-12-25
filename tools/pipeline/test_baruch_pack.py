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
FP_EXEMPT_PSUBJ = {"6.15#2", "6.22#8", "6.64#8"}
FP_TOKENS = {
    "2.22#3", "2.29#3", "6.10#12", "6.23#9", "6.26#2", "6.26#13", "6.34#12", "6.34#15",
    "6.40#9", "6.41#10", "6.43#9", "6.48#2", "6.54#2", "6.60#4", "6.61#5",
}
SCRIBA_SHA = "2f97f3cb44c5e8df1529190521d0bd20dbeac0405a3ed9d8e599a5682284a0ad"
REUSE_SHA = "9527e34c6ffc6d9842ab6b675e58626e153b8b57a0e2c47f66e98167069e9558"
DOUAY_SHA = "1d70591886976c34989d1cef5e4cc1dbb9f497a92f5a51b80ee2b42d903e3f35"
LATIN_SHA = "c9a7d450d021d398f7d920060791aad5df913b98a1f571086b9ee672bdda5eee"
DRBO_SHA = "c9cc5294a4434b551e5f31e3442a3f5a0786c21c2a703592e94df2433930e2b9"
TRAPS = {
    "5.1#11": "beauty", "1.9#1": "had taken (carried away)", "1.10#15": "meat offering",
    "4.3#1": "give (hand over)", "4.28#10": "as much", "5.8#7": "of sweetness (sweet-smelling)",
    "2.17#11": "Hades, realm of the dead", "3.11#13": "Hades, realm of the dead",
    "3.19#4": "Hades, realm of the dead", "2.35#3": "covenant, pact",
    "4.22#14": "mercy", "5.9#11": "mercy",
}


def load_gz(rel):
    return json.loads(gzip.decompress((DATA / rel).read_bytes()))


CATALOG = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
GLOSSES = load_gz("glosses.json.gz")
BAR = load_gz("books/Bar.json.gz")
EARLIER = [load_gz(f"books/{b['osis']}.json.gz") for b in CATALOG["books"] if b["osis"] not in ("Bar", "Ezek", "Dan", "Hos", "Joel", "Amos", "Obad", "Jonah", "Mic", "Nah", "Hab", "Zeph", "Hag", "Zech", "Mal", "1Macc", "2Macc", "Matt", "Mark", "Luke", "John", "Acts", "Rom", "1Cor", "2Cor", "Gal", "Eph", "Phil", "Col", "1Thess", "2Thess", "1Tim", "2Tim", "Titus", "Phlm", "Heb", "Jas", "1Pet", "2Pet", "1John", "2John", "3John", "Jude", "Rev")]
DRBO = B.load_drbo_douay()
TOKENS = {f"{v['chapter']}.{v['verse']}#{i}": w for v in BAR["verses"] for i, w in enumerate(v["words"])}


def words(pack):
    return [w for v in pack["verses"] for w in v["words"]]


class BaruchPackTest(unittest.TestCase):
    def test_catalog_and_book_metadata(self):
        self.assertEqual("0.1.73-poc", CATALOG["version"])
        self.assertEqual("0.1.73-poc", B.PACK_VERSION)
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
        self.assertEqual("Revelation", CATALOG["books"][-1]["title"])
        self.assertEqual(72, CATALOG["books"][-1]["order"])
        self.assertTrue(CATALOG["scope"].endswith("Wisdom, Ecclesiasticus, Isaias, Jeremias, Lamentations, Baruch, Ezechiel, Daniel, Osee, Joel, Amos, Abdias, Jonas, Micheas, Nahum, Habacuc, Sophonias, Aggeus, Zacharias, Malachias, 1 Machabees, 2 Machabees, Matthew, Mark, Luke, John, Acts, Romans, 1 Corinthians, 2 Corinthians, Galatians, Ephesians, Philippians, Colossians, 1 Thessalonians, 2 Thessalonians, 1 Timothy, 2 Timothy, Titus, Philemon, Hebrews, James, 1 Peter, 2 Peter, 1 John, 2 John, 3 John, Jude and Revelation (POC)"))
        self.assertTrue(CATALOG["navOrder"].endswith("Wisdom, Ecclesiasticus, Isaias, Jeremias, Lamentations, Baruch, Ezechiel, Daniel, Osee, Joel, Amos, Abdias, Jonas, Micheas, Nahum, Habacuc, Sophonias, Aggeus, Zacharias, Malachias, 1 Machabees, 2 Machabees, Matthew, Mark, Luke, John, Acts, Romans, 1 Corinthians, 2 Corinthians, Galatians, Ephesians, Philippians, Colossians, 1 Thessalonians, 2 Thessalonians, 1 Timothy, 2 Timothy, Titus, Philemon, Hebrews, James, 1 Peter, 2 Peter, 1 John, 2 John, 3 John, Jude, Revelation)"))
        self.assertEqual("0.1.50-poc", BAR["meta"]["version"])
        self.assertEqual("Bar", BAR["meta"]["book"])
        self.assertEqual("Baruch", BAR["meta"]["title"])
        self.assertEqual("Prophetic books", BAR["meta"]["division"])
        self.assertEqual("0.1.49-poc", load_gz("books/Lam.json.gz")["meta"]["version"])
        gradle = (ROOT / "app" / "build.gradle.kts").read_text(encoding="utf-8")
        self.assertIn("versionCode = 74", gradle)
        self.assertIn('versionName = "0.1.73-poc"', gradle)
        titles = (ROOT / "app" / "src" / "main" / "java" / "com" / "latinpoc" / "learner" / "data" / "BookTitles.kt").read_text(encoding="utf-8")
        self.assertIn('"Bar" to "Baruch"', titles)

    def test_counts_and_zero_stubs_or_pending_phonetics(self):
        self.assertEqual(6, len(BAR["chapters"]))
        self.assertEqual(213, len(BAR["verses"]))
        self.assertEqual([22, 35, 38, 37, 9, 72], [len(c["verseIds"]) for c in BAR["chapters"]])
        ws = words(BAR)
        self.assertEqual(3619, len(ws))
        self.assertEqual(1369, len({w["lemmaId"] for w in ws}))
        self.assertEqual(0, sum(w["glossId"].startswith("stub:") for w in ws))
        self.assertEqual(0, sum(w["phoneticPending"] for w in ws))
        self.assertEqual([], BAR["meta"]["gaps"])
        report = json.loads((ROOT / "reports" / "pack_bar.json").read_text(encoding="utf-8"))
        self.assertEqual((6, 213, 3619, 1369, 1399, 1100, 299, 0, 0, 0), tuple(report[k] for k in (
            "chapters", "verses", "tokens", "distinctForms", "scribaRows", "scribaRowsOnEarlierIds",
            "newGlossEntries", "glossStubTokens", "phoneticPending", "metaGaps")))

    def test_source_pins(self):
        self.assertEqual(SCRIBA_SHA, hashlib.sha256(B.BARUCH_SCRIBA_FINAL.read_bytes()).hexdigest())
        reuse = B.BARUCH_KEY_REUSE.read_bytes()
        self.assertEqual(REUSE_SHA, hashlib.sha256(reuse).hexdigest())
        self.assertNotIn(b"\r", reuse)
        rows = list(csv.DictReader(reuse.decode("utf-8").splitlines()))
        self.assertEqual(100, len(rows))
        self.assertEqual({"False"}, {r["same wording"] for r in rows})
        draft = json.loads(B.BARUCH_SCRIBA_FINAL.read_text(encoding="utf-8"))
        self.assertEqual("131ffd61c35096df5635d0fdfc358fb84fd2b7b3d215203004b27431b2c64214", draft["grammateusSweepSha256"])
        self.assertEqual((1399, 1100, 299, 4, 41, 15, 3), tuple(draft[k] for k in (
            "rowCount", "reusedRows", "newRows", "greekApplied", "greekNoted", "fpTokens", "fpExemptPsubj")))
        noted = [r for r in draft["rows"] if "Greek check:" in (r.get("note") or "")]
        self.assertEqual(40, len(noted))
        self.assertEqual(41, sum(len(r["tokenRefs"].split()) for r in noted))
        self.assertEqual(DOUAY_SHA, hashlib.sha256(B.DOUAY_BARUCH.read_bytes()).hexdigest())
        self.assertEqual(LATIN_SHA, hashlib.sha256(B.VULGATE_BARUCH.read_bytes()).hexdigest())
        self.assertEqual(DRBO_SHA, hashlib.sha256(B.DRBO_DOUAY.read_bytes()).hexdigest())
        self.assertIn(DRBO_SHA, (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8"))
        self.assertIn(DRBO_SHA, (ROOT / "vendor" / "SOURCE_PINS.md").read_text(encoding="utf-8"))

    def test_douay_mapping_fixes_and_drbo_parity(self):
        self.assertEqual(213, sum(k.startswith("Bar.") for k in DRBO))
        self.assertEqual({}, B.DRBO_RESTORES["Bar"])
        src = B.BARUCH_DOUAY_SOURCE
        self.assertEqual(212, len(src))
        self.assertEqual((7, 1), src[(1, 1)])
        self.assertEqual((1, 3 * 22 - 4), src[(1, 22)])
        self.assertEqual((1, 3 * 22 - 2), src[(2, 22)])
        self.assertEqual((1, 23 + 42), src[(2, 23)])
        self.assertEqual((5, 72), src[(6, 72)])
        self.assertEqual((10, 10), (len(B.BARUCH_DOUAY_FIXES), sum(len(f) for f in B.BARUCH_DOUAY_FIXES.values())))
        self.assertEqual({(1, 7), (1, 18), (1, 22), (3, 12), (3, 31), (3, 35), (6, 51), (6, 56), (6, 64), (6, 72)},
                         set(B.BARUCH_DOUAY_FIXES))
        for v in BAR["verses"]:
            self.assertEqual(DRBO[v["id"]], v["english"]["text"], v["id"])
            src = B.BARUCH_DOUAY_SOURCE.get((v["chapter"], v["verse"]), (v["chapter"], v["verse"]))
            label = "Douay-Rheims Challoner (eng-dra)" if src == (v["chapter"], v["verse"]) else f"Douay-Rheims Challoner (eng-dra Bar.{src[0]}.{src[1]})"
            self.assertEqual(label, v["english"]["source"], v["id"])
        self.assertFalse(any("Chapter2" in v["english"]["text"] for v in BAR["verses"]))
        sources = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
        self.assertIn("### Douay OCR fixes, Baruch", sources)
        self.assertIn("book number 67 is labeled Judith", sources)
        self.assertIn("| 1.22 |  Chapter2 |  | 1 |", sources)
        for ch in range(1, 7):
            self.assertIn(f"| https://www.drbo.org/chapter/3000{ch}.htm |", sources)

    def test_every_gloss_id_resolves_and_none_unused(self):
        used = {w["glossId"] for bk in EARLIER + [BAR, load_gz("books/Ezek.json.gz"), load_gz("books/Dan.json.gz")] + [load_gz("books/Hos.json.gz")] + [load_gz("books/Joel.json.gz")] + [load_gz("books/Amos.json.gz")] + [load_gz("books/Obad.json.gz")] + [load_gz("books/Jonah.json.gz")] + [load_gz("books/Mic.json.gz")] + [load_gz("books/Nah.json.gz")] + [load_gz("books/Hab.json.gz")] + [load_gz("books/Zeph.json.gz")] + [load_gz("books/Hag.json.gz")] + [load_gz("books/Zech.json.gz")] + [load_gz("books/Mal.json.gz")] + [load_gz("books/1Macc.json.gz")] + [load_gz("books/2Macc.json.gz")] + [load_gz("books/Matt.json.gz")] + [load_gz("books/Mark.json.gz")] + [load_gz("books/Luke.json.gz")] + [load_gz("books/John.json.gz")] + [load_gz("books/Acts.json.gz")] + [load_gz("books/Rom.json.gz")] + [load_gz("books/1Cor.json.gz")] + [load_gz("books/2Cor.json.gz")] + [load_gz("books/Gal.json.gz")] + [load_gz("books/Eph.json.gz")] + [load_gz("books/Phil.json.gz")] + [load_gz("books/Col.json.gz")] + [load_gz("books/1Thess.json.gz")] + [load_gz("books/2Thess.json.gz")] + [load_gz("books/1Tim.json.gz")] + [load_gz("books/2Tim.json.gz")] + [load_gz("books/Titus.json.gz")] + [load_gz("books/Phlm.json.gz")] + [load_gz("books/Heb.json.gz")] + [load_gz("books/Jas.json.gz")] + [load_gz("books/1Pet.json.gz")] + [load_gz("books/2Pet.json.gz")] + [load_gz("books/1John.json.gz")] + [load_gz("books/2John.json.gz")] + [load_gz("books/3John.json.gz")] + [load_gz("books/Jude.json.gz")] + [load_gz("books/Rev.json.gz")] for w in words(bk)}
        self.assertEqual(set(), used - set(GLOSSES))
        self.assertEqual(set(), set(GLOSSES) - used)

    def test_own_ids_are_bar_suffixed_and_earlier_books_do_not_use_them(self):
        own = {gid for gid in GLOSSES if gid.endswith("_bar")}
        self.assertEqual(299, len(own))
        bar_ids = {w["glossId"] for w in words(BAR)}
        self.assertEqual(1399, len(bar_ids))
        self.assertEqual(own, {gid for gid in bar_ids if gid.endswith("_bar")})
        earlier_ids = {w["glossId"] for bk in EARLIER for w in words(bk)}
        self.assertEqual(set(), own & earlier_ids)
        self.assertEqual(1100, len(bar_ids - own))
        draft = json.loads(B.BARUCH_SCRIBA_FINAL.read_text(encoding="utf-8"))
        reused = [r for r in draft["rows"] if r["stubStatus"] == "reused_from_earlier_books"]
        self.assertEqual(1100, len(reused))
        self.assertEqual(set(), {r["glossKey"] for r in reused if r["glossKey"].endswith("_bar")})

    def test_homograph_traps_and_misericordia(self):
        for ref, primary in TRAPS.items():
            self.assertEqual(primary, GLOSSES[TOKENS[ref]["glossId"]]["primary"], ref)
        self.assertEqual("curated:decore_bar", TOKENS["5.1#11"]["glossId"])
        self.assertNotIn("Hebrew", GLOSSES["curated:decore_bar"].get("note") or "")
        for ref in ("4.22#14", "5.9#11"):
            note = GLOSSES[TOKENS[ref]["glossId"]].get("note") or ""
            self.assertTrue(note.startswith("Greek check:"), ref)
            self.assertNotIn("Latin is broader", note, ref)
            self.assertIn("God's mercy", note, ref)

    def test_greek_check_notes_and_sources(self):
        applied = [g for g in GLOSSES.values() if g.get("source") == B.BARUCH_GREEK_SOURCE]
        self.assertEqual(4, len(applied))
        self.assertTrue(all("Latin is broader; Greek check:" in (g.get("note") or "") for g in applied))
        bar_greek = [g for gid, g in GLOSSES.items() if gid.endswith("_bar") and "Greek check:" in (g.get("note") or "")]
        self.assertEqual(40, len(bar_greek))
        self.assertEqual(1058, sum("Greek check" in g["source"] for g in GLOSSES.values()))
        self.assertEqual(2378, sum("Greek check:" in (g.get("note") or "") for g in GLOSSES.values()))
        self.assertEqual(1773, sum(g["source"].endswith("Hebrew check") for g in GLOSSES.values()))
        self.assertEqual(2019, sum("Hebrew check:" in (g.get("note") or "") for g in GLOSSES.values()))
        draft = json.loads(B.BARUCH_SCRIBA_FINAL.read_text(encoding="utf-8"))
        for r in draft["rows"]:
            if r["stubStatus"] == "reused_from_earlier_books":
                self.assertNotRegex(r.get("note") or "", r"Hebrew check|Greek check", r["glossKey"])

    def test_future_perfect_exemptions_lepra_and_agent_hygiene(self):
        fp = set()
        for ref, w in TOKENS.items():
            g = GLOSSES[w["glossId"]]
            note = g.get("note") or ""
            defn = (g.get("definition") or "").lower()
            if note == "Future perfect." or re.search(r"fut\.? ?perf", defn):
                fp.add(ref)
                self.assertNotIn(ref, FP_EXEMPT_PSUBJ, ref)
                self.assertIn("will have", g["primary"].lower(), (ref, g))
                self.assertEqual("Future perfect.", note, (ref, g))
        self.assertEqual(FP_TOKENS, fp)
        self.assertEqual(15, len(fp))
        for ref in sorted(FP_EXEMPT_PSUBJ):
            g = GLOSSES[TOKENS[ref]["glossId"]]
            self.assertEqual("timueritis", TOKENS[ref]["la"])
            self.assertEqual("fear (prohibitive)", g["primary"])
            self.assertNotEqual("Future perfect.", g.get("note") or "", ref)
        lepra = [(ref, w["glossId"]) for ref, w in TOKENS.items() if "lepr" in (w["lemmaId"] or "")]
        self.assertEqual([], lepra)
        leaks = []
        for gid, g in GLOSSES.items():
            if not gid.endswith("_bar"):
                continue
            for field in ("primary", "note", "definition"):
                val = g.get(field) or ""
                if user_notes.DRAFT_OR_AGENT_WORDS.search(val):
                    leaks.append((gid, field, val))
                self.assertNotIn("skin disease", val.lower(), (gid, field, val))
        self.assertEqual([], leaks)


if __name__ == "__main__":
    unittest.main()
