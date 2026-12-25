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
BASE = "a38f9f1f21f1d3cc8b1b284ae096966ecba02c24"
EARLIER = [
    "Gen", "Exo", "Lev", "Num", "Deut", "Josh", "Judg", "Ruth", "1Sam", "2Sam",
    "1Kgs", "2Kgs", "1Chr", "2Chr", "Ezra", "Neh", "Tob", "Jdt", "Esth", "Job",
    "Ps", "Prov", "Eccl", "Song", "Wis", "Sir", "Isa", "Jer", "Lam", "Bar",
    "Ezek", "Dan", "Hos", "Joel", "Amos", "Obad", "Jonah", "Mic", "Nah", "Hab",
    "Zeph", "Hag", "Zech", "Mal", "1Macc", "2Macc", "Matt", "Mark", "Luke", "John",
]

BOOKS = {
    "Acts": {
        "name": "acts",
        "title": "Acts",
        "division": "Acts",
        "order": 50,
        "chapters": 28,
        "verses": 1004,
        "tokens": 16779,
        "distinct": 4505,
        "curated": 16752,
        "whitaker": 27,
        "reused": 3370,
        "new": 1222,
        "rows": 4592,
        "greek_checks": 80,
        "meta_gaps": 0,
        "sha": "976a51d2250dd92c9680944e2494d6c485403e5dda1b74922e8943aa9643957f",
    },
    "Rom": {
        "name": "romans",
        "title": "Romans",
        "division": "Pauline Epistles",
        "order": 51,
        "chapters": 16,
        "verses": 433,
        "tokens": 6607,
        "distinct": 1969,
        "curated": 6604,
        "whitaker": 3,
        "reused": 1568,
        "new": 480,
        "rows": 2048,
        "greek_checks": 97,
        "meta_gaps": 18,
        "sha": "6ed5cd64f8821122ab05d3e023e26384ed9e8f917ddef7ba8e19242e0f3a20af",
    },
}

PACKS = {osis: json.loads(gzip.decompress((ASSETS / "books" / f"{osis}.json.gz").read_bytes())) for osis in EARLIER + ["Acts", "Rom", "1Cor", "2Cor", "Gal", "Eph", "Phil", "Col", "1Thess", "2Thess", "1Tim", "2Tim", "Titus", "Phlm", "Heb", "Jas", "1Pet", "2Pet", "1John", "2John", "3John", "Jude", "Rev"]}
ROWS = {osis: json.loads((DATA / f"{spec['name']}_scriba_final.json").read_text(encoding="utf-8"))["rows"] for osis, spec in BOOKS.items()}
TOKENS = {osis: {f"{v['chapter']}.{v['verse']}#{i}": w for v in PACKS[osis]["verses"] for i, w in enumerate(v["words"])} for osis in BOOKS}


def shipped(osis, ref):
    return GLOSSES[TOKENS[osis][ref]["glossId"]]


def surface_tokens(osis, predicate):
    return [(ref, w) for ref, w in TOKENS[osis].items() if predicate(w["la"])]


