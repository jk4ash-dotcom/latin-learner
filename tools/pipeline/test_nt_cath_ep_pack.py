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
BASE = "737dc2fe493a0c4aad928dc492c1378961403a1c"
EARLIER = [
    "Gen", "Exo", "Lev", "Num", "Deut", "Josh", "Judg", "Ruth", "1Sam", "2Sam",
    "1Kgs", "2Kgs", "1Chr", "2Chr", "Ezra", "Neh", "Tob", "Jdt", "Esth", "Job",
    "Ps", "Prov", "Eccl", "Song", "Wis", "Sir", "Isa", "Jer", "Lam", "Bar",
    "Ezek", "Dan", "Hos", "Joel", "Amos", "Obad", "Jonah", "Mic", "Nah", "Hab",
    "Zeph", "Hag", "Zech", "Mal", "1Macc", "2Macc", "Matt", "Mark", "Luke", "John",
    "Acts", "Rom", "1Cor", "2Cor", "Gal", "Eph", "Phil", "Col", "1Thess", "2Thess",
    "1Tim", "2Tim", "Titus", "Phlm",
]

BOOKS = {
    "Heb": {
        "name": "hebrews",
        "report": "pack_hebrews.json",
        "title": "Hebrews",
        "division": "Pauline Epistles",
        "order": 64,
        "chapters": 13,
        "verses": 303,
        "tokens": 4598,
        "distinct": 1854,
        "curated": 4586,
        "whitaker": 12,
        "reused": 1491,
        "new": 399,
        "rows": 1890,
        "greek_checks": 26,
        "meta_gaps": 2,
        "sha": "98899f17554b4af5d5ec37268e3aafd80adcaee23825f1cf180cb3244b2c4320",
    },
    "Jas": {
        "name": "james",
        "report": "pack_james.json",
        "title": "James",
        "division": "Catholic Epistles",
        "order": 65,
        "chapters": 5,
        "verses": 108,
        "tokens": 1650,
        "distinct": 828,
        "curated": 1648,
        "whitaker": 2,
        "reused": 682,
        "new": 153,
        "rows": 835,
        "greek_checks": 13,
        "meta_gaps": 0,
        "sha": "3bf4ff39e492916225d81711b33f152671f6b989e93e32659babbbab82f07fff",
    },
    "1Pet": {
        "name": "1peter",
        "report": "pack_1peter.json",
        "title": "1 Peter",
        "division": "Catholic Epistles",
        "order": 66,
        "chapters": 5,
        "verses": 105,
        "tokens": 1661,
        "distinct": 839,
        "curated": 1658,
        "whitaker": 3,
        "reused": 691,
        "new": 161,
        "rows": 852,
        "greek_checks": 15,
        "meta_gaps": 0,
        "sha": "8b9f0e76ad6d1b9f4710e381eec2f983a0659e3e343aff37e585a3386b33ef3a",
    },
    "2Pet": {
        "name": "2peter",
        "report": "pack_2peter.json",
        "title": "2 Peter",
        "division": "Catholic Epistles",
        "order": 67,
        "chapters": 3,
        "verses": 61,
        "tokens": 1053,
        "distinct": 607,
        "curated": 1050,
        "whitaker": 3,
        "reused": 498,
        "new": 116,
        "rows": 614,
        "greek_checks": 13,
        "meta_gaps": 0,
        "sha": "ecd3e34a7f9989fd4e77ab0dc6f586adcf92809c8ce2761f45db52f7152085a3",
    },
    "1John": {
        "name": "1john",
        "report": "pack_1john.json",
        "title": "1 John",
        "division": "Catholic Epistles",
        "order": 68,
        "chapters": 5,
        "verses": 105,
        "tokens": 1886,
        "distinct": 470,
        "curated": 1882,
        "whitaker": 4,
        "reused": 418,
        "new": 79,
        "rows": 497,
        "greek_checks": 26,
        "meta_gaps": 0,
        "sha": "5ece721b7afc5afdd17585f7e911c28b2086bf65bf843e7de9cab9db358e7e5f",
    },
    "2John": {
        "name": "2john",
        "report": "pack_2john.json",
        "title": "2 John",
        "division": "Catholic Epistles",
        "order": 69,
        "chapters": 1,
        "verses": 13,
        "tokens": 218,
        "distinct": 148,
        "curated": 218,
        "whitaker": 0,
        "reused": 134,
        "new": 14,
        "rows": 148,
        "greek_checks": 2,
        "meta_gaps": 0,
        "sha": "3eb5a80f2adf755b6923c56a5c193f1b0c41f04e57af84991b79165f7f49fb5b",
    },
    "3John": {
        "name": "3john",
        "report": "pack_3john.json",
        "title": "3 John",
        "division": "Catholic Epistles",
        "order": 70,
        "chapters": 1,
        "verses": 14,
        "tokens": 211,
        "distinct": 152,
        "curated": 211,
        "whitaker": 0,
        "reused": 137,
        "new": 15,
        "rows": 152,
        "greek_checks": 2,
        "meta_gaps": 0,
        "sha": "7c16f74ca1ba97468a4b1269d2f281b95c67f600203a9dd9e773863095382dd9",
    },
    "Jude": {
        "name": "jude",
        "report": "pack_jude.json",
        "title": "Jude",
        "division": "Catholic Epistles",
        "order": 71,
        "chapters": 1,
        "verses": 25,
        "tokens": 442,
        "distinct": 295,
        "curated": 440,
        "whitaker": 2,
        "reused": 246,
        "new": 53,
        "rows": 299,
        "greek_checks": 7,
        "meta_gaps": 0,
        "sha": "8f12abfd35f2fa5200e68f2294ef8e04c2fcb0e3bc562d93f5c350891069e3ae",
    },
}

