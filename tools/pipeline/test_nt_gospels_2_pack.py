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
BASE = "831fd1361c1b79c9392478c85d965601b196b0e2"
EARLIER = ["Gen", "Exo", "Lev", "Num", "Deut", "Josh", "Judg", "Ruth", "1Sam", "2Sam", "1Kgs", "2Kgs", "1Chr", "2Chr", "Ezra", "Neh", "Tob", "Jdt", "Esth", "Job", "Ps", "Prov", "Eccl", "Song", "Wis", "Sir", "Isa", "Jer", "Lam", "Bar", "Ezek", "Dan", "Hos", "Joel", "Amos", "Obad", "Jonah", "Mic", "Nah", "Hab", "Zeph", "Hag", "Zech", "Mal", "1Macc", "2Macc", "Matt", "Mark"]

BOOKS = {
    "Luke": {
        "name": "luke",
        "title": "Luke",
        "order": 48,
        "chapters": 24,
        "verses": 1151,
        "tokens": 18082,
        "distinct": 4426,
        "curated": 18057,
        "whitaker": 25,
        "reused": 3736,
        "new": 759,
        "rows": 4495,
        "greek_checks": 64,
        "fp_rows": 66,
        "fp_tokens": 106,
        "meta_gaps": 0,
        "sha": "f2fe64ab03f857fbfaaf3954fe3a9c1845a45a045ea219eac1a5d632c4b77b95",
    },
    "John": {
        "name": "john",
        "title": "John",
        "order": 49,
        "chapters": 21,
        "verses": 879,
        "tokens": 14092,
        "distinct": 2549,
        "curated": 14061,
        "whitaker": 31,
        "reused": 2189,
        "new": 433,
        "rows": 2622,
        "greek_checks": 59,
        "fp_rows": 45,
        "fp_tokens": 79,
        "meta_gaps": 9,
        "sha": "270c8edc4251756e38580a9df3a5e3292eb899f3f1d94fe0b134ff786ce53edc",
    },
}

PACKS = {osis: json.loads(gzip.decompress((ASSETS / "books" / f"{osis}.json.gz").read_bytes())) for osis in EARLIER + ["Luke", "John", "Acts", "Rom", "1Cor", "2Cor", "Gal", "Eph", "Phil", "Col", "1Thess", "2Thess", "1Tim", "2Tim", "Titus", "Phlm"]}
ROWS = {osis: json.loads((DATA / f"{spec['name']}_scriba_final.json").read_text(encoding="utf-8"))["rows"] for osis, spec in BOOKS.items()}
TOKENS = {osis: {f"{v['chapter']}.{v['verse']}#{i}": w for v in PACKS[osis]["verses"] for i, w in enumerate(v["words"])} for osis in BOOKS}


def shipped(osis, ref):
    return GLOSSES[TOKENS[osis][ref]["glossId"]]


def surface_tokens(osis, predicate):
    return [(ref, w) for ref, w in TOKENS[osis].items() if predicate(w["la"])]