class NtActsRomPackTest(unittest.TestCase):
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
        self.assertEqual(EARLIER + ["Acts", "Rom", "1Cor", "2Cor", "Gal", "Eph", "Phil", "Col", "1Thess", "2Thess", "1Tim", "2Tim", "Titus", "Phlm", "Heb", "Jas", "1Pet", "2Pet", "1John", "2John", "3John", "Jude", "Rev"], [b["osis"] for b in CATALOG["books"]])
        self.assertEqual(list(range(73)), [b["order"] for b in CATALOG["books"]])
        for osis, spec in BOOKS.items():
            summary = next(b for b in CATALOG["books"] if b["osis"] == osis)
            self.assertEqual(spec["title"], summary["title"])
            self.assertEqual(spec["division"], summary["division"])
            self.assertEqual(spec["order"], summary["order"])
            self.assertEqual(spec["chapters"], summary["chapters"])
            self.assertEqual(spec["verses"], summary["verses"])
            self.assertEqual("0.1.69-poc", PACKS[osis]["meta"]["version"])
            self.assertEqual(spec["meta_gaps"], len(PACKS[osis]["meta"]["gaps"]))

    def test_reports_and_scriba_pins(self):
        for osis, spec in BOOKS.items():
            report = json.loads((REPORTS / f"pack_{spec['name']}.json").read_text(encoding="utf-8"))
            self.assertEqual(spec["chapters"], report["chapters"])
            self.assertEqual(spec["verses"], report["verses"])
            self.assertEqual(spec["tokens"], report["tokens"])
            self.assertEqual(spec["distinct"], report["distinctWords"])
            self.assertEqual(0, report["glossStubTokens"])
            self.assertEqual(spec["curated"], report["curatedTokens"])
            self.assertEqual(spec["whitaker"], report["whitakerTokens"])
            self.assertEqual(0, report["phoneticPending"])
            self.assertEqual(spec["reused"], report["scribaRowsOnEarlierIds"])
            self.assertEqual(spec["new"], report["newGlossEntries"])
            data_path = DATA / f"{spec['name']}_scriba_final.json"
            self.assertEqual(spec["sha"], hashlib.sha256(data_path.read_bytes()).hexdigest())
            self.assertEqual(spec["rows"], len(ROWS[osis]))
            self.assertEqual(spec["greek_checks"], sum(1 for r in ROWS[osis] if r.get("sourceCheck")))

    def test_reuse_maps_and_no_control_chars(self):
        for osis, spec in BOOKS.items():
            csv_path = DATA / f"{spec['name']}_key_reuse_map.csv"
            raw = csv_path.read_bytes()
            self.assertNotIn(b"\r", raw)
            with csv_path.open(encoding="utf-8", newline="") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(spec["reused"], len(rows))
            for r in rows:
                self.assertEqual("False", r["same wording"])
                self.assertIn(r["older id"], GLOSSES)
            for row in ROWS[osis]:
                if "future perfect" in (row.get("parse") or "").lower():
                    self.assertFalse(row.get("sourceCheck"))
                for fld in ("proposedPrimary", "note", "lemma", "parse"):
                    val = row.get(fld) or ""
                    for ch in val:
                        self.assertFalse(ord(ch) < 0x20 or ord(ch) == 0x7F, (osis, row["glossKey"], fld))

    def test_drbo_parity_and_sources_doc(self):
        self.assertEqual(1334, len(DRBO_FILE["pages"]))
        self.assertEqual(35804, len(DRBO))
        self.assertEqual(B.DRBO_DOUAY_SHA256, hashlib.sha256(B.DRBO_DOUAY.read_bytes()).hexdigest())
        self.assertIn(B.DRBO_DOUAY_SHA256, SOURCES_MD)
        for vpath in (B.VULGATE_ACTS, B.DOUAY_ACTS, B.VULGATE_ROMANS, B.DOUAY_ROMANS):
            self.assertIn(hashlib.sha256(vpath.read_bytes()).hexdigest(), SOURCES_MD)
        for osis in BOOKS:
            for v in PACKS[osis]["verses"]:
                self.assertEqual(DRBO[v["id"]], v["english"]["text"], v["id"])

    def test_earlier_50_books_are_byte_identical_to_the_base(self):
        verify = subprocess.run(["git", "-C", str(ROOT), "cat-file", "-e", f"{BASE}^{{commit}}"], capture_output=True)
        self.assertEqual(0, verify.returncode, f"Base commit {BASE} must be present in git history")
        for osis in EARLIER:
            rel = f"app/src/main/assets/data/books/{osis}.json.gz"
            old_bytes = subprocess.check_output(["git", "-C", str(ROOT), "show", f"{BASE}:{rel}"])
            new_bytes = (ROOT / rel).read_bytes()
            self.assertEqual(old_bytes, new_bytes, rel)
        old_glosses = json.loads(gzip.decompress(subprocess.check_output(["git", "-C", str(ROOT), "show", f"{BASE}:app/src/main/assets/data/glosses.json.gz"])))
        for gid, entry in old_glosses.items():
            self.assertEqual(entry, GLOSSES[gid], gid)

    def test_every_gloss_resolves_and_none_unused(self):
        used = {w["glossId"] for p in PACKS.values() for v in p["verses"] for w in v["words"]}
        self.assertEqual(set(), used - set(GLOSSES))
        self.assertEqual(set(), set(GLOSSES) - used)

    def test_upgraded_proper_names_and_reuse_traps(self):
        expect = {
            "Acts": {
                "13.9#4": "Paul", "19.11#7": "of Paul", "13.7#5": "Paul", "13.43#11": "Paul", "26.24#11": "Paul", "24.2#2": "Paul",
                "12.12#10": "Mark", "15.39#13": "Mark",
                "18.2#5": "Aquila", "18.18#17": "Aquila", "18.18#22": "Cenchreae",
                "15.32#3": "Silas", "15.22#24": "Silas", "15.40#3": "Silas", "15.34#3": "to Silas",
                "24.3#5": "Felix", "25.12#1": "Festus", "24.27#6": "Porcius", "24.27#7": "Festus",
                "18.2#20": "Claudius", "11.28#21": "Claudius", "18.14#6": "Gallio", "3.13#23": "of Pilate",
                "6.9#17": "Cilicia", "15.41#4": "Cilicia", "27.13#12": "Crete", "2.11#4": "Cretans",
                "10.1#5": "Caesarea", "10.1#12": "Italian", "18.8#0": "Crispus", "9.36#11": "Dorcas",
                "27.16#7": "Cauda", "28.11#15": "of Castor and Pollux", "9.34#4": "Aeneas", "20.4#11": "Secundus",
                "12.4#13": "Passover", "14.8#10": "faith", "1.5#9": "Holy", "6.3#11": "Holy",
                "2.38#16": "remission, forgiveness", "18.6#16": "clean", "20.26#6": "clean",
                "16.19#2": "masters", "16.30#5": "sirs, masters", "16.16#18": "masters",
                "1.2#12": "is", "17.23#13": "to an unknown", "23.21#28": "waiting for",
            },
            "Rom": {
                "1.3#5": "is", "1.12#11": "faith", "3.25#14": "remission, forgiveness",
                "6.20#5": "free", "9.1#13": "holy", "14.3#2": "eats", "8.25#8": "we look for", "8.23#19": "waiting for", "8.19#6": "waits for",
                "5.1#0": "having been justified", "6.4#0": "buried together",
                "16.1#14": "Cenchreae", "16.3#1": "Prisca (Priscilla)", "16.3#3": "Aquila",
                "16.7#3": "Junia, Junias", "16.8#1": "Ampliatus", "16.9#1": "Urbanus",
                "16.11#8": "Herodion", "16.13#1": "Rufus", "16.15#1": "Philologus",
                "16.15#3": "Julia", "16.22#3": "Tertius", "16.23#2": "Gaius", "16.23#14": "Quartus",
            },
        }
        for osis, refs in expect.items():
            for ref, primary in refs.items():
                self.assertEqual(primary, shipped(osis, ref)["primary"], (osis, ref))
        for osis in BOOKS:
            for ref, w in surface_tokens(osis, lambda s: s.lower().startswith("domin")):
                self.assertNotIn("YHWH", GLOSSES[w["glossId"]]["primary"], (osis, ref, w["la"]))
            for ref, w in surface_tokens(osis, lambda s: s.lower() == "est"):
                self.assertNotEqual("curated:est_was", w["glossId"], (osis, ref))


    def test_r2_critic_fixes_and_no_ot_note_leakage(self):
        r2_expect = {
            "Acts": {
                "9.33#6": "Aeneas",
                "14.24#5": "Perge",
                "1.23#10": "Justus",
                "10.22#5": "just",
                "9.11#16": "of Judas",
                "1.16#13": "Judas",
                "15.22#19": "Judas",
                "15.27#2": "Judas",
                "16.1#18": "Gentile",
                "16.3#23": "Gentile",
                "17.4#14": "and Gentiles",
                "19.10#18": "Gentiles",
                "19.17#8": "Gentiles",
                "20.21#3": "Gentiles",
                "21.28#19": "Gentiles",
                "13.39#5": "is justified",
                "13.38#10": "remission, forgiveness",
                "8.22#12": "may be forgiven",
                "2.38#17": "of sins",
                "5.31#14": "of sins",
                "10.43#6": "of sins",
                "13.38#11": "of sins",
                "26.18#18": "of sins",
                "5.3#11": "to the Spirit",
                "6.10#6": "to the Spirit",
                "7.51#9": "to the Spirit",
                "15.28#3": "to the Spirit",
                "16.18#10": "to the spirit",
                "4.33#12": "grace",
                "6.8#3": "grace",
                "10.45#13": "grace",
                "13.43#21": "grace",
                "7.46#2": "grace",
                "11.17#3": "grace",
                "11.23#5": "grace",
                "15.11#2": "grace",
                "2.47#4": "favor",
                "7.10#10": "favor",
                "24.27#10": "favor",
                "25.3#1": "favor",
                "25.9#3": "favor",
                "9.11#11": "Strait",
                "14.9#7": "upright (right)",
                "6.7#16": "of faith",
                "3.16#2": "faith",
                "28.15#13": "Three Taverns",
                "6.9#7": "Libertines",
                "1.13#24": "Zelotes (the Zealot)",
            },
            "Rom": {
                "15.27#14": "Gentiles",
                "3.26#15": "justifying",
                "3.30#6": "justifies",
                "4.5#10": "justifies",
                "8.33#7": "justifies",
                "8.30#11": "has justified",
                "8.30#14": "has justified",
                "7.5#6": "of sins",
                "8.16#5": "to the spirit",
                "1.7#8": "grace",
                "5.15#16": "grace",
                "6.1#7": "grace",
                "11.6#2": "grace",
                "16.20#9": "grace",
                "16.24#0": "grace",
                "1.5#3": "grace",
                "3.24#3": "grace",
                "4.4#8": "grace",
                "4.16#5": "grace",
                "5.2#8": "grace",
                "12.3#3": "grace",
                "12.6#4": "grace",
                "15.15#13": "grace",
                "3.27#15": "of faith",
                "16.26#13": "of faith",
                "1.17#7": "faith",
                "5.1#3": "faith",
                "7.14#8": "carnal",
                "16.25#16": "of the mystery",
                "7.13#24": "sinning",
                "5.15#10": "offence, transgression",
            },
        }
        for osis, refs in r2_expect.items():
            for ref, primary in refs.items():
                self.assertEqual(primary, shipped(osis, ref)["primary"], (osis, ref))
        pat_num = re.compile(r"\d+:\d+")
        pat_ot = re.compile(r"(Hebrew|Aramaic|Greek check|Septuagint|\bLXX\b|\bMT\b|Urim|Thummim|lepra|2 Macc|1 Macc|Tobit|Judith|Sirach|Wisdom|Psalms?|Jeremiah|Isaiah|Ezekiel|Daniel|Leviticus|Exodus|Numbers|Deuteronomy|Kings|Samuel|Chronicles|Malachi|Ecclesiastes|Proverbs|Job\b|SBLGNT|MorphGNT|Vulgate|Masoretic|Douay|KJV|thank offering)", re.I)
        self.assertNotIn("\x08", pat_ot.pattern)
        self.assertIsNotNone(pat_ot.search("see LXX here"))
        for osis in BOOKS:
            for v in PACKS[osis]["verses"]:
                for w in v["words"]:
                    g = GLOSSES[w["glossId"]]
                    note = (g.get("note") or "").strip()
                    self.assertNotIn("is Absent", note, (osis, w["glossId"]))
                    src = g.get("source", "")
                    if "(Acts)" in src or "(Romans)" in src:
                        continue
                    self.assertFalse(
                        bool(pat_num.search(note) or pat_ot.search(note) or re.search(r"(Hebrew check|Aramaic check|Greek check)", src, re.I)),
                        (osis, w["glossId"], src, note),
                    )

if __name__ == "__main__":
    unittest.main()