PACKS = {osis: json.loads(gzip.decompress((ASSETS / "books" / f"{osis}.json.gz").read_bytes())) for osis in list(BOOKS)}
ROWS = {osis: json.loads((DATA / f"{spec['name']}_scriba_final.json").read_text(encoding="utf-8"))["rows"] for osis, spec in BOOKS.items()}
TOKENS = {osis: {f"{v['chapter']}.{v['verse']}#{i}": w for v in PACKS[osis]["verses"] for i, w in enumerate(v["words"])} for osis in BOOKS}

OT_TERM_RE = re.compile(r"\b(Hebrew|Aramaic|LXX|MT|Septuagint|Masoretic|YHWH|Tetragrammaton)\b", re.I)
OT_BOOK_RE = re.compile(r"\b(Genesis|Exodus|Leviticus|Numbers|Deuteronomy|Judges|Samuel|Kings|Chronicles|Psalms|Proverbs|Isaiah|Jeremiah|Ezekiel|Daniel)\b|\bJoshua\s+\d")
FP_RE = re.compile(r"fut\. ?perf", re.I)


def surface_tokens(osis, predicate):
    return [(ref, w) for ref, w in TOKENS[osis].items() if predicate(w["la"])]


def token_at(osis, ref):
    return TOKENS[osis][ref]


