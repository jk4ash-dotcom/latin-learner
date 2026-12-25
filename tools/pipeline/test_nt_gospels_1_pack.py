import csv
import gzip
import hashlib
import json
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
DRBO = json.loads(B.DRBO_DOUAY.read_text(encoding="utf-8"))["verses"]
SOURCES_MD = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")

BOOKS = {
    "Matt": {
        "title": "Matthew",
        "version": "0.1.67-poc",
        "division": "Gospels",
        "order": 46,
        "chapters": 28,
        "verses": 1070,
        "tokens": 16543,
        "distinct": 3934,
        "curated": 16517,
        "whitaker": 26,
        "reused": 3129,
        "new": 893,
        "rows": 4022,
        "greek_checks": 76,
        "fp_tokens": 67,
        "fp_exempt": ['juraveris'],
        "report": "pack_matt.json",
        "final": "matthew_scriba_final.json",
        "reuse_csv": "matthew_key_reuse_map.csv",
        "sweep_sha": "08bfa07c2b5e1bc3bc3c8bdcf04b7dc995b9865cb34cbc8deddbe1f9f7bd069a",
        "meta_gaps": 2,
    },
    "Mark": {
        "title": "Mark",
        "version": "0.1.67-poc",
        "division": "Gospels",
        "order": 47,
        "chapters": 16,
        "verses": 677,
        "tokens": 10311,
        "distinct": 2908,
        "curated": 10293,
        "whitaker": 18,
        "reused": 2513,
        "new": 451,
        "rows": 2964,
        "greek_checks": 54,
        "fp_tokens": 47,
        "fp_exempt": ['prohibueritis'],
        "report": "pack_mark.json",
        "final": "mark_scriba_final.json",
        "reuse_csv": "mark_key_reuse_map.csv",
        "sweep_sha": "a238d8f2a4938727547a3ee067abc2e0ea2100f46237a1cc761855314c95a332",
        "meta_gaps": 0,
    },
}

PACKS = {
    b["osis"]: json.loads(gzip.decompress((ASSETS / b["assetGz"].removeprefix("data/")).read_bytes()))
    for b in CATALOG["books"]
}


