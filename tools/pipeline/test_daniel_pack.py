import csv
import gzip
import hashlib
import io
import json
import re
import sys
import tokenize
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "pipeline"))
import build_genesis_pack as B
import user_notes

DATA = ROOT / "app" / "src" / "main" / "assets" / "data"
FP_EXEMPT_PSUBJ = {
    "2.3#12": "I have seen", "2.8#11": "has departed", "2.9#18": "you (pl.) have contrived",
    "13.21#8": "has been", "13.21#15": "you have sent away", "13.43#14": "I have done",
    "13.54#9": "you saw", "13.58#7": "you caught",
}
SCRIBA_SHA = "3e23de9dde2778a98670ce5c53bf40f3e3e23a3dd4e23c526921ea379839ff18"
REUSE_SHA = "862b7c1666bb6c8b8957cff7125b20cfc93b32760fe832c84f12bbea3b09ea61"
DOUAY_SHA = "faadfaff0c7bc2e396f00b1d2fc48339a339a957d24925b2df4bd800149463d7"
LATIN_SHA = "51eb0713108f51c369886c9be720426bfd66d316650d96ca31d3e16b74111314"
DRBO_SHA = "c9cc5294a4434b551e5f31e3442a3f5a0786c21c2a703592e94df2433930e2b9"
SOFER_SHA = "2191294dc5ad4793a0b676f33d4c249abfe5b67677a80813b507bf6873d1f0a5e"
GRAMMATEUS_SHA = "92037ceb060c1cd871d86d5078377e91578b13d7615619a2c5488dd4b2642779"
CHAPTER_VERSES = [21, 49, 100, 34, 31, 28, 28, 27, 27, 21, 45, 13, 65, 42]
TRAPS = {
    "6.22#7": ("curated:ora_mouths_job", "mouths"),
    "1.10#8": ("curated:dominum_dan", "my lord, master"),
    "4.21#8": ("curated:dominum_dan", "my lord, master"),
    "4.16#34": ("curated:domine_2_dan", "my lord"),
    "10.16#23": ("curated:domine_2_dan", "my lord"),
    "10.19#19": ("curated:domine_2_dan", "my lord"),
    "10.17#4": ("curated:domini_2_dan", "of my lord"),
    "10.17#8": ("curated:domino_dan", "with my lord"),
    "6.16#18": ("curated:colis_dan", "you worship"),
    "14.16#3": ("curated:salvane_dan", "are they intact?"),
    "3.14#5": ("curated:verene_dan", "is it true?"),
    "11.2#11": ("curated:perside_dan", "Persia"),
    "4.10#10": ("curated:vigil_dan", "watcher"),
    "4.20#4": ("curated:vigilem_dan", "watcher"),
    "4.14#2": ("curated:vigilum_dan", "of the watchers"),
    "7.9#6": ("curated:antiquus_dan", "ancient"),
    "7.22#2": ("curated:antiquus_dan", "ancient"),
    "4.33#39": ("curated:amplior_dan", "greater, more abundant"),
    "6.10#14": ("curated:apertis_dan", "opened, open"),
    "8.6#6": ("curated:cornutum_dan", "horned"),
    "5.25#5": ("curated:digesta_dan", "written out, arranged"),
    "4.12#12": ("curated:aereo_dan", "of bronze, brazen"),
    "2.27#14": ("curated:aruspices_dan", "soothsayers"),
    "3.49#5": ("curated:azaria_dan", "Azarias"),
    "3.17#5": ("curated:colimus_dan", "we worship"),
    "6.13#26": ("curated:obsecratione_dan", "entreaty"),
    "13.28#10": ("curated:presbyteri_dan", "elders"),
    "2.46#16": ("curated:sacrificarent_dan", "they might sacrifice"),
    "13.62#9": ("curated:salvatus_dan", "saved"),
}
HUMAN_DOMINUS = {"1.10#8", "4.21#8", "4.16#34", "10.16#23", "10.19#19", "10.17#4", "10.17#8"}


