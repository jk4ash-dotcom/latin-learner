import csv
import gzip
import hashlib
import io
import json
import re
import subprocess
import sys
import tokenize
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "pipeline"))
import build_genesis_pack as B
import user_notes

ASSETS = ROOT / "app" / "src" / "main" / "assets" / "data"
REPORTS = ROOT / "reports"
DATA = ROOT / "tools" / "pipeline" / "data"
CATALOG = json.loads((ASSETS / "catalog.json").read_text(encoding="utf-8"))
GLOSSES = json.loads(gzip.decompress((ASSETS / "glosses.json.gz").read_bytes()))
DRBO_FILE = json.loads(B.DRBO_DOUAY.read_text(encoding="utf-8"))
DRBO = DRBO_FILE["verses"]
SOURCES_MD = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
BASE = "05c39b64118f592cbe4d939d5a7662c94bacc36d"
EARLIER = [
    "Gen", "Exo", "Lev", "Num", "Deut", "Josh", "Judg", "Ruth", "1Sam", "2Sam",
    "1Kgs", "2Kgs", "1Chr", "2Chr", "Ezra", "Neh", "Tob", "Jdt", "Esth", "Job",
    "Ps", "Prov", "Eccl", "Song", "Wis", "Sir", "Isa", "Jer", "Lam", "Bar",
    "Ezek", "Dan", "Hos", "Joel", "Amos", "Obad", "Jonah", "Mic", "Nah", "Hab",
    "Zeph", "Hag", "Zech", "Mal", "1Macc", "2Macc", "Matt", "Mark", "Luke", "John",
    "Acts", "Rom", "1Cor", "2Cor", "Gal",
]

