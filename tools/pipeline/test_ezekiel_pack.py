import csv
import gzip
import hashlib
import io
import json
import re
import sys
import tokenize
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "pipeline"))
import build_genesis_pack as B
import user_notes

DATA = ROOT / "app" / "src" / "main" / "assets" / "data"
FP_EXEMPT_PSUBJ = {
    "2.5#17", "12.23#23", "13.6#11", "13.10#2", "14.23#15", "15.8#9", "16.28#9", "16.43#3",
    "29.9#17", "33.33#13", "35.5#2", "35.5#6", "35.6#17", "35.10#2", "35.15#9", "36.2#6",
    "36.6#32", "36.36#21", "39.21#13", "39.21#20", "39.23#13", "39.23#16", "39.23#22",
}
SCRIBA_SHA = "36c89b07012ab5b5b34b6b195bb83ce5482dabb9639c4982bc98e92e7442d557"
REUSE_SHA = "b1197289d93818366c46ff69d0ff0a9b941688f5b27521ed641a2d147ca75612"
DOUAY_SHA = "a7773d87af6fbd47a443f8bfb54c35ba473866d446e4ad0477fb50bb226de874"
LATIN_SHA = "ed249f0bc285c791173fbe1c3a9c5f88adea023d417b2712be1bb29452cee51d"
DRBO_SHA = "c9cc5294a4434b551e5f31e3442a3f5a0786c21c2a703592e94df2433930e2b9"
SWEEP_SHA = "513c1aa868edb1b10b6f58559d81c08a39b62508f6f16a0837444f6df89da2a9"
CHAPTER_VERSES = [28, 9, 27, 17, 17, 14, 27, 18, 11, 22, 25, 28, 23, 23, 8, 63, 24, 32, 14, 49, 32, 31, 49, 27,
                  17, 21, 36, 26, 21, 26, 18, 32, 33, 31, 15, 38, 28, 23, 29, 49, 26, 20, 27, 31, 25, 24, 23, 35]
TRAPS = {
    "16.52#3": ("curated:porta_ezek", "bear! (carry!)"),
    "16.52#26": ("curated:porta_ezek", "bear! (carry!)"),
    "23.35#17": ("curated:porta_ezek", "bear! (carry!)"),
    "40.3#28": ("curated:porta", "gate"),
    "27.5#16": ("curated:malum_ezek", "mast"),
    "6.10#12": ("curated:malum_num", "evil"),
    "24.16#11": ("curated:plaga_slaughter_blow_1sam", "slaughter (blow)"),
    "47.17#18": ("curated:plaga_ezek", "side (quarter / border)"),
}


def load_gz(rel):
    return json.loads(gzip.decompress((DATA / rel).read_bytes()))


CATALOG = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
GLOSSES = load_gz("glosses.json.gz")
EZEK = load_gz("books/Ezek.json.gz")
EARLIER = [load_gz(f"books/{b['osis']}.json.gz") for b in CATALOG["books"] if b["osis"] not in ("Ezek", "Dan", "Hos", "Joel", "Amos", "Obad", "Jonah", "Mic", "Nah", "Hab", "Zeph", "Hag", "Zech", "Mal", "1Macc", "2Macc", "Matt", "Mark", "Luke", "John", "Acts", "Rom", "1Cor", "2Cor", "Gal", "Eph", "Phil", "Col", "1Thess", "2Thess", "1Tim", "2Tim", "Titus", "Phlm", "Heb", "Jas", "1Pet", "2Pet", "1John", "2John", "3John", "Jude", "Rev")]
DRBO = B.load_drbo_douay()
TOKENS = {f"{v['chapter']}.{v['verse']}#{i}": w for v in EZEK["verses"] for i, w in enumerate(v["words"])}
DRAFT = json.loads(B.EZEKIEL_SCRIBA_FINAL.read_text(encoding="utf-8"))


def words(pack):
    return [w for v in pack["verses"] for w in v["words"]]


