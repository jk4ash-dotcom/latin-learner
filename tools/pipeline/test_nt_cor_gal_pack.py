import csv
import gzip
import hashlib
import json
import re
import subprocess
import sys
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
BASE = "f9856a0efd096db80c09e40367f969c32725ee46"
EARLIER = [
    "Gen", "Exo", "Lev", "Num", "Deut", "Josh", "Judg", "Ruth", "1Sam", "2Sam",
    "1Kgs", "2Kgs", "1Chr", "2Chr", "Ezra", "Neh", "Tob", "Jdt", "Esth", "Job",
    "Ps", "Prov", "Eccl", "Song", "Wis", "Sir", "Isa", "Jer", "Lam", "Bar",
    "Ezek", "Dan", "Hos", "Joel", "Amos", "Obad", "Jonah", "Mic", "Nah", "Hab",
    "Zeph", "Hag", "Zech", "Mal", "1Macc", "2Macc", "Matt", "Mark", "Luke", "John",
    "Acts", "Rom",
]

BOOKS = {
    "1Cor": {
        "name": "1corinthians",
        "report": "pack_1cor.json",
        "title": "1 Corinthians",
        "division": "Pauline Epistles",
        "order": 52,
        "chapters": 16,
        "verses": 437,
        "tokens": 6445,
        "distinct": 1949,
        "curated": 6437,
        "whitaker": 8,
        "reused": 1536,
        "new": 471,
        "rows": 2007,
        "greek_checks": 60,
        "meta_gaps": 0,
        "sha": "d43a81ce31569d3f98d5f2b340e126827d7f4b5466db3192b10ffc2116265aa2",
    },
    "2Cor": {
        "name": "2corinthians",
        "report": "pack_2cor.json",
        "title": "2 Corinthians",
        "division": "Pauline Epistles",
        "order": 53,
        "chapters": 13,
        "verses": 255,
        "tokens": 4299,
        "distinct": 1454,
        "curated": 4287,
        "whitaker": 12,
        "reused": 1168,
        "new": 310,
        "rows": 1478,
        "greek_checks": 21,
        "meta_gaps": 0,
        "sha": "157a05eb86ce42ded7ef8b6d2ea6959c9a1a63521e82394edc80f90e9e3afc80",
    },
    "Gal": {
        "name": "galatians",
        "report": "pack_galatians.json",
        "title": "Galatians",
        "division": "Pauline Epistles",
        "order": 54,
        "chapters": 6,
        "verses": 149,
        "tokens": 2130,
        "distinct": 877,
        "curated": 2127,
        "whitaker": 3,
        "reused": 731,
        "new": 160,
        "rows": 891,
        "greek_checks": 14,
        "meta_gaps": 0,
        "sha": "7dc77acf3349480590761382fdac78ae259042b8fa259eb7c77b3cd5d1e090dc",
    },
}

PACKS = {osis: json.loads(gzip.decompress((ASSETS / "books" / f"{osis}.json.gz").read_bytes())) for osis in EARLIER + ["1Cor", "2Cor", "Gal"]}
ROWS = {osis: json.loads((DATA / f"{spec['name']}_scriba_final.json").read_text(encoding="utf-8"))["rows"] for osis, spec in BOOKS.items()}
TOKENS = {osis: {f"{v['chapter']}.{v['verse']}#{i}": w for v in PACKS[osis]["verses"] for i, w in enumerate(v["words"])} for osis in BOOKS}

OT_FOREIGN_BOOK_RE = re.compile(
    r"\b(Gen|Genesis|Exod|Exo|Exodus|Lev|Leviticus|Num|Numbers|Deut|Deu|Deuteronomy|Jos|Josh|Joshua|Judg|Judges|Ruth|1\s*Sam|2\s*Sam|Sam|Samuel|1\s*Kgs|2\s*Kgs|3\s*Kgs|4\s*Kgs|Kgs|Kings|1\s*Chr|2\s*Chr|Chr|Chronicles|1\s*Par|2\s*Par|Ezra|Esdr|Esdras|Neh|Nehemiah|Tob|Tobit|Tobias|Jdt|Judith|Esth|Esther|Job|Ps|Psa|Psalm|Psalms|Prov|Proverbs|Eccl|Ecclesiastes|Cant|Canticle|Wis|Wisdom|Sir|Sirach|Ecclus|Isa|Isaiah|Isaias|Jer|Jeremiah|Jeremias|Lam|Lamentations|Bar|Baruch|Ezek|Ezekiel|Ezechiel|Dan|Daniel|Hos|Hosea|Osee|Joel|Amos|Obad|Obadiah|Abdias|Jonah|Jonas|Mic|Micah|Micheas|Nah|Nahum|Hab|Habakkuk|Habacuc|Zeph|Zephaniah|Sophonias|Hag|Haggai|Aggeus|Zech|Zechariah|Zacharias|Mal|Malachi|Malachias|1\s*Macc|2\s*Macc|Macc|Maccabees|Machabees|Matt|Matthew|Mark|Luke|John|Acts|Rom|Romans)\b"
)
VERSE_REF_RE = re.compile(r"\b\d+:\d+\b")