BOOKS = {
    "Eph": {
        "name": "ephesians",
        "report": "pack_ephesians.json",
        "title": "Ephesians",
        "division": "Pauline Epistles",
        "order": 55,
        "chapters": 6,
        "verses": 155,
        "tokens": 2150,
        "distinct": 882,
        "curated": 2146,
        "whitaker": 4,
        "reused": 763,
        "new": 138,
        "rows": 901,
        "greek_checks": 19,
        "meta_gaps": 0,
        "sha": "f0398b24f5b0425614fba56de22284e33263fbc9478ea0c8aefaf3a8ca56ac95",
    },
    "Phil": {
        "name": "philippians",
        "report": "pack_philippians.json",
        "title": "Philippians",
        "division": "Pauline Epistles",
        "order": 56,
        "chapters": 4,
        "verses": 104,
        "tokens": 1558,
        "distinct": 691,
        "curated": 1553,
        "whitaker": 5,
        "reused": 596,
        "new": 104,
        "rows": 700,
        "greek_checks": 18,
        "meta_gaps": 0,
        "sha": "060c22382e10a7cce5cb8bda528325b2e5ca36fa482bbd8ee671c5ae9482fef7",
    },
    "Col": {
        "name": "colossians",
        "report": "pack_colossians.json",
        "title": "Colossians",
        "division": "Pauline Epistles",
        "order": 57,
        "chapters": 4,
        "verses": 95,
        "tokens": 1464,
        "distinct": 669,
        "curated": 1464,
        "whitaker": 0,
        "reused": 581,
        "new": 106,
        "rows": 687,
        "greek_checks": 21,
        "meta_gaps": 0,
        "sha": "bc4d4265e7b4b16ef4c149411fc4c07b2a96c795a6dc409f52f7efbb0e78eb67",
    },
    "1Thess": {
        "name": "1thessalonians",
        "report": "pack_1thess.json",
        "title": "1 Thessalonians",
        "division": "Pauline Epistles",
        "order": 58,
        "chapters": 5,
        "verses": 89,
        "tokens": 1404,
        "distinct": 555,
        "curated": 1403,
        "whitaker": 1,
        "reused": 495,
        "new": 68,
        "rows": 563,
        "greek_checks": 13,
        "meta_gaps": 5,
        "sha": "f5a8ae1cc11e10999ad98adf7ef343649338d78b88469d8e83b3abb7e317554d",
    },
    "2Thess": {
        "name": "2thessalonians",
        "report": "pack_2thess.json",
        "title": "2 Thessalonians",
        "division": "Pauline Epistles",
        "order": 59,
        "chapters": 3,
        "verses": 47,
        "tokens": 751,
        "distinct": 375,
        "curated": 751,
        "whitaker": 0,
        "reused": 327,
        "new": 55,
        "rows": 382,
        "greek_checks": 12,
        "meta_gaps": 1,
        "sha": "85276058aab7a14b89e9110424ec080d1d73071180b7a40ffccb98e21e6ca9c7",
    },
    "1Tim": {
        "name": "1timothy",
        "report": "pack_1tim.json",
        "title": "1 Timothy",
        "division": "Pauline Epistles",
        "order": 60,
        "chapters": 6,
        "verses": 113,
        "tokens": 1591,
        "distinct": 818,
        "curated": 1589,
        "whitaker": 2,
        "reused": 656,
        "new": 168,
        "rows": 824,
        "greek_checks": 16,
        "meta_gaps": 0,
        "sha": "f3fe4f9faf890b0827bedaf90a155ace21b63c30b855025efb0011428e5bd6b0",
    },
    "2Tim": {
        "name": "2timothy",
        "report": "pack_2tim.json",
        "title": "2 Timothy",
        "division": "Pauline Epistles",
        "order": 61,
        "chapters": 4,
        "verses": 83,
        "tokens": 1170,
        "distinct": 647,
        "curated": 1170,
        "whitaker": 0,
        "reused": 524,
        "new": 133,
        "rows": 657,
        "greek_checks": 18,
        "meta_gaps": 0,
        "sha": "fba5bc05035c2ba245eb7ff8a4f19de5b117174810b325497294f41ad2fe49a6",
    },
    "Titus": {
        "name": "titus",
        "report": "pack_titus.json",
        "title": "Titus",
        "division": "Pauline Epistles",
        "order": 62,
        "chapters": 3,
        "verses": 46,
        "tokens": 663,
        "distinct": 396,
        "curated": 659,
        "whitaker": 4,
        "reused": 338,
        "new": 63,
        "rows": 401,
        "greek_checks": 11,
        "meta_gaps": 0,
        "sha": "37b9cec93f6a414f5269e2eef65af88c3af5b82c1acc3bf2bf233c644915ac9b",
    },
    "Phlm": {
        "name": "philemon",
        "report": "pack_philemon.json",
        "title": "Philemon",
        "division": "Pauline Epistles",
        "order": 63,
        "chapters": 1,
        "verses": 25,
        "tokens": 322,
        "distinct": 192,
        "curated": 320,
        "whitaker": 2,
        "reused": 170,
        "new": 25,
        "rows": 195,
        "greek_checks": 5,
        "meta_gaps": 0,
        "sha": "e455aee7e3a756530c9b34bac27e4d0f0787c736509785c9b749afc02692061a",
    },
}

PACKS = {osis: json.loads(gzip.decompress((ASSETS / "books" / f"{osis}.json.gz").read_bytes())) for osis in EARLIER + list(BOOKS.keys())}
ROWS = {osis: json.loads((DATA / f"{spec['name']}_scriba_final.json").read_text(encoding="utf-8"))["rows"] for osis, spec in BOOKS.items()}
TOKENS = {osis: {f"{v['chapter']}.{v['verse']}#{i}": w for v in PACKS[osis]["verses"] for i, w in enumerate(v["words"])} for osis in BOOKS}