class EzekielPackTest(unittest.TestCase):
    def test_catalog_and_book_metadata(self):
        self.assertEqual("0.1.73-poc", CATALOG["version"])
        self.assertEqual("0.1.73-poc", B.PACK_VERSION)
        self.assertEqual("0.1.51-poc", B.BOOK_VERSIONS["Ezek"])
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
        self.assertEqual((22, 405), (CATALOG["books"][-1]["chapters"], CATALOG["books"][-1]["verses"]))
        self.assertTrue(CATALOG["scope"].endswith("Wisdom, Ecclesiasticus, Isaias, Jeremias, Lamentations, Baruch, Ezechiel, Daniel, Osee, Joel, Amos, Abdias, Jonas, Micheas, Nahum, Habacuc, Sophonias, Aggeus, Zacharias, Malachias, 1 Machabees, 2 Machabees, Matthew, Mark, Luke, John, Acts, Romans, 1 Corinthians, 2 Corinthians, Galatians, Ephesians, Philippians, Colossians, 1 Thessalonians, 2 Thessalonians, 1 Timothy, 2 Timothy, Titus, Philemon, Hebrews, James, 1 Peter, 2 Peter, 1 John, 2 John, 3 John, Jude and Revelation (POC)"))
        self.assertTrue(CATALOG["navOrder"].endswith("Wisdom, Ecclesiasticus, Isaias, Jeremias, Lamentations, Baruch, Ezechiel, Daniel, Osee, Joel, Amos, Abdias, Jonas, Micheas, Nahum, Habacuc, Sophonias, Aggeus, Zacharias, Malachias, 1 Machabees, 2 Machabees, Matthew, Mark, Luke, John, Acts, Romans, 1 Corinthians, 2 Corinthians, Galatians, Ephesians, Philippians, Colossians, 1 Thessalonians, 2 Thessalonians, 1 Timothy, 2 Timothy, Titus, Philemon, Hebrews, James, 1 Peter, 2 Peter, 1 John, 2 John, 3 John, Jude, Revelation)"))
        self.assertEqual("0.1.51-poc", EZEK["meta"]["version"])
        self.assertEqual("Ezek", EZEK["meta"]["book"])
        self.assertEqual("Ezechiel", EZEK["meta"]["title"])
        self.assertEqual("Prophetic books", EZEK["meta"]["division"])
        self.assertNotIn("order", EZEK["meta"])
        self.assertEqual(set(load_gz("books/Bar.json.gz")["meta"]), set(EZEK["meta"]))
        self.assertEqual("0.1.50-poc", load_gz("books/Bar.json.gz")["meta"]["version"])
        gradle = (ROOT / "app" / "build.gradle.kts").read_text(encoding="utf-8")
        self.assertIn("versionCode = 74", gradle)
        self.assertIn('versionName = "0.1.73-poc"', gradle)
        titles = (ROOT / "app" / "src" / "main" / "java" / "com" / "latinpoc" / "learner" / "data" / "BookTitles.kt").read_text(encoding="utf-8")
        self.assertIn('"Ezek" to "Ezechiel"', titles)
        pin = (ROOT / "app" / "src" / "test" / "java" / "com" / "latinpoc" / "learner" / "ShippedCatalogPinTest.kt").read_text(encoding="utf-8")
        self.assertIn('it.ensureBook("Ezek")', pin)
        self.assertIn("assertEquals(74, BuildConfig.VERSION_CODE)", pin)

    def test_counts_and_zero_stubs_or_pending_phonetics(self):
        self.assertEqual(48, len(EZEK["chapters"]))
        self.assertEqual(1272, len(EZEK["verses"]))
        self.assertEqual(CHAPTER_VERSES, [len(c["verseIds"]) for c in EZEK["chapters"]])
        ws = words(EZEK)
        self.assertEqual(26906, len(ws))
        self.assertEqual(4986, len({w["lemmaId"] for w in ws}))
        self.assertEqual(0, sum(w["glossId"].startswith("stub:") for w in ws))
        self.assertEqual(0, sum(w["phoneticPending"] for w in ws))
        self.assertEqual([], EZEK["meta"]["gaps"])
        report = json.loads((ROOT / "reports" / "pack_ezek.json").read_text(encoding="utf-8"))
        self.assertEqual((48, 1272, 26906, 4986, 5043, 3839, 1204, 0, 0, 0), tuple(report[k] for k in (
            "chapters", "verses", "tokens", "distinctForms", "scribaRows", "scribaRowsOnEarlierIds",
            "newGlossEntries", "glossStubTokens", "phoneticPending", "metaGaps")))

    def test_source_pins_and_reuse_counts(self):
        self.assertEqual(SCRIBA_SHA, hashlib.sha256(B.EZEKIEL_SCRIBA_FINAL.read_bytes()).hexdigest())
        self.assertEqual(SCRIBA_SHA, B.EZEKIEL_SCRIBA_SHA256)
        self.assertEqual(5043, B.EZEKIEL_SCRIBA_ROWS)
        reuse = B.EZEKIEL_KEY_REUSE.read_bytes()
        self.assertEqual(REUSE_SHA, hashlib.sha256(reuse).hexdigest())
        self.assertNotIn(b"\r", reuse)
        rows = list(csv.DictReader(reuse.decode("utf-8").splitlines()))
        self.assertEqual(140, len(rows))
        self.assertEqual({"False"}, {r["same wording"] for r in rows})
        self.assertEqual(SWEEP_SHA, DRAFT["soferSweepSha256"])
        self.assertEqual((5043, 3839, 1204, 73, 126, 228, 23), tuple(DRAFT[k] for k in (
            "rowCount", "reusedRows", "newRows", "hebrewApplied", "hebrewNoted", "fpTokens", "fpExemptPsubj")))
        self.assertEqual(DOUAY_SHA, hashlib.sha256(B.DOUAY_EZEKIEL.read_bytes()).hexdigest())
        self.assertEqual(LATIN_SHA, hashlib.sha256(B.VULGATE_EZEKIEL.read_bytes()).hexdigest())
        self.assertEqual(DRBO_SHA, hashlib.sha256(B.DRBO_DOUAY.read_bytes()).hexdigest())
        self.assertIn(DRBO_SHA, (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8"))
        self.assertIn(DRBO_SHA, (ROOT / "vendor" / "SOURCE_PINS.md").read_text(encoding="utf-8"))

    def test_douay_mapping_fixes_and_drbo_parity(self):
        self.assertEqual(1272, sum(k.startswith("Ezek.") for k in DRBO))
        self.assertEqual({}, B.DRBO_RESTORES["Ezek"])
        src = B.EZEKIEL_DOUAY_SOURCE
        self.assertEqual({(23, 2): (23, 1), **{(43, v): (43, v + 1) for v in range(9, 28)}}, src)
        self.assertEqual(20, len(src))
        self.assertEqual((132, 143), (len(B.EZEKIEL_DOUAY_FIXES), sum(len(f) for f in B.EZEKIEL_DOUAY_FIXES.values())))
        for v in EZEK["verses"]:
            self.assertEqual(DRBO[v["id"]], v["english"]["text"], v["id"])
            s = src.get((v["chapter"], v["verse"]), (v["chapter"], v["verse"]))
            label = "Douay-Rheims Challoner (eng-dra)" if s == (v["chapter"], v["verse"]) else f"Douay-Rheims Challoner (eng-dra Ezek.{s[0]}.{s[1]})"
            self.assertEqual(label, v["english"]["source"], v["id"])
        self.assertFalse(any("dummy" in v["english"]["text"] for v in EZEK["verses"]))
        sources = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
        self.assertIn("### Douay OCR fixes, Ezechiel", sources)
        for ch in range(1, 49):
            self.assertIn(f"| https://www.drbo.org/chapter/310{ch:02d}.htm |", sources)

    def test_every_gloss_id_resolves_and_none_unused(self):
        used = {w["glossId"] for bk in EARLIER + [EZEK, load_gz("books/Dan.json.gz")] + [load_gz("books/Hos.json.gz")] + [load_gz("books/Joel.json.gz")] + [load_gz("books/Amos.json.gz")] + [load_gz("books/Obad.json.gz")] + [load_gz("books/Jonah.json.gz")] + [load_gz("books/Mic.json.gz")] + [load_gz("books/Nah.json.gz")] + [load_gz("books/Hab.json.gz")] + [load_gz("books/Zeph.json.gz")] + [load_gz("books/Hag.json.gz")] + [load_gz("books/Zech.json.gz")] + [load_gz("books/Mal.json.gz")] + [load_gz("books/1Macc.json.gz")] + [load_gz("books/2Macc.json.gz")] + [load_gz("books/Matt.json.gz")] + [load_gz("books/Mark.json.gz")] + [load_gz("books/Luke.json.gz")] + [load_gz("books/John.json.gz")] + [load_gz("books/Acts.json.gz")] + [load_gz("books/Rom.json.gz")] + [load_gz("books/1Cor.json.gz")] + [load_gz("books/2Cor.json.gz")] + [load_gz("books/Gal.json.gz")] + [load_gz("books/Eph.json.gz")] + [load_gz("books/Phil.json.gz")] + [load_gz("books/Col.json.gz")] + [load_gz("books/1Thess.json.gz")] + [load_gz("books/2Thess.json.gz")] + [load_gz("books/1Tim.json.gz")] + [load_gz("books/2Tim.json.gz")] + [load_gz("books/Titus.json.gz")] + [load_gz("books/Phlm.json.gz")] + [load_gz("books/Heb.json.gz")] + [load_gz("books/Jas.json.gz")] + [load_gz("books/1Pet.json.gz")] + [load_gz("books/2Pet.json.gz")] + [load_gz("books/1John.json.gz")] + [load_gz("books/2John.json.gz")] + [load_gz("books/3John.json.gz")] + [load_gz("books/Jude.json.gz")] + [load_gz("books/Rev.json.gz")] for w in words(bk)}
        self.assertEqual(set(), used - set(GLOSSES))
        self.assertEqual(set(), set(GLOSSES) - used)

    def test_own_ids_are_ezek_suffixed_and_reused_rows_carry_no_own_copy(self):
        own = {gid for gid in GLOSSES if gid.endswith("_ezek")}
        self.assertEqual(1204, len(own))
        ezek_ids = {w["glossId"] for w in words(EZEK)}
        self.assertEqual(5043, len(ezek_ids))
        self.assertEqual(own, {gid for gid in ezek_ids if gid.endswith("_ezek")})
        earlier_ids = {w["glossId"] for bk in EARLIER for w in words(bk)}
        self.assertEqual(set(), own & earlier_ids)
        self.assertEqual(3839, len(ezek_ids - own))
        reused = [r for r in DRAFT["rows"] if r["stubStatus"] == "reused_from_earlier_books"]
        new = [r for r in DRAFT["rows"] if r["stubStatus"] == "new_curated_ezek"]
        self.assertEqual((3839, 1204), (len(reused), len(new)))
        self.assertEqual(set(), {r["glossKey"] for r in reused if r["glossKey"].endswith("_ezek")})
        self.assertEqual(earlier_ids & ezek_ids, {T for r in reused for T in {TOKENS[x]["glossId"] for x in r["tokenRefs"].split()}})
        for r in reused:
            for x in r["tokenRefs"].split():
                self.assertEqual(r["glossKey"], TOKENS[x]["glossId"], (r["glossKey"], x))
                self.assertIn(TOKENS[x]["glossId"], earlier_ids, x)
        for r in new:
            self.assertTrue(r["glossKey"].endswith("_ezek"), r["glossKey"])
            for x in r["tokenRefs"].split():
                self.assertEqual(r["glossKey"], TOKENS[x]["glossId"], (r["glossKey"], x))
        verse_bound = {gid for gid in earlier_ids if GLOSSES[gid]["source"] in B.VERSE_BOUND_SOURCES}
        self.assertEqual(set(), verse_bound & ezek_ids)

    def test_homograph_traps(self):
        for ref, (gid, primary) in TRAPS.items():
            self.assertEqual(gid, TOKENS[ref]["glossId"], ref)
            self.assertEqual(primary, GLOSSES[gid]["primary"], ref)
        porta = [ref for ref, w in TOKENS.items() if w["la"].lower() == "porta"]
        self.assertEqual(26, len(porta))
        self.assertEqual({"curated:porta", "curated:porta_ezek"}, {TOKENS[r]["glossId"] for r in porta})

    def test_hebrew_check_notes_and_sources(self):
        applied = [g for g in GLOSSES.values() if g.get("source") == B.EZEKIEL_HEBREW_SOURCE]
        self.assertEqual(47, len(applied))
        heb_rows = [r for r in DRAFT["rows"] if r.get("hebrewCheck") == "applied"]
        self.assertEqual(47, len(heb_rows))
        self.assertEqual(73, sum(len(r["tokenRefs"].split()) for r in heb_rows))
        noted = [r for r in DRAFT["rows"] if "Hebrew check:" in (r.get("note") or "")]
        self.assertEqual(96, len(noted))
        self.assertEqual(126, sum(len(r["tokenRefs"].split()) for r in noted))
        self.assertEqual(1773, sum(g["source"].endswith("Hebrew check") for g in GLOSSES.values()))
        self.assertEqual(2019, sum("Hebrew check:" in (g.get("note") or "") for g in GLOSSES.values()))
        self.assertEqual("of the LORD (YHWH)", GLOSSES["curated:domini_2_isa"]["primary"])
        self.assertIn("Hebrew has Elohim", GLOSSES[TOKENS["9.3#2"]["glossId"]].get("note") or "")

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
        self.assertEqual(228, len(fp))
        self.assertEqual(23, len(FP_EXEMPT_PSUBJ))
        for ref in sorted(FP_EXEMPT_PSUBJ):
            g = GLOSSES[TOKENS[ref]["glossId"]]
            self.assertNotEqual("Future perfect.", g.get("note") or "", ref)
            self.assertNotIn("will have", g["primary"].lower(), ref)
        lepra = [(ref, w["glossId"]) for ref, w in TOKENS.items() if "lepr" in (w["lemmaId"] or "")]
        self.assertEqual([], lepra)
        leaks = []
        for gid, g in GLOSSES.items():
            if not gid.endswith("_ezek"):
                continue
            for field in ("primary", "note", "definition"):
                val = g.get(field) or ""
                if user_notes.DRAFT_OR_AGENT_WORDS.search(val):
                    leaks.append((gid, field, val))
                self.assertNotIn("skin disease", val.lower(), (gid, field, val))
        self.assertEqual([], leaks)

    def test_this_file_has_no_comments(self):
        src = Path(__file__).read_bytes()
        comments = [t for t in tokenize.tokenize(io.BytesIO(src).readline) if t.type == tokenize.COMMENT]
        self.assertEqual([], comments)


if __name__ == "__main__":
    unittest.main()