def surface_tokens(osis, predicate):
    return [(ref, w) for ref, w in TOKENS[osis].items() if predicate(w["la"])]


class NtCorGalPackTest(unittest.TestCase):
    def test_catalog_totals_and_book_metadata(self):
        self.assertEqual("0.1.70-poc", CATALOG["version"])
        self.assertEqual("0.1.70-poc", B.PACK_VERSION)
        self.assertEqual(55, len(CATALOG["books"]))
        self.assertEqual(55, CATALOG["totals"]["books"])
        self.assertEqual(33913, CATALOG["totals"]["verses"])
        self.assertEqual(60238, CATALOG["totals"]["glosses"])
        self.assertEqual(580951, CATALOG["totals"]["glossHits"])
        self.assertEqual(563240, CATALOG["totals"]["glossCurated"])
        self.assertEqual(0, CATALOG["totals"]["glossStubs"])
        self.assertEqual(0, CATALOG["totals"]["phoneticPending"])
        self.assertEqual(169, CATALOG["totals"]["englishGaps"])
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
        self.assertEqual(1242, len(DRBO_FILE["pages"]))
        self.assertEqual(B.DRBO_DOUAY_SHA256, hashlib.sha256(B.DRBO_DOUAY.read_bytes()).hexdigest())
        for osis, spec in BOOKS.items():
            verses = PACKS[osis]["verses"]
            self.assertEqual(spec["verses"], len(verses))
            for v in verses:
                self.assertEqual(DRBO[v["id"]], v["english"]["text"])
        vendor_files = (
            "vendor/open-bibles/lat-clementine-1corinthians.usfx.xml",
            "vendor/open-bibles/eng-dra-1corinthians.zefania.xml",
            "vendor/open-bibles/lat-clementine-2corinthians.usfx.xml",
            "vendor/open-bibles/eng-dra-2corinthians.zefania.xml",
            "vendor/open-bibles/lat-clementine-galatians.usfx.xml",
            "vendor/open-bibles/eng-dra-galatians.zefania.xml",
        )
        for rel in vendor_files:
            digest = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
            self.assertIn(digest, SOURCES_MD)

    def test_earlier_books_and_glosses_untouched_against_base(self):
        rev = subprocess.run(["git", "-C", str(ROOT), "cat-file", "-e", f"{BASE}^{{commit}}"], capture_output=True)
        self.assertEqual(0, rev.returncode, f"Base commit {BASE} must be present in git history")
        for osis in EARLIER:
            old_bytes = subprocess.check_output(["git", "-C", str(ROOT), "show", f"{BASE}:app/src/main/assets/data/books/{osis}.json.gz"])
            cur_bytes = (ASSETS / "books" / f"{osis}.json.gz").read_bytes()
            self.assertEqual(old_bytes, cur_bytes, osis)
        old_glosses = json.loads(gzip.decompress(subprocess.check_output(["git", "-C", str(ROOT), "show", f"{BASE}:app/src/main/assets/data/glosses.json.gz"])))
        self.assertEqual(59297, len(old_glosses))
        for gid, entry in old_glosses.items():
            self.assertEqual(entry, GLOSSES.get(gid), gid)

    def test_no_ot_or_foreign_note_leaks_and_no_is_absent(self):
        old_glosses = json.loads(gzip.decompress(subprocess.check_output(["git", "-C", str(ROOT), "show", f"{BASE}:app/src/main/assets/data/glosses.json.gz"])))
        for osis in BOOKS:
            used_ids = {w['glossId'] for w in TOKENS[osis].values()}
            for gid in used_ids:
                g = GLOSSES[gid]
                note = g.get("note") or ""
                self.assertNotIn("is Absent", note, gid)
                if gid in old_glosses:
                    self.assertNotIn("Hebrew", note, (osis, gid, note))
                    self.assertNotIn("Aramaic", note, (osis, gid, note))
                    self.assertNotIn("Greek check", note, (osis, gid, note))
                    self.assertIsNone(OT_FOREIGN_BOOK_RE.search(note), (osis, gid, note))
                    self.assertIsNone(VERSE_REF_RE.search(note), (osis, gid, note))

    def test_logged_catches_and_critic_checklist_regressions(self):
        self.assertEqual("Silvanus", GLOSSES["curated:silvanum_2cor"]["primary"])
        self.assertEqual("teaching, doctrine", GLOSSES["curated:doctrinam_1cor"]["primary"])
        self.assertEqual("churches", GLOSSES["curated:ecclesiis_1cor"]["primary"])
        self.assertEqual("churches", GLOSSES["curated:ecclesiis_2cor"]["primary"])
        self.assertEqual("churches", GLOSSES["curated:ecclesiis_gal"]["primary"])
        self.assertEqual("Gentiles", GLOSSES["curated:gentiles_c12v13_1cor"]["primary"])
        self.assertEqual("Gentile", GLOSSES["curated:gentilis_gal"]["primary"])
        self.assertEqual("like a Gentile, in Gentile fashion", GLOSSES["curated:gentiliter_gal"]["primary"])
        self.assertEqual("justifies", GLOSSES["curated:justificat_gal"]["primary"])
        self.assertEqual("we may be justified", GLOSSES["curated:justificemur_gal"]["primary"])
        self.assertEqual("to the spirit", GLOSSES["curated:spiritui_2cor"]["primary"])
        self.assertEqual("to light", GLOSSES["curated:luci_2cor"]["primary"])
        self.assertEqual("fault, trespass", GLOSSES["curated:delicto_gal"]["primary"])
        self.assertEqual("Aquila", GLOSSES["curated:aquila_1cor"]["primary"])
        self.assertEqual("of Cephas, to Cephas (Peter)", GLOSSES["curated:cephae_1cor"]["primary"])
        self.assertEqual("Gaius (Caius)", GLOSSES["curated:caium_1cor"]["primary"])
        self.assertEqual("Crispus", GLOSSES["curated:crispum_1cor"]["primary"])
        self.assertEqual("of Fortunatus", GLOSSES["curated:fortunati_1cor"]["primary"])
        self.assertEqual("to the Greeks", GLOSSES["curated:graecis_1cor"]["primary"])
        self.assertEqual("Corinthians", GLOSSES["curated:corinthii_2cor"]["primary"])
        self.assertEqual("persons, faces", GLOSSES["curated:personis_2cor"]["primary"])
        self.assertEqual("I was in want, lacked", GLOSSES["curated:egerem_2cor"]["primary"])
        self.assertEqual("I withstood, resisted", GLOSSES["curated:restiti_gal"]["primary"])
        self.assertEqual("liberty, freedom", GLOSSES["curated:libertas_1cor"]["primary"])
        self.assertEqual("of the Lord, Lord's", GLOSSES["curated:dominicam_1cor"]["primary"])
        self.assertEqual("eat!", GLOSSES["curated:manducate_c11v24_1cor"]["primary"])
        self.assertEqual("relief, ease", GLOSSES["curated:remissio_2cor"]["primary"])
        for osis in BOOKS:
            for ref, w in surface_tokens(osis, lambda s: s.lower() == 'est'):
                self.assertNotEqual("curated:est_was", w["glossId"], (osis, ref))
            for ref, w in surface_tokens(osis, lambda s: s.lower() in ('gratia', 'gratiam')):
                self.assertNotIn(w["glossId"], ("curated:gratia_2sam", "curated:gratiam_num"), (osis, ref))
            for ref, w in surface_tokens(osis, lambda s: s.lower() in ('fide', 'fidei', 'fidem', 'fides')):
                self.assertNotIn(w["glossId"], ("curated:fide_4kgs", "curated:fidei", "curated:fidem_1sam", "curated:fides_sir"), (osis, ref))

    def test_greek_check_counts_and_hygiene(self):
        for osis, spec in BOOKS.items():
            src = f"curated Biblical Latin ({spec['title']}); Greek check"
            gc = [g for g in GLOSSES.values() if g.get("source") == src]
            self.assertEqual(spec["greek_checks"], len(gc), osis)
        for gid, g in GLOSSES.items():
            for field in ("primary", "note"):
                txt = g.get(field) or ""
                self.assertIsNone(user_notes.DRAFT_OR_AGENT_WORDS.search(txt), (gid, field, txt))


if __name__ == "__main__":
    unittest.main()