class NtCathEpPackTest(unittest.TestCase):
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
        self.assertTrue(CATALOG["navOrder"].endswith("Titus, Philemon, Hebrews, James, 1 Peter, 2 Peter, 1 John, 2 John, 3 John, Jude, Revelation)"))
        gradle = (ROOT / "app" / "build.gradle.kts").read_text(encoding="utf-8")
        self.assertIn('versionName = "0.1.73-poc"', gradle)
        self.assertIn("versionCode = 74", gradle)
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
            self.assertEqual(spec["curated"] + spec["whitaker"], spec["tokens"])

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
            self.assertTrue(all(r["same wording"] == "False" for r in rows))
            reused_ids = {r["older id"] for r in rows}
            on_earlier = sum(1 for r in ROWS[osis] if r["glossKey"] in reused_ids)
            self.assertEqual(spec["reused"], on_earlier)
            new_ids = [r["glossKey"] for r in ROWS[osis] if r["glossKey"] not in reused_ids]
            self.assertEqual(spec["new"], len(new_ids))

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
        vendor_count = 0
        for osis, spec in BOOKS.items():
            for rel in (
                f"vendor/open-bibles/lat-clementine-{spec['name']}.usfx.xml",
                f"vendor/open-bibles/eng-dra-{spec['name']}.zefania.xml",
            ):
                digest = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
                self.assertIn(digest, SOURCES_MD, rel)
                vendor_count += 1
        self.assertEqual(16, vendor_count)

    def test_earlier_books_and_glosses_untouched_against_base(self):
        rev = subprocess.run(["git", "-C", str(ROOT), "cat-file", "-e", f"{BASE}^{{commit}}"], capture_output=True)
        self.assertEqual(0, rev.returncode, f"Base commit {BASE} must be present in git history")
        self.assertEqual(64, len(EARLIER))
        for osis in EARLIER:
            old_bytes = subprocess.check_output(["git", "-C", str(ROOT), "show", f"{BASE}:app/src/main/assets/data/books/{osis}.json.gz"])
            cur_bytes = (ASSETS / "books" / f"{osis}.json.gz").read_bytes()
            self.assertEqual(old_bytes, cur_bytes, osis)
        old_glosses = json.loads(gzip.decompress(subprocess.check_output(["git", "-C", str(ROOT), "show", f"{BASE}:app/src/main/assets/data/glosses.json.gz"])))
        self.assertEqual(61131, len(old_glosses))
        for gid, entry in old_glosses.items():
            self.assertEqual(entry, GLOSSES.get(gid), gid)

    def test_no_ot_or_foreign_note_primary_or_source_leaks(self):
        self.assertIsNotNone(OT_TERM_RE.search("see LXX here"))
        self.assertIsNotNone(OT_BOOK_RE.search("Genesis Abraham"))
        self.assertIsNotNone(OT_BOOK_RE.search("Joshua 2"))
        self.assertIsNone(OT_BOOK_RE.search("names Joshua, the successor"))
        citation = re.compile(r"\bOld Testament\b|\b(?:Gen|Exod|Lev|Num|Deut|Josh|Judg|Sam|Kgs|Chr|Ps|Prov|Eccl|Cant|Wis|Sir|Isa|Jer|Lam|Bar|Ezek|Dan|Hos|Joel|Amos|Obad|Mic|Nah|Hab|Zeph|Hag|Zech|Mal|Macc)\b\.?\s*\d")
        self.assertIsNotNone(citation.search("echoes Wis 7:26"))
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
                self.assertIsNone(OT_TERM_RE.search(note), (osis, gid, note))
                self.assertIsNone(OT_TERM_RE.search(primary), (osis, gid, primary))
                self.assertIsNone(OT_BOOK_RE.search(note), (osis, gid, note))
                if primary not in ("Samuel (proper name)", "Job (proper name)", "Joshua", "Mark"):
                    self.assertIsNone(OT_BOOK_RE.search(primary), (osis, gid, primary))
                self.assertIsNone(citation.search(note), (osis, gid, note))
                self.assertIsNone(citation.search(primary), (osis, gid, primary))
                self.assertNotIn("Hebrew check", source, (osis, gid, source))
                self.assertNotIn("Aramaic check", source, (osis, gid, source))

    def test_logged_catches_james_names_dominus_and_future_perfects(self):
        agni = token_at("1Pet", "1.19#4")
        self.assertEqual("agni", agni["la"])
        self.assertEqual("curated:agni_1pet", agni["glossId"])
        self.assertEqual("of a lamb", GLOSSES[agni["glossId"]]["primary"])
        self.assertNotEqual("curated:agni_num", agni["glossId"])
        james_fields = {
            (gid, field)
            for gid, gloss in GLOSSES.items()
            for field in ("primary", "note")
            if re.search(r"\bJames\b", gloss.get(field) or "")
        }
        exempt = {(gid, field) for (gid, field), value in user_notes.AGENT_EXEMPT_FIELDS.items() if re.search(r"\bJames\b", value)}
        self.assertEqual(james_fields, exempt)
        self.assertEqual(21, len(exempt))
        self.assertEqual({}, {gid: user_notes.agent_text_in(g) for gid, g in GLOSSES.items() if user_notes.agent_text_in(g)})
        names = {
            ("Heb", "4.8#3"): ("curated:jesus_c4v8_heb", "Jesus (Joshua)"),
            ("Heb", "13.23#3"): ("curated:timotheum_heb", "Timothy"),
            ("Jas", "1.1#0"): ("curated:jacobus_c1v1_jas", "James"),
            ("1Pet", "1.1#0"): ("curated:petrus_matt", "Peter"),
            ("1Pet", "5.12#1"): ("curated:silvanum_1pet", "Silvanus"),
            ("1Pet", "5.13#9"): ("curated:marcus_1pet", "Mark"),
            ("Jude", "1.1#0"): ("curated:judas_c1v1_jude", "Jude"),
            ("Jude", "1.1#6"): ("curated:jacobi_matt", "of James"),
            ("3John", "1.9#11"): ("curated:diotrephes_c1v9_3john", "Diotrephes"),
        }
        for (osis, ref), (gid, prim) in names.items():
            w = token_at(osis, ref)
            self.assertEqual(gid, w["glossId"], (osis, ref))
            self.assertEqual(prim, GLOSSES[gid]["primary"], (osis, ref))
        domine = token_at("Heb", "1.10#4")
        self.assertEqual("curated:domine_c1v10_heb", domine["glossId"])
        self.assertEqual("O Lord", GLOSSES[domine["glossId"]]["primary"])
        self.assertNotIn("YHWH", GLOSSES[domine["glossId"]]["primary"])
        self.assertNotIn("YHWH", GLOSSES[domine["glossId"]].get("note") or "")
        dominus = token_at("1Pet", "2.3#6")
        self.assertEqual("curated:dominus_c2v3_1pet", dominus["glossId"])
        self.assertEqual("the Lord", GLOSSES[dominus["glossId"]]["primary"])
        self.assertNotIn("YHWH", GLOSSES[dominus["glossId"]]["primary"])
        self.assertNotIn("YHWH", GLOSSES[dominus["glossId"]].get("note") or "")
        for osis in BOOKS:
            for ref, w in surface_tokens(osis, lambda s: s.lower().startswith("domin")):
                g = GLOSSES[w["glossId"]]
                self.assertNotIn("YHWH", g.get("primary") or "", (osis, ref))
                self.assertNotIn("YHWH", g.get("note") or "", (osis, ref))
        fp = 0
        for osis, spec in BOOKS.items():
            for row in ROWS[osis]:
                if not FP_RE.search(row.get("parse") or ""):
                    continue
                fp += 1
                ref = row["tokenRefs"].split()[0]
                gid = TOKENS[osis][ref]["glossId"]
                g = GLOSSES[gid]
                self.assertIn("will have", (g.get("primary") or "").lower(), (osis, gid))
                self.assertEqual("Future perfect.", g.get("note"), (osis, gid))
                self.assertEqual("", row.get("sourceCheck") or "", (osis, gid))
        self.assertEqual(40, fp)

    def test_critic_trap_splits(self):
        checks = {
            ("Heb", "9.9#15"): ("curated:conscientiam_heb", "conscience"),
            ("Heb", "11.2#4"): ("curated:consecuti_heb", "obtained"),
            ("Heb", "11.4#11"): ("curated:consecutus_heb", "having obtained"),
            ("Heb", "1.3#15"): ("curated:peccatorum_heb", "of sins"),
            ("Heb", "6.10#17"): ("curated:sanctis_heb", "to the saints"),
            ("Heb", "10.29#20"): ("curated:spiritui_heb", "to the Spirit"),
            ("Heb", "1.3#12"): ("curated:virtutis_heb", "of power"),
            ("Heb", "12.15#2"): ("curated:desit_heb", "be wanting, fall short"),
            ("Heb", "2.5#10"): ("curated:loquimur_heb", "we speak"),
            ("Heb", "6.12#8"): ("curated:fide_heb", "by faith"),
            ("Jas", "2.1#5"): ("curated:acceptione_jas", "respect (of persons), partiality"),
            ("Jas", "2.23#3"): ("curated:scriptura_jas", "Scripture"),
            ("Jas", "5.20#19"): ("curated:peccatorum_jas", "of sins"),
            ("1Pet", "2.19#7"): ("curated:conscientiam_1pet", "conscience"),
            ("1Pet", "2.10#10"): ("curated:consecuti_1pet", "having obtained"),
            ("1Pet", "2.6#3"): ("curated:scriptura_1pet", "Scripture"),
            ("1Pet", "1.17#7"): ("curated:acceptione_1pet", "respect (of persons), partiality"),
            ("1Pet", "5.13#2"): ("curated:ecclesia_c5v13_1pet", "Church"),
            ("2Pet", "1.7#1"): ("curated:pietate_2pet", "godliness, piety"),
            ("2Pet", "3.2#8"): ("curated:sanctis_2pet", "holy"),
            ("1John", "4.1#3"): ("curated:spiritui_1john", "to a spirit"),
            ("3John", "1.10#31"): ("curated:ecclesia_3john", "Church"),
            ("Jude", "1.3#18"): ("curated:sanctis_c1v3_jude", "to the saints"),
            ("Jude", "1.14#14"): ("curated:sanctis_c1v14_jude", "holy"),
            ("Jude", "1.7#8"): ("curated:modo_jude", "manner, way"),
            ("Jude", "1.3#19"): ("curated:fidei_jude", "of faith"),
        }
        for (osis, ref), (gid, prim) in checks.items():
            w = token_at(osis, ref)
            self.assertEqual(gid, w["glossId"], (osis, ref, w["la"]))
            self.assertEqual(prim, GLOSSES[gid]["primary"], (osis, ref))
        banned = {
            "conscientiam": {"curated:conscientiam_acts"},
            "consecuti": {"curated:consecuti_1sam"},
            "peccatorum": {"curated:peccatorum"},
            "sanctis": {"curated:sanctis"},
            "spiritui": {"curated:spiritui_sir"},
            "virtutis": {"curated:virtutis_ofvirtue"},
            "desit": {"curated:desit_ps"},
            "loquimur": {"curated:loquimur_john"},
            "scriptura": {"curated:scriptura"},
            "agni": {"curated:agni_num"},
        }
        for osis in BOOKS:
            for ref, w in TOKENS[osis].items():
                bad = banned.get(w["la"].lower())
                if bad:
                    self.assertNotIn(w["glossId"], bad, (osis, ref, w["la"]))
            for ref, w in surface_tokens(osis, lambda s: s.lower() == "est"):
                self.assertNotEqual("curated:est_was", w["glossId"], (osis, ref))

    def test_greek_check_counts_hygiene_and_zero_comments_or_bs(self):
        for osis, spec in BOOKS.items():
            src = f"curated Biblical Latin ({spec['title']}); Greek check"
            gc = [g for g in GLOSSES.values() if g.get("source") == src]
            self.assertEqual(spec["greek_checks"], len(gc), osis)
        self_src = Path(__file__).read_text(encoding="utf-8")
        comments = [tok for tok in tokenize.generate_tokens(io.StringIO(self_src).readline) if tok.type == tokenize.COMMENT]
        self.assertEqual([], comments)
        self.assertNotIn(b"\x08", Path(__file__).read_bytes())
        self.assertIsNotNone(re.search(r"\bagni\b", "agni"))
        for test_file in (ROOT / "tools" / "pipeline").glob("test_*.py"):
            self.assertNotIn(b"\x08", test_file.read_bytes(), test_file.name)

    def test_r2_critic_fixes(self):
        token_checks = {
            ("1John", "2.20#6"): ("curated:et_c2v20_1john", "and"),
            ("1John", "2.28#13"): ("curated:confundamur_1john", "we may be confounded, put to shame"),
            ("Heb", "2.11#13"): ("curated:confunditur_heb", "is ashamed, is confounded"),
            ("Heb", "11.16#9"): ("curated:confunditur_heb", "is ashamed, is confounded"),
            ("1Pet", "2.6#19"): ("curated:confundetur_1pet", "shall be confounded, put to shame"),
            ("1Pet", "1.18#14"): ("curated:traditionis_1pet", "tradition"),
            ("1Pet", "2.17#1"): ("curated:honorate_1pet", "honor! (pl.)"),
            ("1Pet", "3.3#4"): ("curated:capillatura_1pet", "plaiting of hair"),
            ("1Pet", "4.3#20"): ("curated:cultibus_1pet", "worship"),
            ("1Pet", "4.9#0"): ("curated:hospitales_1pet", "hospitable"),
            ("1Pet", "4.1#2"): ("curated:passo_1pet", "having suffered"),
            ("1Pet", "5.10#15"): ("curated:passos_1pet", "having suffered"),
            ("Jas", "5.5#6"): ("curated:luxuriis_jas", "riotousness, luxury"),
            ("1Pet", "4.3#12"): ("curated:luxuriis_jas", "riotousness, luxury"),
            ("2Pet", "2.2#4"): ("curated:luxurias_2pet", "riotousness, luxury"),
            ("2Pet", "1.1#9"): ("curated:coaequalem_2pet", "equal"),
            ("2Pet", "1.3#3"): ("curated:divinae_2pet", "divine"),
            ("2Pet", "1.4#12"): ("curated:divinae_2pet", "divine"),
            ("2Pet", "2.1#15"): ("curated:sectas_2pet", "sects"),
            ("2Pet", "2.10#15"): ("curated:sectas_c2v10_2pet", "sects"),
            ("2Pet", "2.1#24"): ("curated:superducentes_2pet", "bringing upon"),
            ("2Pet", "1.16#14"): ("curated:praesentiam_2pet", "presence"),
            ("Heb", "1.4#5"): ("curated:differentius_heb", "more excellent"),
            ("Heb", "3.13#1"): ("curated:adhortamini_heb", "exhort! (pl.)"),
            ("Heb", "4.12#8"): ("curated:penetrabilior_heb", "more piercing"),
            ("Heb", "9.11#17"): ("curated:creationis_heb", "creation"),
            ("Heb", "9.15#12"): ("curated:praevaricationum_heb", "transgressions"),
            ("Heb", "9.24#8"): ("curated:verorum_heb", "of the true (things)"),
            ("Heb", "9.8#5"): ("curated:propalatam_heb", "made manifest"),
            ("Heb", "6.17#8"): ("curated:immobilitatem_heb", "immutability"),
            ("Heb", "6.18#17"): ("curated:propositam_heb", "set before"),
            ("Heb", "7.19#6"): ("curated:introductio_heb", "bringing in"),
            ("Heb", "8.1#0"): ("curated:capitulum_heb", "sum, main point"),
            ("Heb", "11.35#8"): ("curated:distenti_heb", "racked, tortured"),
            ("Heb", "13.2#7"): ("curated:latuerunt_heb", "were unaware"),
            ("Heb", "13.2#11"): ("curated:receptis_heb", "received, entertained"),
            ("Heb", "13.7#13"): ("curated:imitamini_heb", "imitate! (pl.)"),
            ("Heb", "11.14#4"): ("curated:significant_heb", "they signify"),
            ("Jas", "1.23#17"): ("curated:speculo_jas", "mirror"),
            ("Jas", "2.22#3"): ("curated:cooperabatur_jas", "worked together"),
            ("Jas", "3.11#5"): ("curated:emanat_jas", "sends forth"),
            ("Jas", "4.7#4"): ("curated:resistite_jas", "resist! (pl.)"),
            ("1Pet", "5.9#1"): ("curated:resistite_jas", "resist! (pl.)"),
            ("Jas", "4.6#9"): ("curated:resistit_jas", "resists"),
            ("Jas", "5.6#6"): ("curated:resistit_jas", "resists"),
            ("1Pet", "5.5#13"): ("curated:resistit_jas", "resists"),
            ("Jas", "4.16#4"): ("curated:superbiis_jas", "pride, arrogance"),
            ("Jas", "4.2#6"): ("curated:zelatis_jas", "you envy"),
            ("Jas", "3.6#16"): ("curated:inflammat_jas", "sets on fire"),
            ("Jude", "1.13#1"): ("curated:feri_jude", "wild, raging"),
            ("Jude", "1.19#5"): ("curated:animales_jude", "sensual"),
            ("2John", "1.1#1"): ("curated:electae_2john", "Elect"),
            ("2John", "1.13#5"): ("curated:electae_2john", "Elect"),
            ("Heb", "9.15#2"): ("curated:novi_heb", "of the new"),
            ("Heb", "12.24#2"): ("curated:novi_heb", "of the new"),
            ("1Pet", "4.12#11"): ("curated:novi_heb", "of the new"),
            ("Heb", "9.3#3"): ("curated:secundum_c9v3_heb", "second"),
            ("Heb", "11.17#5"): ("curated:tentaretur_heb", "was tried, tested"),
            ("1Pet", "2.11#4"): ("curated:advenas_1pet", "strangers"),
            ("Heb", "7.9#12"): ("curated:decimatus_heb", "paid tithes, tithed"),
            ("1Pet", "4.8#7"): ("curated:continuam_1pet", "constant, continual"),
            ("2Pet", "1.2#6"): ("curated:cognitione_2pet", "knowledge"),
            ("2Pet", "1.3#14"): ("curated:cognitionem_2pet", "knowledge"),
            ("1Pet", "3.21#11"): ("curated:depositio_1pet", "putting away"),
            ("2Pet", "3.11#14"): ("curated:pietatibus_2pet", "godliness, piety"),
            ("2Pet", "1.20#6"): ("curated:scripturae_2pet", "of scripture"),
            ("Heb", "13.9#0"): ("curated:doctrinis_heb", "doctrines"),
            ("Jas", "5.3#6"): ("curated:aerugo_jas", "rust"),
            ("Jas", "5.15#1"): ("curated:oratio_jas", "prayer"),
            ("Heb", "9.4#23"): ("curated:tabulae_heb", "tables"),
            ("Heb", "9.26#4"): ("curated:pati_heb", "to suffer"),
            ("1Pet", "3.17#8"): ("curated:pati_heb", "to suffer"),
            ("Heb", "2.18#5"): ("curated:passus_heb", "having suffered"),
            ("1Pet", "2.21#8"): ("curated:passus_heb", "having suffered"),
            ("Jas", "1.23#11"): ("curated:viro_jas", "to a man"),
            ("Jas", "1.22#2"): ("curated:factores_jas", "doers"),
            ("Jas", "1.23#8"): ("curated:factor_jas", "doer"),
            ("Jas", "1.25#16"): ("curated:factor_jas", "doer"),
            ("Jas", "4.11#23"): ("curated:factor_jas", "doer"),
            ("Heb", "11.16#6"): ("curated:caelestem_heb", "heavenly"),
            ("Heb", "12.22#10"): ("curated:caelestem_heb", "heavenly"),
            ("Heb", "6.16#10"): ("curated:finis_heb", "end"),
            ("1Pet", "4.7#2"): ("curated:finis_heb", "end"),
            ("1Pet", "4.17#15"): ("curated:finis_heb", "end"),
            ("Heb", "13.17#26"): ("curated:expedit_heb", "is expedient"),
            ("Heb", "6.17#9"): ("curated:consilii_heb", "of counsel"),
            ("Heb", "13.4#10"): ("curated:adulteros_heb", "adulterers"),
            ("Jude", "1.13#5"): ("curated:confusiones_jude", "confusion, shame"),
            ("Jas", "1.1#14"): ("curated:salutem_c1v1_jas", "greeting"),
            ("Heb", "8.9#24"): ("curated:testamento_heb", "testament, covenant"),
            ("Heb", "9.15#17"): ("curated:testamento_heb", "testament, covenant"),
            ("Heb", "11.5#2"): ("curated:translatus_heb", "translated, transferred"),
            ("Heb", "7.12#0"): ("curated:translato_heb", "being translated, changed"),
            ("1John", "3.14#3"): ("curated:translati_1john", "translated, passed"),
            ("Heb", "5.7#6"): ("curated:supplicationesque_heb", "and supplications"),
            ("1John", "5.7#8"): ("curated:pater_c5v7_1john", "Father"),
            ("1John", "5.7#9"): ("curated:verbum_c5v7_1john", "Word"),
            ("1John", "5.7#11"): ("curated:spiritus_c5v7_1john", "Spirit"),
            ("1John", "5.10#13"): ("curated:filio_c5v10_1john", "to the Son"),
            ("1John", "5.10#27"): ("curated:filio_heb", "to the Son"),
            ("Jude", "1.25#2"): ("curated:salvatori_jude", "Saviour"),
            ("2Pet", "1.1#19"): ("curated:salvatoris_2pet", "of the Saviour"),
            ("Heb", "4.8#3"): ("curated:jesus_c4v8_heb", "Jesus (Joshua)"),
        }
        for (osis, ref), (expected_gid, expected_prim) in token_checks.items():
            w = token_at(osis, ref)
            self.assertEqual(expected_gid, w["glossId"], (osis, ref, w["la"]))
            self.assertEqual(expected_prim, GLOSSES[w["glossId"]]["primary"], (osis, ref))
        def_checks = {
            "curated:ignorantibus_1john": "ignoro;",
            "curated:efficax_heb": "efficax;",
            "curated:ancipiti_heb": "anceps;",
            "curated:expers_heb": "expers;",
            "curated:cultibus_1pet": "cultus;",
            "curated:tristitias_1pet": "tristitia;",
            "curated:perniciem_2pet": "pernicies;",
            "curated:significant_heb": "significo;",
            "curated:affluenter_jas": "affluenter;",
            "curated:inconstans_jas": "inconstans;",
            "curated:inquietum_jas": "inquietus;",
            "curated:sinceram_2pet": "sincerus;",
            "curated:victu_jas": "victus;",
            "curated:coacte_1pet": "coacte;",
        }
        for gid, prefix in def_checks.items():
            self.assertTrue((GLOSSES[gid].get("definition") or "").startswith(prefix), (gid, GLOSSES[gid].get("definition")))


if __name__ == "__main__":
    unittest.main()