def load_gz(rel):
    return json.loads(gzip.decompress((DATA / rel).read_bytes()))


CATALOG = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
GLOSSES = load_gz("glosses.json.gz")
DAN = load_gz("books/Dan.json.gz")
EARLIER = [load_gz(f"books/{b['osis']}.json.gz") for b in CATALOG["books"] if b["osis"] not in ("Dan", "Hos", "Joel", "Amos", "Obad", "Jonah", "Mic", "Nah", "Hab", "Zeph", "Hag", "Zech", "Mal", "1Macc", "2Macc", "Matt", "Mark", "Luke", "John", "Acts", "Rom", "1Cor", "2Cor", "Gal", "Eph", "Phil", "Col", "1Thess", "2Thess", "1Tim", "2Tim", "Titus", "Phlm", "Heb", "Jas", "1Pet", "2Pet", "1John", "2John", "3John", "Jude", "Rev")]
DRBO = B.load_drbo_douay()
TOKENS = {f"{v['chapter']}.{v['verse']}#{i}": w for v in DAN["verses"] for i, w in enumerate(v["words"])}
DRAFT = json.loads(B.DANIEL_SCRIBA_FINAL.read_text(encoding="utf-8"))


def words(pack):
    return [w for v in pack["verses"] for w in v["words"]]