class NtGospels2PackTest(unittest.TestCase):
    def test_catalog_totals_and_gospel_metadata(self):
        self.assertEqual("0.1.73-poc", CATALOG["version"])
        self.assertEqual("0.1.73-poc", B.PACK_VERSION)
        self.assertEqual(73, len(CATALOG["books"]))
        self.assertEqual(73, CATALOG["totals"]["books"])
        self.assertEqual(35809, CATALOG["totals"]["verses"])
        self.assertEqual(62667, CATALOG["totals"]["glosses"])
        self.assertEqual(612226, CATALOG["totals"]["glossHits"])
        self.assertEqual(594471, CATALOG["totals"]["glossCurated"])
        self.assertEqual(0, CATALOG["totals"]["glossStubs"])
        self.assertEqual(0, CATALOG["totals"]["phoneticPending"])
        self.assertEqual(177, CATALOG["totals"]["englishGaps"])
        self.assertEqual(EARLIER + ["Luke", "John", "Acts", "Rom", "1Cor", "2Cor", "Gal", "Eph", "Phil", "Col", "1Thess", "2Thess", "1Tim", "2Tim", "Titus", "Phlm", "Heb", "Jas", "1Pet", "2Pet", "1John", "2John", "3John", "Jude", "Rev"], [b["osis"] for b in CATALOG["books"]])
        self.assertEqual(list(range(73)), [b["order"] for b in CATALOG["books"]])
        for osis, spec in BOOKS.items():
            summary = next(b for b in CATALOG["books"] if b["osis"] == osis)
            self.assertEqual(spec["title"], summary["title"])
            self.assertEqual("Gospels", summary["division"])
            self.assertEqual(spec["order"], summary["order"])
            self.assertEqual(spec["chapters"], summary["chapters"])
            self.assertEqual(spec["verses"], summary["verses"])
            pack = PACKS[osis]
            self.assertEqual("0.1.68-poc", pack["meta"]["version"])
            self.assertEqual("Gospels", pack["meta"]["division"])
            self.assertEqual(spec["verses"], len(pack["verses"]))
            self.assertEqual(spec["chapters"], len(pack["chapters"]))

    def test_reports_scriba_pins_and_counts(self):
        for osis, spec in BOOKS.items():
            rep = json.loads((REPORTS / f"pack_{spec['name']}.json").read_text(encoding="utf-8"))
            self.assertEqual(osis, rep["book"])
            self.assertEqual(spec["chapters"], rep["chapters"])
            self.assertEqual(spec["verses"], rep["verses"])
            self.assertEqual(spec["tokens"], rep["tokens"])
            self.assertEqual(spec["distinct"], rep["distinctWords"])
            self.assertEqual(0, rep["glossStubTokens"])
            self.assertEqual(spec["curated"], rep["curatedTokens"])
            self.assertEqual(spec["whitaker"], rep["whitakerTokens"])
            self.assertEqual(spec["tokens"], rep["curatedTokens"] + rep["whitakerTokens"])
            self.assertEqual(0, rep["phoneticPending"])
            self.assertEqual(spec["meta_gaps"], rep["metaGaps"])
            self.assertEqual(spec["reused"], rep["scribaRowsOnEarlierIds"])
            self.assertEqual(spec["new"], rep["newGlossEntries"])
            self.assertEqual(len(GLOSSES) + 23, rep["glossCount"])
            self.assertEqual(json.loads((REPORTS / "pack_mark.json").read_text(encoding="utf-8"))["glossCount"], rep["glossCount"])
            raw = (DATA / f"{spec['name']}_scriba_final.json").read_bytes()
            self.assertEqual(spec["sha"], hashlib.sha256(raw).hexdigest())
            self.assertEqual(spec["rows"], len(ROWS[osis]))
            self.assertEqual(spec["reused"], sum(1 for r in ROWS[osis] if r["oldKey"]))
            self.assertEqual(spec["new"], sum(1 for r in ROWS[osis] if not r["oldKey"]))
            self.assertEqual(spec["tokens"], sum(len(r["tokenRefs"].split()) for r in ROWS[osis]))
            words = [w for v in PACKS[osis]["verses"] for w in v["words"]]
            self.assertEqual(0, sum(1 for w in words if str(w["glossId"]).startswith("stub:")))
            self.assertEqual([], [w["glossId"] for w in words if w["glossId"] not in GLOSSES])

    def test_drbo_exact_parity_restores_and_sources(self):
        self.assertEqual(1334, len(DRBO_FILE["pages"]))
        self.assertEqual(35804, len(DRBO))
        self.assertEqual("c9cc5294a4434b551e5f31e3442a3f5a0786c21c2a703592e94df2433930e2b9", B.DRBO_DOUAY_SHA256)
        self.assertEqual("c9cc5294a4434b551e5f31e3442a3f5a0786c21c2a703592e94df2433930e2b9", hashlib.sha256(B.DRBO_DOUAY.read_bytes()).hexdigest())
        for osis in BOOKS:
            for v in PACKS[osis]["verses"]:
                self.assertEqual(DRBO[v["id"]], v["english"]["text"], v["id"])
                self.assertNotIn("dummy", v["english"]["text"].lower(), v["id"])
        self.assertEqual({}, B.DRBO_RESTORES["Luke"])
        self.assertEqual({(15, n) for n in range(1, 10)}, set(B.DRBO_RESTORES["John"]))
        self.assertEqual({(4, 17): (4, 16), (15, 10): (15, 1)}, B.DOUAY_SOURCES["John"])
        self.assertEqual([], PACKS["Luke"]["meta"]["gaps"])
        self.assertEqual([f"John.15.{n}" for n in range(1, 10)], [g["vulgate"] for g in PACKS["John"]["meta"]["gaps"]])
        self.assertEqual({"drbo_restore"}, {g["resolution"] for g in PACKS["John"]["meta"]["gaps"]})
        for n in range(1, 10):
            verse = next(v for v in PACKS["John"]["verses"] if v["id"] == f"John.15.{n}")
            self.assertEqual("Douay-Rheims Challoner (drbo.org)", verse["english"]["source"])
        for ch in range(1, 25):
            self.assertIn(f"https://www.drbo.org/chapter/49{ch:03d}.htm", SOURCES_MD)
        for ch in range(1, 22):
            self.assertIn(f"https://www.drbo.org/chapter/50{ch:03d}.htm", SOURCES_MD)
        self.assertIn("### Douay OCR fixes, Luke and John", SOURCES_MD)
        self.assertEqual(28, len(B.LUKE_DOUAY_FIXES))
        self.assertEqual(11, len(B.JOHN_DOUAY_FIXES))

    def test_zero_control_characters_stubs_and_agent_names(self):
        B.reject_gloss_control_characters(GLOSSES)
        for osis, spec in BOOKS.items():
            for path in (DATA / f"{spec['name']}_scriba_final.json", DATA / f"{spec['name']}_key_reuse_map.csv"):
                text = path.read_text(encoding="utf-8")
                self.assertEqual([], [c for c in text if (ord(c) < 0x20 and c != "\n") or ord(c) == 0x7F], path.name)
            pack_text = json.dumps(PACKS[osis], ensure_ascii=False)
            self.assertEqual([], [c for c in pack_text if ord(c) < 0x20 or ord(c) == 0x7F], osis)
            for r in ROWS[osis]:
                self.assertTrue(r["proposedPrimary"].strip(), r["glossKey"])
                self.assertNotIn("skin disease", r["proposedPrimary"].lower(), r["glossKey"])
                self.assertFalse(r["glossKey"].startswith("stub:"), r["glossKey"])
                if not r["oldKey"]:
                    self.assertIn(r["glossKey"], GLOSSES, r["glossKey"])
                    self.assertEqual([], user_notes.agent_text_in(GLOSSES[r["glossKey"]]), r["glossKey"])
        self.assertEqual("scriba; noun m. nom. pl.", user_notes.AGENT_EXEMPT_FIELDS[("curated:scribae_c8v3_john", "definition")])

    def test_future_perfect_and_greek_check_notes(self):
        for osis, spec in BOOKS.items():
            fp = [r for r in ROWS[osis] if re.search(r"fut\. ?perf", r.get("parse") or "")]
            self.assertEqual(spec["fp_rows"], len(fp), osis)
            self.assertEqual(spec["fp_tokens"], sum(len(r["tokenRefs"].split()) for r in fp), osis)
            for r in fp:
                self.assertFalse(r.get("sourceCheck"), r["glossKey"])
                for ref in r["tokenRefs"].split():
                    g = shipped(osis, ref)
                    self.assertIn("will have", g["primary"], (osis, ref, g["id"]))
                    self.assertEqual("Future perfect.", g.get("note"), (osis, ref, g["id"]))
            checked = [r for r in ROWS[osis] if r.get("sourceCheck")]
            self.assertEqual(spec["greek_checks"], len(checked), osis)
            for r in checked:
                self.assertFalse(r["oldKey"], r["glossKey"])
                g = GLOSSES[r["glossKey"]]
                self.assertEqual(f"curated Biblical Latin ({osis}); Greek check", g["source"], r["glossKey"])
                self.assertIn("Greek check:", g.get("note") or "", r["glossKey"])
            own = [gid for gid, g in GLOSSES.items() if g.get("source") == f"curated Biblical Latin ({osis}); Greek check"]
            self.assertEqual(spec["greek_checks"], len(own), osis)

    def test_catholic_study_notes_are_kept(self):
        for gid in ("curated:leprosi_luke", "curated:obumbrabit_c1v35_luke", "curated:plena_c1v28_luke", "curated:quotidianum_c11v3_luke"):
            self.assertTrue((GLOSSES[gid].get("note") or "").strip(), gid)
            self.assertNotEqual("Gloss ≠ verse translation.", GLOSSES[gid]["note"], gid)
        self.assertIn("immaculate conception", GLOSSES["curated:plena_c1v28_luke"]["note"].lower())
        logos = [g for g in GLOSSES.values() if (g.get("note") or "").startswith("Translates Greek Logos")]
        self.assertEqual(3, len(logos))

    def test_key_reuse_maps_are_lf_only_with_invariants(self):
        for osis, spec in BOOKS.items():
            path = DATA / f"{spec['name']}_key_reuse_map.csv"
            raw = path.read_bytes()
            self.assertNotIn(b"\r", raw, path.name)
            with path.open("r", encoding="utf-8", newline="") as f:
                reader = csv.DictReader(f)
                rows = list(reader)
            self.assertEqual(["key", "surface", "firstRef", f"occurrences{osis}", "sameWording", "proposedPrimary", "shippedPrimary", "note"], reader.fieldnames)
            self.assertEqual(spec["reused"], len(rows), osis)
            reused = {r["glossKey"] for r in ROWS[osis] if r["oldKey"]}
            self.assertEqual(reused, {r["key"] for r in rows}, osis)
            for row in rows:
                self.assertEqual("False", row["sameWording"], (osis, row["key"]))
                self.assertIn(row["key"], GLOSSES, (osis, row["key"]))
                self.assertEqual(GLOSSES[row["key"]]["primary"], row["shippedPrimary"], (osis, row["key"]))
            rep = json.loads((REPORTS / f"pack_{spec['name']}.json").read_text(encoding="utf-8"))
            self.assertEqual(len(rows), rep["scribaRowsOnEarlierIds"], osis)
            self.assertEqual(spec["new"], sum(1 for r in ROWS[osis] if r["glossKey"].endswith(f"_{spec['name']}") or f"_{spec['name']}" in r["glossKey"] and not r["oldKey"]), osis)

    def test_dominus_mundus_filii_joseph_and_lepra(self):
        sir = {"4.11#3", "4.15#4", "4.19#3", "5.7#3", "12.21#14", "20.15#15"}
        domine_john = surface_tokens("John", lambda s: s.lower() == "domine")
        self.assertEqual(33, len(domine_john))
        for ref, w in domine_john:
            verse = "John." + ref.split("#")[0]
            if ref in sir:
                self.assertEqual("curated:domine_sir_matt", w["glossId"], ref)
                self.assertRegex(DRBO[verse], r"\bSir\b", ref)
            else:
                self.assertNotEqual("curated:domine_sir_matt", w["glossId"], ref)
                self.assertNotRegex(DRBO[verse], r"\bSir\b", ref)
        domine_luke = surface_tokens("Luke", lambda s: s.lower() == "domine")
        self.assertEqual(29, len(domine_luke))
        sir_luke = {"13.8#5", "14.22#3"}
        for ref, w in domine_luke:
            if ref in sir_luke:
                self.assertEqual("curated:domine_sir_matt", w["glossId"], ref)
                self.assertEqual("sir", GLOSSES[w["glossId"]]["primary"], ref)
            else:
                self.assertNotEqual("curated:domine_sir_matt", w["glossId"], ref)
                self.assertNotRegex(DRBO["Luke." + ref.split("#")[0]], r"\bSir\b", ref)
        self.assertEqual("curated:dominis_masters_matt", TOKENS["Luke"]["16.13#4"]["glossId"])
        self.assertEqual("curated:domino_master_matt", TOKENS["Luke"]["14.21#5"]["glossId"])
        self.assertEqual("curated:domino_master_matt", TOKENS["Luke"]["16.5#10"]["glossId"])
        self.assertEqual("curated:domino_master_john", TOKENS["John"]["13.16#8"]["glossId"])
        self.assertEqual("curated:domino_master_john", TOKENS["John"]["15.20#11"]["glossId"])
        self.assertNotIn("curated:dominis_luke", GLOSSES)
        self.assertNotIn("curated:domino_master_luke", GLOSSES)
        yhwh = {"Luke": {"3.4#14", "4.8#7", "4.12#9", "4.18#1", "4.19#12", "10.27#4", "13.35#22", "19.38#7", "20.37#11", "20.42#8"}, "John": {"1.23#8", "12.13#15", "12.38#14"}}
        for osis in BOOKS:
            for ref, w in surface_tokens(osis, lambda s: s.lower().startswith("domin")):
                g = GLOSSES[w["glossId"]]
                if "YHWH" in g["primary"]:
                    self.assertIn(ref, yhwh[osis], (osis, ref, w["la"], g["primary"]))
        for osis in BOOKS:
            for ref, w in surface_tokens(osis, lambda s: s.lower() in ("mundus", "mundum", "mundo", "mundi")):
                g = GLOSSES[w["glossId"]]
                if "clean" in g["primary"]:
                    self.assertIn((osis, ref), {("John", "13.10#14"), ("John", "13.10#18"), ("John", "13.11#11"), ("John", "15.3#2")}, (osis, ref, w["la"]))
                else:
                    self.assertIn("world", g["primary"], (osis, ref, w["la"], g["primary"]))
        for osis in BOOKS:
            for ref, w in surface_tokens(osis, lambda s: s == "Filii"):
                g = GLOSSES[w["glossId"]]
                if (osis, ref) == ("Luke", "20.34#4"):
                    self.assertEqual("sons", g["primary"])
                else:
                    self.assertEqual("of the Son", g["primary"], (osis, ref))
        for osis in BOOKS:
            for ref, w in surface_tokens(osis, lambda s: s == "Joseph"):
                g = GLOSSES[w["glossId"]]
                if (osis, ref) == ("John", "4.5#13"):
                    self.assertEqual("curated:joseph", w["glossId"])
                else:
                    self.assertEqual("curated:joseph_matt", w["glossId"], (osis, ref))
                    self.assertEqual("Joseph; proper name", g["definition"])
        lepra = surface_tokens("Luke", lambda s: "lepr" in s.lower())
        self.assertEqual(5, len(lepra))
        for ref, w in lepra:
            self.assertNotIn("skin disease", GLOSSES[w["glossId"]]["primary"].lower(), ref)
        self.assertEqual("lepers, leprous men", GLOSSES["curated:leprosi_luke"]["primary"])
        self.assertEqual("Sale (proper name)", shipped("Luke", "3.35#14")["primary"])
        for osis in BOOKS:
            for ref, w in TOKENS[osis].items():
                g = GLOSSES[w["glossId"]]
                if "proper name" in g["primary"].lower():
                    self.assertTrue(w["la"][0].isupper(), (osis, ref, w["la"], g["primary"]))

    def test_r2_critic_fixes_and_reuse_trap_scan(self):
        expect = {
            "Luke": {
                "3.33#5": "Aram", "3.24#8": "Janne", "3.27#14": "Neri", "3.27#5": "Resa", "3.27#2": "Joanna", "8.3#1": "Joanna", "24.10#5": "Joanna", "8.3#3": "of Chusa", "12.48#25": "they will ask (require)",
                "22.1#7": "Passover", "22.7#9": "Passover", "22.8#9": "Passover", "22.11#11": "Passover", "22.13#8": "Passover", "22.15#6": "Passover",
                "5.20#6": "are forgiven", "7.47#4": "are forgiven", "7.48#4": "are forgiven", "11.9#4": "ask! (pl.)",
                "16.3#14": "to dig", "4.23#8": "physician", "22.34#5": "Peter", "2.1#10": "Augustus",
                "1.15#13": "Holy", "1.41#17": "Holy", "1.67#7": "Holy", "2.26#5": "Holy", "3.16#26": "Holy", "4.1#4": "Holy", "10.21#5": "Holy",
                "3.2#3": "Annas", "2.36#2": "Anna (proper name: Hannah)", "9.19#9": "Elias", "13.8#5": "sir", "14.22#3": "sir",
                "5.20#1": "faith", "7.9#18": "faith", "17.5#6": "faith", "17.6#5": "faith", "18.8#13": "faith",
                "13.26#3": "we ate", "6.1#16": "they were eating", "15.16#9": "they were eating", "10.8#8": "eat! (pl.)", "15.23#7": "let us eat", "22.8#11": "let us eat", "24.41#14": "may be eaten",
                "17.8#21": "you will eat", "14.15#11": "will eat", "7.33#5": "eating", "7.34#3": "eating", "15.2#11": "eats", "9.17#1": "they ate", "17.8#14": "I may eat", "22.11#15": "I may eat", "12.22#13": "you (pl.) may eat", "12.29#5": "you (pl.) may eat",
                "12.10#8": "will be forgiven", "12.10#18": "will be forgiven", "10.12#7": "more tolerable", "10.14#4": "more tolerable",
                "1.77#7": "remission, forgiveness", "3.3#10": "remission, forgiveness", "24.47#7": "remission, forgiveness", "4.19#2": "release (liberty)", "4.19#9": "release (liberty)",
                "2.38#13": "they were waiting for", "23.51#12": "he was waiting for", "7.19#19": "we look for", "7.20#21": "we look for", "8.40#12": "waiting for", "12.36#4": "waiting for",
                "3.25#2": "of Mathathias", "3.26#5": "of Mathathias", "22.48#4": "Judas", "1.39#13": "Juda (proper name: Judah)",
                "3.33#2": "Aminadab", "3.25#5": "Amos", "2.36#5": "Phanuel",
            },
            "John": {
                "1.42#17": "Cephas", "18.24#3": "Annas",
                "2.13#3": "Passover", "2.23#5": "Passover", "6.4#3": "Passover", "11.55#3": "Passover", "11.55#12": "Passover", "18.28#22": "Passover", "18.39#9": "Passover",
                "5.17#7": "now", "8.4#6": "now", "9.25#14": "now", "13.7#10": "now", "13.33#21": "now", "13.36#15": "now", "13.37#8": "now", "16.12#9": "now", "16.24#1": "now", "16.31#3": "now",
                "20.23#3": "are forgiven", "16.24#8": "ask! (pl.)", "1.33#29": "Holy", "3.5#14": "Holy", "18.13#4": "Annas",
                "9.6#8": "clay", "9.6#13": "clay", "9.11#6": "clay", "9.14#4": "clay", "9.15#11": "clay",
                "6.13#15": "they had eaten", "6.53#14": "to eat", "6.57#1": "eats", "6.58#12": "eats", "6.59#17": "eats", "13.18#14": "eats", "6.23#9": "they ate", "6.31#2": "they ate", "6.49#2": "they ate", "6.59#9": "they ate", "6.5#20": "they may eat",
                "15.7#12": "you (pl.) will ask", "16.26#6": "you (pl.) will ask", "5.3#9": "waiting for", "3.23#8": "Salim",
            },
        }
        for osis, refs in expect.items():
            for ref, primary in refs.items():
                self.assertEqual(primary, shipped(osis, ref)["primary"], (osis, ref))
        for ref in ("1.5#22", "1.7#8", "1.13#16", "1.24#5", "1.36#2", "1.40#7", "1.41#7", "1.41#18", "1.57#0"):
            self.assertEqual("curated:elisabeth_luke", TOKENS["Luke"][ref]["glossId"], ref)
            self.assertEqual("Elizabeth", shipped("Luke", ref)["primary"], ref)
        self.assertIn("Aramaic", GLOSSES["curated:cephas_john"]["definition"])
        self.assertTrue(GLOSSES["curated:aram_c3v33_luke"]["note"].startswith("Greek check:"))
        self.assertTrue(GLOSSES["curated:sancto_c3v5_john"]["note"].startswith("Greek check:"))
        self.assertEqual("curated:pascha_luke", TOKENS["John"]["2.13#3"]["glossId"])
        self.assertEqual("curated:modo", TOKENS["John"]["5.17#7"]["glossId"])
        bad = re.compile(r"chew|gnaw|masticat|lookout|attack|holy \(place\)|\bphase\b|\bmire\b", re.I)
        absent = 0
        for osis in BOOKS:
            for ref, w in TOKENS[osis].items():
                g = GLOSSES[w["glossId"]]
                self.assertIsNone(bad.search(g["primary"]), (osis, ref, w["la"], g["primary"]))
                note = g.get("note") or ""
                self.assertNotIn("is Absent", note, (osis, ref))
                self.assertNotIn("boy and child", note, (osis, ref))
                absent += note.count("is absent")
                if w["la"] in ("Aram", "Janne", "Neri", "Resa", "Joanna", "Chusæ", "Cephas", "Annas", "Augusto", "Petre", "Medice"):
                    self.assertNotIn(g["primary"].lower(), {"altar", "arcade", "to be spun", "res", "liquid measure", "bowl", "year", "august", "rock", "healing"}, (osis, ref, w["la"]))
        self.assertGreaterEqual(absent, 19)
        self.assertIn("his boy (son) lives", GLOSSES["curated:filius_c4v51_john"]["note"])

    def test_earlier_48_books_are_byte_identical_to_the_base(self):
        probe = subprocess.run(["git", "rev-parse", "--verify", BASE], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(0, probe.returncode, probe.stderr)
        self.assertEqual(48, len(EARLIER))
        for osis in EARLIER:
            rel = f"app/src/main/assets/data/books/{osis}.json.gz"
            base = subprocess.run(["git", "show", f"{BASE}:{rel}"], cwd=ROOT, capture_output=True, check=True).stdout
            self.assertEqual(base, (ROOT / rel).read_bytes(), osis)


if __name__ == "__main__":
    unittest.main()