OT_FOREIGN_BOOK_RE = re.compile(
    r"\b(Gen|Genesis|Exod|Exo|Exodus|Lev|Leviticus|Num|Numbers|Deut|Deu|Deuteronomy|Jos|Josh|Joshua|Judg|Judges|Ruth|1\s*Sam|2\s*Sam|Sam|Samuel|1\s*Kgs|2\s*Kgs|3\s*Kgs|4\s*Kgs|Kgs|Kings|1\s*Chr|2\s*Chr|Chr|Chronicles|1\s*Par|2\s*Par|Ezra|Esdr|Esdras|Neh|Nehemiah|Tob|Tobit|Tobias|Jdt|Judith|Esth|Esther|Job|Ps|Psa|Psalm|Psalms|Prov|Proverbs|Eccl|Ecclesiastes|Cant|Canticle|Wis|Wisdom|Sir|Sirach|Ecclus|Isa|Isaiah|Isaias|Jer|Jeremiah|Jeremias|Lam|Lamentations|Bar|Baruch|Ezek|Ezekiel|Ezechiel|Dan|Daniel|Hos|Hosea|Osee|Joel|Amos|Obad|Obadiah|Abdias|Jonah|Jonas|Mic|Micah|Micheas|Nah|Nahum|Hab|Habakkuk|Habacuc|Zeph|Zephaniah|Sophonias|Hag|Haggai|Aggeus|Zech|Zechariah|Zacharias|Mal|Malachi|Malachias|1\s*Macc|2\s*Macc|Macc|Maccabees|Machabees|Matt|Matthew|Mark|Luke|John|Acts|Rom|Romans|1\s*Cor|2\s*Cor|Corinthians|Gal|Galatians)\b"
)
VERSE_REF_RE = re.compile(r"\b\d+:\d+\b")
OT_TERM_RE = re.compile(r"\b(Hebrew|Aramaic|LXX|MT|Septuagint|Masoretic|Urim|Thummim|YHWH|Tetragrammaton)\b", re.I)


def surface_tokens(osis, predicate):
    return [(ref, w) for ref, w in TOKENS[osis].items() if predicate(w["la"])]