class NtGospels1PackTest(unittest.TestCase):
    def test_catalog_totals_and_gospel_metadata(self):
        self.assertEqual("0.1.73-poc", CATALOG["version"])
        self.assertEqual("0.1.73-poc", B.PACK_VERSION)
        self.assertEqual(73, len(CATALOG["books"]))
        self.assertEqual(73, CATALOG["totals"]["books"])
        self.assertEqual(35809, CATALOG["totals"]["verses"])
        self.assertEqual(62585, CATALOG["totals"]["glosses"])
        self.assertEqual(0, CATALOG["totals"]["glossStubs"])
        self.assertEqual(0, CATALOG["totals"]["phoneticPending"])
        for osis, spec in BOOKS.items():
            summary = next(b for b in CATALOG["books"] if b["osis"] == osis)
            self.assertEqual(spec["title"], summary["title"])
            self.assertEqual(spec["division"], summary["division"])
            self.assertEqual(spec["order"], summary["order"])
            self.assertEqual(spec["chapters"], summary["chapters"])
            self.assertEqual(spec["verses"], summary["verses"])
            pack = PACKS[osis]
            self.assertEqual(spec["version"], pack["meta"]["version"])
            self.assertEqual(spec["division"], pack["meta"]["division"])
            self.assertEqual(spec["verses"], len(pack["verses"]))

    def test_reports_and_real_curated_whitaker_counts(self):
        for osis, spec in BOOKS.items():
            rep = json.loads((REPORTS / spec["report"]).read_text(encoding="utf-8"))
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

    def test_drbo_exact_parity_and_sources_hashes(self):
        self.assertEqual(1334, len(json.loads(B.DRBO_DOUAY.read_text(encoding="utf-8"))["pages"]))
        self.assertEqual("c9cc5294a4434b551e5f31e3442a3f5a0786c21c2a703592e94df2433930e2b9", B.DRBO_DOUAY_SHA256)
        for osis in BOOKS:
            for v in PACKS[osis]["verses"]:
                self.assertEqual(DRBO[v["id"]], v["english"]["text"], v["id"])
        for ch in range(1, 29):
            self.assertIn(f"https://www.drbo.org/chapter/47{ch:03d}.htm", SOURCES_MD)
        for ch in range(1, 17):
            self.assertIn(f"https://www.drbo.org/chapter/48{ch:03d}.htm", SOURCES_MD)

    def test_zero_control_characters_and_clean_learner_notes(self):
        B.reject_gloss_control_characters(GLOSSES)
        for osis, spec in BOOKS.items():
            raw = (DATA / spec["final"]).read_text(encoding="utf-8")
            data = json.loads(raw)
            for s in B.gloss_control_strings(data):
                self.assertFalse(any(ord(c) < 0x20 or ord(c) == 0x7F for c in s), (osis, s[:40]))
            for r in data["rows"]:
                self.assertTrue(r["proposedPrimary"].strip(), r["glossKey"])
                self.assertNotIn("/", r["note"], r["glossKey"])
                self.assertNotIn("skin disease", r["proposedPrimary"].lower(), r["glossKey"])
                if not r["oldKey"]:
                    self.assertEqual([], user_notes.agent_text_in(GLOSSES[r["glossKey"]]), r["glossKey"])

    def test_key_reuse_csvs_are_lf_only_and_same_wording_false(self):
        for osis, spec in BOOKS.items():
            csv_path = DATA / spec["reuse_csv"]
            raw = csv_path.read_bytes()
            self.assertNotIn(bytes([13]), raw, csv_path.name)
            with csv_path.open("r", encoding="utf-8", newline="") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(spec["reused"], len(rows), osis)
            for row in rows:
                self.assertEqual("False", row["same wording"], (osis, row["older id"]))
                self.assertIn(row["older id"], GLOSSES, (osis, row["older id"]))

    def test_key_gospel_glosses_and_polished_fixes(self):
        self.assertEqual("Scriptures", GLOSSES["curated:scripturas_matt"]["primary"])
        self.assertEqual("scriptura; noun f. acc. pl.", GLOSSES["curated:scripturas_matt"]["definition"])
        self.assertEqual("hypocrites", GLOSSES["curated:hypocritae_c23v14_matt"]["primary"])
        self.assertEqual("Jesus", GLOSSES["curated:jesus_matt"]["primary"])
        self.assertEqual("Mary", GLOSSES["curated:maria_matt"]["primary"])
        self.assertEqual("disciples", GLOSSES["curated:discipuli_matt"]["primary"])
        self.assertEqual("Peter", GLOSSES["curated:petrus_matt"]["primary"])
        self.assertEqual("Pilate", GLOSSES["curated:pilatus_matt"]["primary"])
        self.assertEqual("Barabbas", GLOSSES["curated:barrabas_mark"]["primary"])
        self.assertEqual("hail", GLOSSES["curated:ave_matt"]["primary"])
        self.assertEqual("arise (Aramaic)", GLOSSES["curated:cumi_mark"]["primary"])
        self.assertEqual("of the cock", GLOSSES["curated:galli_mark"]["primary"])
        self.assertEqual("lepers", GLOSSES["curated:leprosos_matt"]["primary"])
        self.assertEqual("lepers", GLOSSES["curated:leprosi_c11v5_matt"]["primary"])
        self.assertIn("supersubstantial", GLOSSES["curated:supersubstantialem_c6v11_matt"]["primary"])
        self.assertIn("perpetual virginity", GLOSSES["curated:donec_c1v25_matt"]["note"])
        self.assertIn("Real Presence", GLOSSES["curated:corpus_c26v26_matt"]["note"])
        self.assertIn("Real Presence", GLOSSES["curated:corpus_c14v22_mark"]["note"])
        self.assertEqual("Future perfect.", GLOSSES["curated:dimiseritis_c11v26_mark"]["note"])
        self.assertIn("will have", GLOSSES["curated:dimiseritis_c11v26_mark"]["primary"])


if __name__ == "__main__":
    unittest.main()