class DanielPackTest(unittest.TestCase):
    def test_catalog_and_book_metadata(self):
        self.assertEqual("0.1.73-poc", CATALOG["version"])
        self.assertEqual("0.1.73-poc", B.PACK_VERSION)
        self.assertEqual("0.1.52-poc", B.BOOK_VERSIONS["Dan"])
        self.assertEqual("0.1.51-poc", B.BOOK_VERSIONS["Ezek"])
        self.assertEqual(73, CATALOG["totals"]["books"])
        self.assertEqual(35809, CATALOG["totals"]["verses"])
        self.assertEqual(62585, CATALOG["totals"]["glosses"])
        self.assertEqual(612226, CATALOG["totals"]["glossHits"])
        self.assertEqual(594471, CATALOG["totals"]["glossCurated"])
        self.assertEqual(0, CATALOG["totals"]["glossStubs"])
        self.assertEqual(0, CATALOG["totals"]["phoneticPending"])
        self.assertEqual(177, CATALOG["totals"]["englishGaps"])
        self.assertEqual(73, len(CATALOG["books"]))
        self.assertEqual("Rev", CATALOG["books"][-1]["osis"])
        self.assertEqual("Acts", CATALOG["books"][-23]["osis"])
        self.assertEqual("Revelation", CATALOG["books"][-1]["title"])
        self.assertEqual(72, CATALOG["books"][-1]["order"])
        self.assertEqual((22, 405), (CATALOG["books"][-1]["chapters"], CATALOG["books"][-1]["verses"]))
        self.assertTrue(CATALOG["scope"].endswith("Baruch, Ezechiel, Daniel, Osee, Joel, Amos, Abdias, Jonas, Micheas, Nahum, Habacuc, Sophonias, Aggeus, Zacharias, Malachias, 1 Machabees, 2 Machabees, Matthew, Mark, Luke, John, Acts, Romans, 1 Corinthians, 2 Corinthians, Galatians, Ephesians, Philippians, Colossians, 1 Thessalonians, 2 Thessalonians, 1 Timothy, 2 Timothy, Titus, Philemon, Hebrews, James, 1 Peter, 2 Peter, 1 John, 2 John, 3 John, Jude and Revelation (POC)"))
        self.assertTrue(CATALOG["navOrder"].endswith("Baruch, Ezechiel, Daniel, Osee, Joel, Amos, Abdias, Jonas, Micheas, Nahum, Habacuc, Sophonias, Aggeus, Zacharias, Malachias, 1 Machabees, 2 Machabees, Matthew, Mark, Luke, John, Acts, Romans, 1 Corinthians, 2 Corinthians, Galatians, Ephesians, Philippians, Colossians, 1 Thessalonians, 2 Thessalonians, 1 Timothy, 2 Timothy, Titus, Philemon, Hebrews, James, 1 Peter, 2 Peter, 1 John, 2 John, 3 John, Jude, Revelation)"))
        self.assertEqual("0.1.52-poc", DAN["meta"]["version"])
        self.assertEqual("Dan", DAN["meta"]["book"])
        self.assertEqual("Daniel", DAN["meta"]["title"])
        self.assertEqual("Prophetic books", DAN["meta"]["division"])
        self.assertNotIn("order", DAN["meta"])
        self.assertEqual(set(load_gz("books/Ezek.json.gz")["meta"]), set(DAN["meta"]))
        gradle = (ROOT / "app" / "build.gradle.kts").read_text(encoding="utf-8")
        self.assertIn("versionCode = 74", gradle)
        self.assertIn('versionName = "0.1.73-poc"', gradle)
        titles = (ROOT / "app" / "src" / "main" / "java" / "com" / "latinpoc" / "learner" / "data" / "BookTitles.kt").read_text(encoding="utf-8")
        self.assertIn('"Dan" to "Daniel"', titles)
        pin = (ROOT / "app" / "src" / "test" / "java" / "com" / "latinpoc" / "learner" / "ShippedCatalogPinTest.kt").read_text(encoding="utf-8")
        self.assertIn('it.ensureBook("Dan")', pin)
        self.assertIn("assertEquals(74, BuildConfig.VERSION_CODE)", pin)

    def test_counts_and_zero_stubs_or_pending_phonetics(self):
        self.assertEqual(14, len(DAN["chapters"]))
        self.assertEqual(531, len(DAN["verses"]))
        self.assertEqual(CHAPTER_VERSES, [len(c["verseIds"]) for c in DAN["chapters"]])
        ws = words(DAN)
        self.assertEqual(10812, len(ws))
        self.assertEqual(2996, len({w["lemmaId"] for w in ws}))
        self.assertEqual(0, sum(w["glossId"].startswith("stub:") for w in ws))
        self.assertEqual(0, sum(w["phoneticPending"] for w in ws))
        self.assertEqual([], DAN["meta"]["gaps"])
        report = json.loads((ROOT / "reports" / "pack_dan.json").read_text(encoding="utf-8"))
        self.assertEqual((14, 531, 10812, 2996, 2501, 531, 0, 0, 0), tuple(report[k] for k in (
            "chapters", "verses", "tokens", "distinctWords", "scribaRowsOnEarlierIds",
            "newGlossEntries", "glossStubTokens", "phoneticPending", "metaGaps")))

    def test_source_pins_and_reuse_counts(self):
        self.assertEqual(SCRIBA_SHA, hashlib.sha256(B.DANIEL_SCRIBA_FINAL.read_bytes()).hexdigest())
        self.assertEqual(SCRIBA_SHA, B.DANIEL_SCRIBA_SHA256)
        self.assertEqual(3032, B.DANIEL_SCRIBA_ROWS)
        reuse = B.DANIEL_KEY_REUSE.read_bytes()
        self.assertEqual(REUSE_SHA, hashlib.sha256(reuse).hexdigest())
        self.assertNotIn(b"\r", reuse)
        rows = list(csv.DictReader(reuse.decode("utf-8").splitlines()))
        self.assertEqual(57, len(rows))
        self.assertEqual({"False"}, {r["same wording"] for r in rows})
        self.assertEqual(SOFER_SHA, DRAFT["soferSweepSha256"])
        self.assertEqual(GRAMMATEUS_SHA, DRAFT["grammateusSweepSha256"])
        self.assertEqual((3032, 2501, 531), tuple(DRAFT[k] for k in ("rowCount", "reusedRows", "newRows")))
        self.assertEqual({"hebrew_applied": 12, "aramaic_applied": 5, "greek_applied": 3, "hebrew_noted": 7,
                          "aramaic_noted": 4, "greek_noted": 20}, DRAFT["sourceChecks"])
        self.assertEqual(DOUAY_SHA, hashlib.sha256(B.DOUAY_DANIEL.read_bytes()).hexdigest())
        self.assertEqual(LATIN_SHA, hashlib.sha256(B.VULGATE_DANIEL.read_bytes()).hexdigest())
        self.assertEqual(DRBO_SHA, hashlib.sha256(B.DRBO_DOUAY.read_bytes()).hexdigest())
        self.assertIn(DRBO_SHA, (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8"))
        self.assertIn(DRBO_SHA, (ROOT / "vendor" / "SOURCE_PINS.md").read_text(encoding="utf-8"))

    def test_composite_douay_extract(self):
        root = ET.parse(B.DOUAY_DANIEL).getroot()
        chapters = root.findall(".//CHAPTER")
        self.assertEqual([str(n) for n in range(1, 16)], [c.get("cnumber") for c in chapters])
        counts = [len(c.findall("VERS")) for c in chapters]
        self.assertEqual(CHAPTER_VERSES[:2] + [30] + [37] + CHAPTER_VERSES[4:] + [67], counts)
        self.assertEqual(531, sum(counts))
        self.assertEqual(B.DOUAY_DANIEL.name, "eng-dra-daniel.zefania.xml")
        sources = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
        self.assertIn('cnumber="15"', sources)
        self.assertIn(DOUAY_SHA, sources)

    def test_douay_mapping_fixes_and_drbo_parity(self):
        self.assertEqual(531, sum(k.startswith("Dan.") for k in DRBO))
        self.assertEqual({}, B.DRBO_RESTORES["Dan"])
        src = B.DANIEL_DOUAY_SOURCE
        expected = {**{(3, v): (15, v - 23) for v in range(24, 91)},
                    **{(3, v): (3, v - 67) for v in range(91, 98)},
                    **{(3, v): (4, v - 97) for v in range(98, 101)},
                    **{(4, v): (4, v + 3) for v in range(1, 35)}}
        self.assertEqual(expected, src)
        self.assertEqual(111, len(src))
        fixes = B.DANIEL_DOUAY_FIXES
        self.assertEqual((33, 34), (len(fixes), sum(len(f) for f in fixes.values())))
        self.assertEqual(34, sum(n for f in fixes.values() for _, _, n in f))
        self.assertEqual((("Baltarsar", "Baltassar", 1),), fixes[(5, 12)])
        matched = 0
        for v in DAN["verses"]:
            self.assertEqual(DRBO[v["id"]], v["english"]["text"], v["id"])
            matched += DRBO[v["id"]] == v["english"]["text"]
            s = src.get((v["chapter"], v["verse"]), (v["chapter"], v["verse"]))
            label = "Douay-Rheims Challoner (eng-dra)" if s == (v["chapter"], v["verse"]) else f"Douay-Rheims Challoner (eng-dra Dan.{s[0]}.{s[1]})"
            self.assertEqual(label, v["english"]["source"], v["id"])
        self.assertEqual(531, matched)
        self.assertEqual(420, sum(v["english"]["source"] == "Douay-Rheims Challoner (eng-dra)" for v in DAN["verses"]))
        self.assertFalse(any("dummy" in v["english"]["text"] for v in DAN["verses"]))
        sources = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
        for ch in range(1, 15):
            self.assertIn(f"https://www.drbo.org/chapter/320{ch:02d}.htm", sources)

    def test_every_gloss_id_resolves_and_none_unused(self):
        used = {w["glossId"] for bk in EARLIER + [DAN] + [load_gz("books/Hos.json.gz")] + [load_gz("books/Joel.json.gz")] + [load_gz("books/Amos.json.gz")] + [load_gz("books/Obad.json.gz")] + [load_gz("books/Jonah.json.gz")] + [load_gz("books/Mic.json.gz")] + [load_gz("books/Nah.json.gz")] + [load_gz("books/Hab.json.gz")] + [load_gz("books/Zeph.json.gz")] + [load_gz("books/Hag.json.gz")] + [load_gz("books/Zech.json.gz")] + [load_gz("books/Mal.json.gz")] + [load_gz("books/1Macc.json.gz")] + [load_gz("books/2Macc.json.gz")] + [load_gz("books/Matt.json.gz")] + [load_gz("books/Mark.json.gz")] + [load_gz("books/Luke.json.gz")] + [load_gz("books/John.json.gz")] + [load_gz("books/Acts.json.gz")] + [load_gz("books/Rom.json.gz")] + [load_gz("books/1Cor.json.gz")] + [load_gz("books/2Cor.json.gz")] + [load_gz("books/Gal.json.gz")] + [load_gz("books/Eph.json.gz")] + [load_gz("books/Phil.json.gz")] + [load_gz("books/Col.json.gz")] + [load_gz("books/1Thess.json.gz")] + [load_gz("books/2Thess.json.gz")] + [load_gz("books/1Tim.json.gz")] + [load_gz("books/2Tim.json.gz")] + [load_gz("books/Titus.json.gz")] + [load_gz("books/Phlm.json.gz")] + [load_gz("books/Heb.json.gz")] + [load_gz("books/Jas.json.gz")] + [load_gz("books/1Pet.json.gz")] + [load_gz("books/2Pet.json.gz")] + [load_gz("books/1John.json.gz")] + [load_gz("books/2John.json.gz")] + [load_gz("books/3John.json.gz")] + [load_gz("books/Jude.json.gz")] + [load_gz("books/Rev.json.gz")] for w in words(bk)}
        self.assertEqual(set(), used - set(GLOSSES))
        self.assertEqual(set(), set(GLOSSES) - used)

    def test_own_ids_are_dan_suffixed_and_reused_rows_carry_no_own_copy(self):
        own = {gid for gid in GLOSSES if gid.endswith("_dan")}
        self.assertEqual(531, len(own))
        dan_ids = {w["glossId"] for w in words(DAN)}
        self.assertEqual(3032, len(dan_ids))
        self.assertEqual(own, {gid for gid in dan_ids if gid.endswith("_dan")})
        earlier_ids = {w["glossId"] for bk in EARLIER for w in words(bk)}
        self.assertEqual(set(), own & earlier_ids)
        self.assertEqual(2501, len(dan_ids - own))
        reused = [r for r in DRAFT["rows"] if r["stubStatus"] == "reused_from_earlier_books"]
        new = [r for r in DRAFT["rows"] if r["stubStatus"] == "new_curated_dan"]
        self.assertEqual((2501, 531), (len(reused), len(new)))
        self.assertEqual(set(), {r["glossKey"] for r in reused if r["glossKey"].endswith("_dan")})
        self.assertEqual({""}, {r["note"] for r in reused})
        for r in reused:
            for x in r["tokenRefs"].split():
                self.assertEqual(r["glossKey"], TOKENS[x]["glossId"], (r["glossKey"], x))
                self.assertIn(TOKENS[x]["glossId"], earlier_ids, x)
        for r in new:
            self.assertTrue(r["glossKey"].endswith("_dan"), r["glossKey"])
            for x in r["tokenRefs"].split():
                self.assertEqual(r["glossKey"], TOKENS[x]["glossId"], (r["glossKey"], x))
        verse_bound = {gid for gid in earlier_ids if GLOSSES[gid]["source"] in B.VERSE_BOUND_SOURCES}
        self.assertEqual(set(), verse_bound & dan_ids)
        self.assertEqual(10812, sum(len(r["tokenRefs"].split()) for r in DRAFT["rows"]))

    def test_homograph_and_dominus_traps(self):
        for ref, (gid, primary) in TRAPS.items():
            self.assertEqual(gid, TOKENS[ref]["glossId"], ref)
            self.assertEqual(primary, GLOSSES[gid]["primary"], ref)
        self.assertEqual("ora", TOKENS["6.22#7"]["la"].lower())
        dominus = [ref for ref, w in TOKENS.items() if re.fullmatch(r"domin(us|e|i|o|um)", w["la"].lower())]
        self.assertEqual(HUMAN_DOMINUS, {r for r in dominus if "my lord" in GLOSSES[TOKENS[r]["glossId"]]["primary"]})
        for ref in dominus:
            if ref not in HUMAN_DOMINUS:
                self.assertNotIn("my lord", GLOSSES[TOKENS[ref]["glossId"]]["primary"].lower(), ref)

    def test_three_language_checks(self):
        own = {gid: g for gid, g in GLOSSES.items() if gid.endswith("_dan")}
        self.assertEqual(12, sum(g["source"] == B.DANIEL_HEBREW_SOURCE for g in own.values()))
        self.assertEqual(3, sum(g["source"] == B.DANIEL_ARAMAIC_SOURCE for g in own.values()))
        self.assertEqual(3, sum(g["source"] == B.DANIEL_GREEK_SOURCE for g in own.values()))
        self.assertEqual(19, sum("Hebrew check:" in (g.get("note") or "") for g in own.values()))
        self.assertEqual(6, sum("Aramaic check:" in (g.get("note") or "") for g in own.values()))
        self.assertEqual(21, sum("Greek check:" in (g.get("note") or "") for g in own.values()))
        for gid, g in own.items():
            note = g.get("note") or ""
            self.assertNotIn("/", note, gid)
            if g["source"] == B.DANIEL_HEBREW_SOURCE:
                self.assertIn("Hebrew check:", note, gid)
            if g["source"] == B.DANIEL_ARAMAIC_SOURCE:
                self.assertIn("Aramaic check:", note, gid)
            if g["source"] == B.DANIEL_GREEK_SOURCE:
                self.assertIn("Greek check:", note, gid)
            for lab in ("Hebrew", "Aramaic", "Greek"):
                if f"{lab} check:" in note:
                    self.assertTrue(note.startswith(f"{lab} check:") or note.startswith(f"Latin is broader; {lab} check:"), (gid, note))
        self.assertEqual(1773, sum(g["source"].endswith("Hebrew check") for g in GLOSSES.values()))
        self.assertEqual(2019, sum("Hebrew check:" in (g.get("note") or "") for g in GLOSSES.values()))
        self.assertEqual(13, sum("Aramaic check:" in (g.get("note") or "") for g in GLOSSES.values()))
        self.assertEqual(2378, sum("Greek check:" in (g.get("note") or "") for g in GLOSSES.values()))
        self.assertEqual(1058, sum("Greek check" in g["source"] for g in GLOSSES.values()))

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
        self.assertEqual(39, len(fp))
        self.assertEqual(8, len(FP_EXEMPT_PSUBJ))
        for ref, primary in FP_EXEMPT_PSUBJ.items():
            g = GLOSSES[TOKENS[ref]["glossId"]]
            self.assertNotEqual("Future perfect.", g.get("note") or "", ref)
            self.assertNotIn("will have", g["primary"].lower(), ref)
            self.assertEqual(primary, g["primary"], ref)
        lepra = [(ref, w["glossId"]) for ref, w in TOKENS.items() if "lepr" in (w["lemmaId"] or "")]
        self.assertEqual([], lepra)
        leaks = []
        for gid, g in GLOSSES.items():
            if not gid.endswith("_dan"):
                continue
            for field in ("primary", "note", "definition"):
                val = g.get(field) or ""
                if user_notes.DRAFT_OR_AGENT_WORDS.search(val):
                    leaks.append((gid, field, val))
                self.assertNotIn("skin disease", val.lower(), (gid, field, val))
        self.assertEqual([], leaks)
        for r in DRAFT["rows"]:
            self.assertIsNone(user_notes.DRAFT_OR_AGENT_WORDS.search(" ".join(str(r.get(k) or "") for k in ("proposedPrimary", "note"))), r["glossKey"])

    def test_this_file_has_no_comments(self):
        src = Path(__file__).read_bytes()
        comments = [t for t in tokenize.tokenize(io.BytesIO(src).readline) if t.type == tokenize.COMMENT]
        self.assertEqual([], comments)


if __name__ == "__main__":
    unittest.main()
