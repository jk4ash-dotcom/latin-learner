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
        "reused": 1526,
        "new": 482,
        "rows": 2008,
        "greek_checks": 60,
        "meta_gaps": 0,
        "sha": "ade950fb8dcb094413a8d3442119e5bd5e4092753cb95ca36bf8e8aa6b2b0249",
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
        "reused": 1155,
        "new": 323,
        "rows": 1478,
        "greek_checks": 21,
        "meta_gaps": 0,
        "sha": "6af9ef8dab165d5e97b447c431cb34bb9c3cdedca5241f1e07ea6f0f9f0d06fa",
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
        "reused": 722,
        "new": 169,
        "rows": 891,
        "greek_checks": 14,
        "meta_gaps": 0,
        "sha": "84635e30a143c7c70e23a910fff415fb8a2bc718949ffd8cc263fc5272b99597",
    },
}

PACKS = {osis: json.loads(gzip.decompress((ASSETS / "books" / f"{osis}.json.gz").read_bytes())) for osis in EARLIER + ["1Cor", "2Cor", "Gal", "Eph", "Phil", "Col", "1Thess", "2Thess", "1Tim", "2Tim", "Titus", "Phlm"]}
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
                source = g.get("source") or ""
                self.assertNotIn("is Absent", note, gid)
                self.assertNotIn("Hebrew", source, (osis, gid, source))
                self.assertNotIn("Aramaic", source, (osis, gid, source))
                if gid in old_glosses:
                    self.assertNotIn("Hebrew", note, (osis, gid, note))
                    self.assertNotIn("Aramaic", note, (osis, gid, note))
                    self.assertNotIn("Greek check", note, (osis, gid, note))
                    self.assertNotIn("Greek check", source, (osis, gid, source))
                    self.assertNotIn("Septuagint", source, (osis, gid, source))
                    self.assertNotIn("LXX", source, (osis, gid, source))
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


    def test_r2_critic_fixes(self):
        expected = {
            "1Cor": {
                "7.11#4": "unmarried",
                "7.34#2": "unmarried",
                "1.7#4": "is lacking",
                "13.3#16": "I may burn",
                "6.13#15": "for fornication",
                "9.7#13": "eats",
                "11.28#9": "let him eat",
                "12.23#2": "we think",
                "14.10#3": "for example",
                "15.37#13": "for example",
                "9.11#11": "we may reap",
                "9.6#9": "of working",
                "7.5#18": "may tempt",
                "10.13#14": "to be tempted",
                "2.13#15": "comparing",
                "16.16#8": "working together",
                "2.16#6": "may instruct",
                "1.22#4": "they ask for",
                "4.14#2": "I may shame",
                "7.9#4": "they contain (themselves)",
                "6.12#2": "are lawful",
                "10.23#2": "are lawful",
                "4.3#8": "I be judged",
                "6.16#5": "to a harlot",
                "5.7#6": "lump, paste",
                "12.10#6": "discerning",
                "1.17#5": "to baptize",
                "2.4#17": "of power",
                "10.27#4": "of unbelievers",
                "7.5#11": "to prayer",
                "2.6#2": "we speak",
                "2.7#1": "we speak",
                "2.13#2": "we speak",
                "2.1#7": "I came",
                "5.13#11": "yourselves",
                "1.24#0": "them",
                "15.42#4": "is sown",
                "15.44#0": "is sown",
                "9.11#4": "we sowed",
                "15.36#3": "you sow",
                "14.35#9": "shameful",
                "11.6#8": "shameful",
                "2.14#19": "spiritually",
                "4.15#4": "of pedagogues, tutors",
                "6.9#11": "fornicators",
                "9.2#12": "apostolate",
            },
            "2Cor": {
                "1.23#19": "your",
                "10.2#11": "to be bold, dare",
                "6.11#2": "is open",
                "7.3#13": "to die together",
                "13.5#1": "try! (test)",
                "2.7#5": "you (pl.) may forgive",
                "2.10#10": "I forgave, pardoned",
                "2.10#13": "I forgave, pardoned",
                "12.13#16": "forgive! pardon! (pl.)",
                "5.18#6": "reconciled",
                "5.19#7": "reconciling",
                "5.19#19": "of reconciliation",
                "1.11#20": "may be given (thanks)",
                "6.1#8": "you (pl.) may receive",
                "11.4#23": "you (pl.) received",
                "12.11#5": "you (pl.) compelled",
                "10.12#18": "comparing",
                "10.12#5": "to compare",
                "2.11#2": "we be overreached, cheated",
                "7.2#7": "we overreached, cheated",
                "12.17#8": "I overreached, cheated",
                "5.4#12": "to be unclothed",
                "10.14#13": "we came, reached",
                "4.8#10": "we are destitute, forsaken",
                "12.20#25": "detractions, slander",
                "6.6#14": "feigned",
                "4.7#10": "of power",
                "4.4#7": "of unbelievers",
                "2.17#19": "we speak",
                "4.13#19": "we speak",
                "12.19#11": "we speak",
                "1.23#12": "I came",
                "9.6#5": "sows",
                "9.10#4": "to the sower, to one sowing",
                "3.3#18": "tables",
                "3.3#22": "tables",
                "4.15#11": "giving (gratiarum actione: thanksgiving)",
                "6.2#15": "acceptable",
                "12.21#28": "they bore",
                "12.12#2": "apostolate",
                "7.13#17": "refreshed",
                "12.2#17": "caught up",
            },
            "Gal": {
                "6.9#8": "we shall reap",
                "2.14#20": "you live",
                "2.5#4": "we yielded",
                "1.16#13": "I consulted, conferred with",
                "6.12#7": "they compel",
                "5.4#10": "you (pl.) have fallen",
                "1.10#13": "I pleased",
                "2.14#23": "in Jewish fashion",
                "1.14#16": "of traditions",
                "3.19#4": "transgressions",
                "1.17#1": "I came",
                "1.18#4": "I came",
                "1.21#1": "I came",
                "1.17#2": "Jerusalem",
                "1.18#5": "Jerusalem",
                "2.1#6": "Jerusalem",
                "6.8#9": "sows",
                "2.19#13": "to the cross",
                "6.14#6": "cross",
                "3.25#8": "pedagogue, tutor",
                "4.24#17": "begetting",
                "2.14#2": "I had seen",
            },
        }
        for osis, refs in expected.items():
            for ref, primary in refs.items():
                gid = TOKENS[osis][ref]["glossId"]
                self.assertEqual(primary, GLOSSES[gid]["primary"], (osis, ref, gid))
        self.assertEqual("curated:actione_2cor", TOKENS["2Cor"]["4.15#11"]["glossId"])
        self.assertEqual("curated:acceptabile_2cor", TOKENS["2Cor"]["6.2#15"]["glossId"])
        self.assertEqual("curated Biblical Latin (2 Corinthians); reviewed", GLOSSES["curated:actione_2cor"]["source"])
        self.assertEqual("curated Biblical Latin (2 Corinthians); reviewed", GLOSSES["curated:acceptabile_2cor"]["source"])
        r3_expected = {
            ("Gal", "6.10#4", "curated:operemur_gal"): "let us work, do",
            ("2Cor", "6.15#11", "curated:infideli_2cor"): "unbeliever",
            ("1Cor", "9.27#7", "curated:redigo_1cor"): "I bring into",
            ("2Cor", "11.20#7", "curated:redigit_2cor"): "brings into",
            ("Gal", "2.4#19", "curated:redigerent_gal"): "they might bring into",
            ("2Cor", "10.5#11", "curated:redigentes_2cor"): "bringing into",
            ("2Cor", "12.20#23", "curated:animositates_2cor"): "animosities",
            ("Gal", "2.8#6", "curated:apostolatum_gal"): "apostleship",
        }
        for (osis, ref, gid), primary in r3_expected.items():
            self.assertEqual(gid, TOKENS[osis][ref]["glossId"], (osis, ref))
            self.assertEqual(primary, GLOSSES[gid]["primary"], (osis, ref, gid))
        self.assertEqual("operor; verb pres. subj. dep. 1st pl.", GLOSSES["curated:operemur_gal"]["definition"])
        for osis, ref, gid in (("John", "6.28#7", "curated:operemur_john"), ("Rom", "1.5#5", "curated:apostolatum_rom")):
            words = {f"{v['chapter']}.{v['verse']}#{i}": w for v in PACKS[osis]["verses"] for i, w in enumerate(v["words"])}
            self.assertEqual(gid, words[ref]["glossId"], (osis, ref))
        prov = {f"{v['chapter']}.{v['verse']}#{i}": w for v in PACKS["Prov"]["verses"] for i, w in enumerate(v["words"])}
        self.assertEqual("curated:infideli_prov", prov["25.19#8"]["glossId"])

if __name__ == "__main__":
    unittest.main()
