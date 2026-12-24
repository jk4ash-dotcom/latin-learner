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
BASE = "nt2_base"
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
        "reused": 3760,
        "new": 731,
        "rows": 4491,
        "greek_checks": 64,
        "fp_rows": 66,
        "fp_tokens": 106,
        "meta_gaps": 0,
        "sha": "10ed4aac0ff8eabacb1d1d391bc02712e0cfe347b1bb201ce20ca524fa780238",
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
        "reused": 2194,
        "new": 428,
        "rows": 2622,
        "greek_checks": 59,
        "fp_rows": 45,
        "fp_tokens": 79,
        "meta_gaps": 9,
        "sha": "e5764d10cca1f33c3704ec436d1b3a0db481f67965a1369565395257ef970b6b",
    },
}

PACKS = {osis: json.loads(gzip.decompress((ASSETS / "books" / f"{osis}.json.gz").read_bytes())) for osis in EARLIER + ["Luke", "John"]}
ROWS = {osis: json.loads((DATA / f"{spec['name']}_scriba_final.json").read_text(encoding="utf-8"))["rows"] for osis, spec in BOOKS.items()}
TOKENS = {osis: {f"{v['chapter']}.{v['verse']}#{i}": w for v in PACKS[osis]["verses"] for i, w in enumerate(v["words"])} for osis in BOOKS}


def shipped(osis, ref):
    return GLOSSES[TOKENS[osis][ref]["glossId"]]


def surface_tokens(osis, predicate):
    return [(ref, w) for ref, w in TOKENS[osis].items() if predicate(w["la"])]


class NtGospels2PackTest(unittest.TestCase):
    def test_catalog_totals_and_gospel_metadata(self):
        self.assertEqual("0.1.68-poc", CATALOG["version"])
        self.assertEqual("0.1.68-poc", B.PACK_VERSION)
        self.assertEqual(50, len(CATALOG["books"]))
        self.assertEqual(50, CATALOG["totals"]["books"])
        self.assertEqual(31635, CATALOG["totals"]["verses"])
        self.assertEqual(57562, CATALOG["totals"]["glosses"])
        self.assertEqual(544691, CATALOG["totals"]["glossHits"])
        self.assertEqual(527033, CATALOG["totals"]["glossCurated"])
        self.assertEqual(0, CATALOG["totals"]["glossStubs"])
        self.assertEqual(0, CATALOG["totals"]["phoneticPending"])
        self.assertEqual(151, CATALOG["totals"]["englishGaps"])
        self.assertEqual(EARLIER + ["Luke", "John"], [b["osis"] for b in CATALOG["books"]])
        self.assertEqual(list(range(50)), [b["order"] for b in CATALOG["books"]])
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
        self.assertEqual(1163, len(DRBO_FILE["pages"]))
        self.assertEqual(31632, len(DRBO))
        self.assertEqual("a01a2a68660881284bc7e441ae896bdd00f2bc3f6a033f390a94785a8f535b4f", B.DRBO_DOUAY_SHA256)
        self.assertEqual("a01a2a68660881284bc7e441ae896bdd00f2bc3f6a033f390a94785a8f535b4f", hashlib.sha256(B.DRBO_DOUAY.read_bytes()).hexdigest())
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
        for ref, w in domine_luke:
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

    def test_earlier_48_books_are_byte_identical_to_the_base(self):
        probe = subprocess.run(["git", "rev-parse", "--verify", BASE], cwd=ROOT, capture_output=True, text=True)
        if probe.returncode != 0:
            self.skipTest("base tag not present")
        self.assertEqual(48, len(EARLIER))
        for osis in EARLIER:
            rel = f"app/src/main/assets/data/books/{osis}.json.gz"
            base = subprocess.run(["git", "show", f"{BASE}:{rel}"], cwd=ROOT, capture_output=True, check=True).stdout
            self.assertEqual(base, (ROOT / rel).read_bytes(), osis)


if __name__ == "__main__":
    unittest.main()