class NtPaulRestPackTest(unittest.TestCase):
    def test_catalog_totals_and_book_metadata(self):
        self.assertEqual("0.1.73-poc", CATALOG["version"])
        self.assertEqual("0.1.73-poc", B.PACK_VERSION)
        self.assertEqual(73, len(CATALOG["books"]))
        self.assertEqual(73, CATALOG["totals"]["books"])
        self.assertEqual(35809, CATALOG["totals"]["verses"])
        self.assertEqual(62585, CATALOG["totals"]["glosses"])
        self.assertEqual(612226, CATALOG["totals"]["glossHits"])
        self.assertEqual(594471, CATALOG["totals"]["glossCurated"])
        self.assertEqual(0, CATALOG["totals"]["glossStubs"])
        self.assertEqual(0, CATALOG["totals"]["phoneticPending"])
        self.assertEqual(177, CATALOG["totals"]["englishGaps"])
        self.assertEqual(len(GLOSSES), CATALOG["totals"]["glosses"])
        for osis, spec in BOOKS.items():
            entry = CATALOG["books"][spec["order"]]
            self.assertEqual(osis, entry["osis"])
            self.assertEqual(spec["title"], entry["title"])
            self.assertEqual(spec["division"], entry["division"])
            self.assertEqual(spec["order"], entry["order"])
            self.assertEqual(spec["chapters"], entry["chapters"])
            self.assertEqual(spec["verses"], entry["verses"])
            report = json.loads((REPORTS / spec["report"]).read_text(encoding="utf-8"))
            self.assertEqual(spec["tokens"], report["tokens"])
            self.assertEqual(spec["distinct"], report["distinctWords"])
            self.assertEqual(spec["curated"], report["curatedTokens"])
            self.assertEqual(spec["whitaker"], report["whitakerTokens"])
            self.assertEqual(spec["reused"], report["scribaRowsOnEarlierIds"])
            self.assertEqual(spec["new"], report["newGlossEntries"])
            self.assertEqual(0, report["glossStubTokens"])
            self.assertEqual(0, report["phoneticPending"])
            self.assertEqual(spec["meta_gaps"], report["metaGaps"])

    def test_scriba_final_pins_and_reuse_maps(self):
        for osis, spec in BOOKS.items():
            raw = (DATA / f"{spec['name']}_scriba_final.json").read_bytes()
            self.assertEqual(spec["sha"], hashlib.sha256(raw).hexdigest())
            self.assertEqual(spec["rows"], len(ROWS[osis]))
            csv_path = DATA / f"{spec['name']}_key_reuse_map.csv"
            self.assertNotIn(b"\r", csv_path.read_bytes())
            with csv_path.open("r", encoding="utf-8", newline="") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(spec["reused"], len(rows))
            keys = [r["new glossKey"] for r in rows]
            self.assertEqual(keys, sorted(keys))
            self.assertTrue(all(r["same wording"] == "False" for r in rows))

    def test_drbo_parity_and_sources_md_vendor_shas(self):
        self.assertEqual(1334, len(DRBO_FILE["pages"]))
        self.assertEqual(B.DRBO_DOUAY_SHA256, hashlib.sha256(B.DRBO_DOUAY.read_bytes()).hexdigest())
        for osis, spec in BOOKS.items():
            verses = PACKS[osis]["verses"]
            self.assertEqual(spec["verses"], len(verses))
            joined = B.DOUAY_JOINED.get(osis, {})
            drbo_src = B.DOUAY_DRBO_SOURCES.get(osis, {})
            for v in verses:
                key = (v["chapter"], v["verse"])
                if key in joined:
                    self.assertEqual("", v["english"]["text"])
                    continue
                sc, sv = drbo_src.get(key, key)
                self.assertEqual(DRBO[f"{osis}.{sc}.{sv}"], v["english"]["text"])
        for osis, spec in BOOKS.items():
            for rel in (
                f"vendor/open-bibles/lat-clementine-{spec['name']}.usfx.xml",
                f"vendor/open-bibles/eng-dra-{spec['name']}.zefania.xml",
            ):
                digest = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
                self.assertIn(digest, SOURCES_MD, rel)

    def test_earlier_books_and_glosses_untouched_against_base(self):
        rev = subprocess.run(["git", "-C", str(ROOT), "cat-file", "-e", f"{BASE}^{{commit}}"], capture_output=True)
        self.assertEqual(0, rev.returncode, f"Base commit {BASE} must be present in git history")
        for osis in EARLIER:
            old_bytes = subprocess.check_output(["git", "-C", str(ROOT), "show", f"{BASE}:app/src/main/assets/data/books/{osis}.json.gz"])
            cur_bytes = (ASSETS / "books" / f"{osis}.json.gz").read_bytes()
            self.assertEqual(old_bytes, cur_bytes, osis)
        old_glosses = json.loads(gzip.decompress(subprocess.check_output(["git", "-C", str(ROOT), "show", f"{BASE}:app/src/main/assets/data/glosses.json.gz"])))
        self.assertEqual(60271, len(old_glosses))
        for gid, entry in old_glosses.items():
            self.assertEqual(entry, GLOSSES.get(gid), gid)

    def test_no_ot_or_foreign_note_or_source_leaks(self):
        self.assertIsNotNone(OT_TERM_RE.search("see LXX here"))
        self.assertIsNotNone(OT_FOREIGN_BOOK_RE.search("in Lev 19"))
        old_glosses = json.loads(gzip.decompress(subprocess.check_output(["git", "-C", str(ROOT), "show", f"{BASE}:app/src/main/assets/data/glosses.json.gz"])))
        for osis in BOOKS:
            used_ids = {w["glossId"] for w in TOKENS[osis].values()}
            for gid in used_ids:
                g = GLOSSES[gid]
                note = g.get("note") or ""
                primary = g.get("primary") or ""
                source = g.get("source") or ""
                self.assertNotIn("is Absent", note, gid)
                self.assertNotIn("is Absent", primary, gid)
                self.assertIsNone(OT_TERM_RE.search(source), (osis, gid, source))
                if gid != "curated:hebraeus":
                    self.assertIsNone(OT_TERM_RE.search(note), (osis, gid, note))
                    self.assertIsNone(OT_TERM_RE.search(primary), (osis, gid, primary))
                if gid in old_glosses:
                    self.assertNotIn("Greek check", note, (osis, gid, note))
                    self.assertNotIn("Greek check", source, (osis, gid, source))
                    self.assertIsNone(OT_FOREIGN_BOOK_RE.search(note), (osis, gid, note))
                    self.assertIsNone(VERSE_REF_RE.search(note), (osis, gid, note))

    def test_preflight_catches_and_regressions(self):
        expected = {
            "curated:saluta_2tim": "greet!",
            "curated:doctrinis_1tim": "doctrines, teachings",
            "curated:infideli_1tim": "than an unbeliever",
            "curated:operans_2tim": "working, doing",
            "curated:placentes_eph": "pleasing",
            "curated:sacramenti_eph": "of the mystery, sacrament",
            "curated:sacramentum_eph": "mystery, sacrament",
            "curated:auderent_phil": "they might dare, be bold",
            "curated:germane_phil": "sincere, true",
            "curated:expolians_col": "despoiling, stripping",
            "curated:expoliantes_col": "stripping off",
            "curated:legatis_col": "you (pl.) may read",
            "curated:conservo_col": "fellow servant",
            "curated:integer_1thess": "whole, entire",
            "curated:passuros_1thess": "about to suffer",
            "curated:circumveniat_1thess": "he may circumvent, defraud",
            "curated:inquiete_2thess": "disorderly, restlessly",
            "curated:missam_2thess": "sent",
            "curated:hospitalem_1tim": "hospitable",
            "curated:vivo_c6v17_1tim": "living",
            "curated:avia_2tim": "grandmother",
            "curated:commone_2tim": "put in mind!, remind!",
            "curated:convivemus_2tim": "we shall live with",
            "curated:gravitate_titus": "gravity, dignity",
            "curated:volueram_phlm": "I had wished, would have wished",
            "curated:salutem_phil": "salvation",
            "curated:crucem_eph": "cross",
            "curated:cruci_col": "to the cross",
            "curated:fornicariis_1tim": "for fornicators",
            "curated:confundatur_2thess": "he may be ashamed",
            "curated:confundor_2tim": "I am ashamed",
            "curated:continentes_phil": "holding fast, holding forth",
            "curated:recipiet_eph": "shall receive",
        }
        for gid, prim in expected.items():
            self.assertEqual(prim, GLOSSES[gid]["primary"], gid)
        for osis in BOOKS:
            for ref, w in surface_tokens(osis, lambda s: s.lower() == "est"):
                self.assertNotEqual("curated:est_was", w["glossId"], (osis, ref))
            for ref, w in surface_tokens(osis, lambda s: s.lower() in ("gratia", "gratiam")):
                self.assertNotIn(w["glossId"], ("curated:gratia_2sam", "curated:gratiam_num"), (osis, ref))
            for ref, w in surface_tokens(osis, lambda s: s.lower() in ("fide", "fidei", "fidem", "fides")):
                self.assertNotIn(w["glossId"], ("curated:fide_4kgs", "curated:fidei", "curated:fidem_1sam", "curated:fides_sir"), (osis, ref))
            for ref, w in surface_tokens(osis, lambda s: s.lower() == "doctrinam"):
                self.assertNotEqual("curated:exo_doctrinam_r22_job", w["glossId"], (osis, ref))
            for ref, w in surface_tokens(osis, lambda s: s.lower() == "loquimur"):
                self.assertNotEqual("curated:loquimur_john", w["glossId"], (osis, ref))
            for ref, w in surface_tokens(osis, lambda s: s.lower() == "desit"):
                self.assertNotEqual("curated:desit_ps", w["glossId"], (osis, ref))
            for ref, w in surface_tokens(osis, lambda s: s.lower().startswith("domin")):
                g = GLOSSES[w["glossId"]]
                self.assertNotIn("YHWH", g.get("primary") or "", (osis, ref))
                self.assertNotIn("YHWH", g.get("note") or "", (osis, ref))

    def test_greek_check_counts_hygiene_and_zero_comments_or_bs(self):
        for osis, spec in BOOKS.items():
            src = f"curated Biblical Latin ({spec['title']}); Greek check"
            gc = [g for g in GLOSSES.values() if g.get("source") == src]
            self.assertEqual(spec["greek_checks"], len(gc), osis)
        for gid, g in GLOSSES.items():
            for field in ("primary", "note"):
                txt = g.get(field) or ""
                self.assertIsNone(user_notes.DRAFT_OR_AGENT_WORDS.search(txt), (gid, field, txt))
                self.assertFalse(any(ord(c) < 0x20 or ord(c) == 0x7F for c in txt), (gid, field, txt))
        self_src = Path(__file__).read_text(encoding="utf-8")
        comments = [tok for tok in tokenize.generate_tokens(io.StringIO(self_src).readline) if tok.type == tokenize.COMMENT]
        self.assertEqual([], comments)
        for test_file in (ROOT / "tools" / "pipeline").glob("test_*.py"):
            self.assertNotIn(b"\x08", test_file.read_bytes(), test_file.name)

    def test_r2_critic_fixes(self):
        self.assertTrue(CATALOG["navOrder"].endswith("1 Corinthians, 2 Corinthians, Galatians, Ephesians, Philippians, Colossians, 1 Thessalonians, 2 Thessalonians, 1 Timothy, 2 Timothy, Titus, Philemon, Hebrews, James, 1 Peter, 2 Peter, 1 John, 2 John, 3 John, Jude, Revelation)"))
        token_checks = {
            ("Eph", "Eph.2.21", 3): ("curated:aedificatio_eph", "building"),
            ("Eph", "Eph.4.12", 7): ("curated:aedificationem_eph", "edifying, edification"),
            ("Eph", "Eph.4.16", 21): ("curated:aedificationem_eph", "edifying, edification"),
            ("Eph", "Eph.4.29", 13): ("curated:aedificationem_eph", "edifying, edification"),
            ("Eph", "Eph.2.2", 11): ("curated:aeris_eph", "of the air"),
            ("1Thess", "1Thess.4.17", 15): ("curated:aera_1thess", "air"),
            ("Phlm", "Phlm.1.22", 11): ("curated:donari_phlm", "to be given, granted"),
            ("Eph", "Eph.4.28", 19): ("curated:patienti_eph", "suffering, in need"),
            ("1Thess", "1Thess.4.11", 12): ("curated:operemini_1thess", "you (pl.) should work"),
            ("Titus", "Titus.1.9", 14): ("curated:sana_titus", "sound"),
            ("1Tim", "1Tim.6.3", 6): ("curated:acquiescit_1tim", "consents, agrees"),
            ("Eph", "Eph.5.20", 1): ("curated:agentes_eph", "giving (thanks)"),
            ("Col", "Col.1.12", 1): ("curated:agentes_eph", "giving (thanks)"),
            ("Col", "Col.3.17", 15): ("curated:agentes_eph", "giving (thanks)"),
            ("2Thess", "2Thess.3.11", 11): ("curated:agentes_2thess", "acting, meddling"),
            ("Titus", "Titus.3.3", 17): ("curated:agentes_titus", "living"),
            ("2Tim", "2Tim.4.14", 1): ("curated:aerarius_2tim", "coppersmith"),
            ("2Tim", "2Tim.2.10", 9): ("curated:consequantur_2tim", "they may obtain"),
            ("1Tim", "1Tim.1.19", 4): ("curated:conscientiam_1tim", "conscience"),
            ("1Tim", "1Tim.4.2", 8): ("curated:conscientiam_1tim", "conscience"),
            ("Eph", "Eph.2.2", 19): ("curated:diffidentiae_eph", "unbelief"),
            ("Eph", "Eph.5.6", 13): ("curated:diffidentiae_eph", "unbelief"),
            ("1Tim", "1Tim.2.2", 16): ("curated:pietate_1tim", "piety, godliness"),
            ("1Tim", "1Tim.5.18", 2): ("curated:scriptura_1tim", "scripture"),
            ("2Tim", "2Tim.3.16", 1): ("curated:scriptura_1tim", "scripture"),
            ("2Tim", "2Tim.1.6", 7): ("curated:gratiam_c1v6_2tim", "grace"),
            ("Eph", "Eph.1.1", 8): ("curated:sanctis_eph", "saints"),
            ("Eph", "Eph.3.5", 12): ("curated:sanctis_c3v5_eph", "holy"),
            ("Phil", "Phil.1.1", 7): ("curated:sanctis_eph", "saints"),
            ("Col", "Col.1.2", 4): ("curated:sanctis_eph", "saints"),
            ("1Thess", "1Thess.3.13", 21): ("curated:sanctis_eph", "saints"),
            ("2Thess", "2Thess.1.10", 4): ("curated:sanctis_eph", "saints"),
            ("1Tim", "1Tim.3.3", 9): ("curated:cupidum_1tim", "covetous, greedy"),
            ("Titus", "Titus.1.7", 20): ("curated:cupidum_1tim", "covetous, greedy"),
            ("Phil", "Phil.1.18", 4): ("curated:modo_phil", "means, way"),
            ("2Thess", "2Thess.2.3", 5): ("curated:modo_2thess", "means, way"),
            ("Eph", "Eph.5.5", 14): ("curated:servitus_eph", "service"),
            ("Col", "Col.3.5", 18): ("curated:servitus_c3v5_col", "service"),
            ("Eph", "Eph.6.15", 1): ("curated:calceati_eph", "shod"),
            ("Phil", "Phil.2.20", 7): ("curated:affectione_phil", "affection"),
            ("2Tim", "2Tim.3.3", 1): ("curated:affectione_phil", "affection"),
            ("Col", "Col.3.25", 8): ("curated:gessit_col", "did"),
            ("Eph", "Eph.6.9", 20): ("curated:acceptio_eph", "respect (of persons)"),
            ("Col", "Col.3.25", 13): ("curated:acceptio_eph", "respect (of persons)"),
            ("Eph", "Eph.4.8", 7): ("curated:duxit_eph", "led"),
            ("1Tim", "1Tim.5.9", 3): ("curated:minus_1tim", "less"),
            ("Eph", "Eph.2.11", 7): ("curated:gentes_eph", "Gentiles"),
            ("Eph", "Eph.3.1", 10): ("curated:gentibus_eph", "Gentiles"),
            ("Col", "Col.3.11", 3): ("curated:gentilis_col", "Gentile"),
            ("1Tim", "1Tim.2.7", 13): ("curated:gentium_1tim", "of the Gentiles"),
            ("2Tim", "2Tim.1.11", 10): ("curated:gentium_c1v11_2tim", "of the Gentiles"),
            ("Eph", "Eph.1.6", 11): ("curated:filio_c1v6_eph", "to the Son"),
            ("1Tim", "1Tim.1.1", 7): ("curated:salvatoris_1tim", "of the Saviour"),
            ("2Tim", "2Tim.1.10", 6): ("curated:salvatoris_1tim", "of the Saviour"),
            ("Titus", "Titus.1.3", 14): ("curated:salvatoris_1tim", "of the Saviour"),
            ("Titus", "Titus.2.11", 4): ("curated:salvatoris_c2v11_titus", "of the Saviour"),
        }
        for (osis, vid, idx), (expected_gid, expected_prim) in token_checks.items():
            verse = next(v for v in PACKS[osis]["verses"] if v["id"] == vid)
            w = verse["words"][idx]
            self.assertEqual(expected_gid, w["glossId"], (vid, idx))
            self.assertEqual(expected_prim, GLOSSES[w["glossId"]]["primary"], (vid, idx))
        def_checks = {
            "curated:adolescentiores_1tim": "adolescens;",
            "curated:cancer_2tim": "cancer;",
            "curated:comparticipes_eph": "comparticeps;",
            "curated:incontinentes_2tim": "incontinens;",
            "curated:inquietos_1thess": "inquietus;",
            "curated:notate_2thess": "noto;",
            "curated:patienti_eph": "patior;",
            "curated:principatibus_eph": "principatus;",
            "curated:sanguinem_c1v14_col": "sanguis; noun m. acc. sg.",
            "curated:presbyterum_1tim": "presbyter; noun m. acc. sg.",
        }
        for gid, prefix in def_checks.items():
            self.assertTrue((GLOSSES[gid].get("definition") or "").startswith(prefix), (gid, GLOSSES[gid].get("definition")))


if __name__ == "__main__":
    unittest.main()
