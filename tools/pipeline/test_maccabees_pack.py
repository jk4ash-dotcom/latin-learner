import csv
import gzip
import hashlib
import json
import re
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

ORDER = ["1Macc", "2Macc"]
BOOKS = {
    "1Macc": {
        "title": "1 Machabees",
        "version": "0.1.65-poc",
        "order": 44,
        "chapters": 16,
        "verses": 929,
        "tokens": 16615,
        "distinct": 3613,
        "curated": 16594,
        "whitaker": 21,
        "reused": 2744,
        "new": 962,
        "rows": 3706,
        "greek_checks": 102,
        "greek_changes": 3,
        "greek_notes": 99,
        "catholic_notes": 2,
        "fp_tokens": 20,
        "fp_exempt": ["reliqueritis"],
        "report": "pack_1macc.json",
        "final": "1maccabees_scriba_final.json",
        "reuse_csv": "1maccabees_key_reuse_map.csv",
        "sweep_sha": "74ecbb491b25a1a01f1d442501b1e861724963e6d9dabf2700437e501c7634a6",
        "fix_verses": 20,
        "fix_tuples": 22,
    },
    "2Macc": {
        "title": "2 Machabees",
        "version": "0.1.66-poc",
        "order": 45,
        "chapters": 15,
        "verses": 558,
        "tokens": 10498,
        "distinct": 4020,
        "curated": 10478,
        "whitaker": 20,
        "reused": 2769,
        "new": 1329,
        "rows": 4098,
        "greek_checks": 85,
        "greek_changes": 10,
        "greek_notes": 75,
        "catholic_notes": 6,
        "fp_tokens": 7,
        "fp_exempt": ["meminerit", "tentaveris"],
        "report": "pack_2macc.json",
        "final": "2maccabees_scriba_final.json",
        "reuse_csv": "2maccabees_key_reuse_map.csv",
        "sweep_sha": "8afb67ec189e9234888db24f06f1de9d45932fb2cecc43a3220c1b6ebc9b0f67",
        "fix_verses": 120,
        "fix_tuples": 146,
    },
}

PACKS = {
    b["osis"]: json.loads(gzip.decompress((ASSETS / b["assetGz"].removeprefix("data/")).read_bytes()))
    for b in CATALOG["books"]
}


class MaccabeesPackTest(unittest.TestCase):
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
        self.assertIn("1 Machabees, 2 Machabees, Matthew, Mark, Luke, John, Acts, Romans, 1 Corinthians, 2 Corinthians, Galatians, Ephesians, Philippians, Colossians, 1 Thessalonians, 2 Thessalonians, 1 Timothy, 2 Timothy, Titus, Philemon, Hebrews, James, 1 Peter, 2 Peter, 1 John, 2 John, 3 John, Jude and Revelation (POC)", CATALOG["scope"])
        self.assertIn("1 Machabees, 2 Machabees, Matthew, Mark, Luke, John, Acts, Romans, 1 Corinthians, 2 Corinthians, Galatians, Ephesians, Philippians, Colossians, 1 Thessalonians, 2 Thessalonians, 1 Timothy, 2 Timothy, Titus, Philemon, Hebrews, James, 1 Peter, 2 Peter, 1 John, 2 John, 3 John, Jude, Revelation)", CATALOG["navOrder"])
        self.assertEqual(ORDER, [b["osis"] for b in CATALOG["books"][-29:-27]])
        gradle = (ROOT / "app" / "build.gradle.kts").read_text(encoding="utf-8")
        self.assertIn("versionCode = 74", gradle)
        self.assertIn('versionName = "0.1.73-poc"', gradle)
        titles = (ROOT / "app" / "src" / "main" / "java" / "com" / "latinpoc" / "learner" / "data" / "BookTitles.kt").read_text(encoding="utf-8")
        self.assertIn('"1Macc" to "1 Machabees"', titles)
        self.assertIn('"2Macc" to "2 Machabees"', titles)
        pin = (ROOT / "app" / "src" / "test" / "java" / "com" / "latinpoc" / "learner" / "ShippedCatalogPinTest.kt").read_text(encoding="utf-8")
        self.assertIn("assertEquals(74, BuildConfig.VERSION_CODE)", pin)
        self.assertIn('assertEquals("0.1.73-poc", repo.metaVersion)', pin)

    def test_per_book_counts_real_telemetry_and_zero_stubs(self):
        for osis, spec in BOOKS.items():
            pack = PACKS[osis]
            report = json.loads((REPORTS / spec["report"]).read_text(encoding="utf-8"))
            self.assertEqual(spec["version"], pack["meta"]["version"])
            self.assertEqual(spec["title"], pack["meta"]["title"])
            self.assertEqual("Historical books", pack["meta"]["division"])
            self.assertEqual(spec["chapters"], report["chapters"])
            self.assertEqual(spec["verses"], report["verses"])
            self.assertEqual(spec["tokens"], report["tokens"])
            self.assertEqual(spec["distinct"], report["distinctWords"])
            self.assertEqual(0, report["glossStubTokens"])
            self.assertEqual(0, report["phoneticPending"])
            self.assertEqual(0, report["metaGaps"])
            self.assertEqual(spec["curated"], report["curatedTokens"])
            self.assertEqual(spec["whitaker"], report["whitakerTokens"])
            self.assertEqual(spec["reused"], report["scribaRowsOnEarlierIds"])
            self.assertEqual(spec["new"], report["newGlossEntries"])
            words = [w for v in pack["verses"] for w in v["words"]]
            curated = sum(1 for w in words if not str(w["glossId"]).startswith("w:"))
            whitaker = len(words) - curated
            self.assertEqual((spec["curated"], spec["whitaker"]), (curated, whitaker))

    def test_drbo_parity_zero_restores_and_counted_ocr_fixes(self):
        drbo_obj = json.loads(B.DRBO_DOUAY.read_text(encoding="utf-8"))
        self.assertEqual(1334, len(drbo_obj["pages"]))
        self.assertEqual(35804, len(drbo_obj["verses"]))
        self.assertEqual("c9cc5294a4434b551e5f31e3442a3f5a0786c21c2a703592e94df2433930e2b9", hashlib.sha256(B.DRBO_DOUAY.read_bytes()).hexdigest())
        self.assertIn("### Douay OCR fixes, 1 and 2 Machabees", SOURCES_MD)
        for osis, spec in BOOKS.items():
            self.assertEqual({}, B.DRBO_RESTORES[osis])
            fixes = B.DOUAY_FIXES[osis][0]
            self.assertEqual(spec["fix_verses"], len(fixes))
            self.assertEqual(spec["fix_tuples"], sum(len(v) for v in fixes.values()))
            for v in PACKS[osis]["verses"]:
                self.assertEqual(DRBO[v["id"]], v["english"]["text"], v["id"])

    def test_greek_checks_catholic_notes_fp_and_hygiene(self):
        for osis, spec in BOOKS.items():
            data = json.loads((DATA / spec["final"]).read_text(encoding="utf-8"))
            self.assertEqual(spec["sweep_sha"], data["greekSweepSha256"])
            self.assertEqual(spec["rows"], len(data["rows"]))
            self.assertEqual(spec["fp_tokens"], data["fpTokens"])
            self.assertEqual(spec["fp_exempt"], data["fpExemptPsubj"])
            src_checks = [r for r in data["rows"] if r.get("sourceCheck")]
            self.assertEqual(spec["greek_checks"], len(src_checks))
            changes = [r for r in src_checks if r["sourceCheck"].endswith(":CHANGE")]
            notes = [r for r in src_checks if r["sourceCheck"].endswith(":NOTE")]
            self.assertEqual(spec["greek_changes"], len(changes))
            self.assertEqual(spec["greek_notes"], len(notes))
            for r in changes:
                self.assertTrue(r["note"].startswith("Latin is broader; Greek check:"), r["glossKey"])
                self.assertTrue(GLOSSES[r["glossKey"]]["source"].endswith("Greek check"))
            for r in notes:
                self.assertIn("Greek check:", r["note"])
                self.assertTrue(GLOSSES[r["glossKey"]]["source"].endswith("Greek check"))
            cath = [r for r in data["rows"] if "Catholic biblical scholarship" in (r.get("note") or "")]
            self.assertEqual(spec["catholic_notes"], len(cath))
            for r in data["rows"]:
                g = GLOSSES[r["glossKey"]]
                self.assertEqual([], user_notes.agent_text_in(g), r["glossKey"])
                self.assertNotIn("skin disease", g["primary"].lower())
                self.assertNotIn("skin disease", (g.get("note") or "").lower())
                self.assertIsNone(re.search(r"\d+:\d+/\d+:\d+", g.get("note") or ""))
                if r["stubStatus"] == "new_own_book" and re.search(r"fut\. ?perf", r["parse"]):
                    self.assertIn("will have ", g["primary"].lower(), r["glossKey"])
                    self.assertEqual("Future perfect.", g["note"], r["glossKey"])
            csv_path = DATA / spec["reuse_csv"]
            raw = csv_path.read_bytes()
            self.assertNotIn(b"\r\n", raw)
            with csv_path.open("r", encoding="utf-8", newline="") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(spec["reused"], len(rows))
            self.assertTrue(all(r["same wording"] == "False" for r in rows))

    def test_fixed_glosses_and_slash_free_notes(self):
        words = {
            osis: {v["id"]: v["words"] for v in PACKS[osis]["verses"]}
            for osis in ORDER
        }

        def shipped(osis, ref, idx, la):
            w = words[osis][f"{osis}.{ref}"][idx]
            self.assertEqual(la, w["la"], (osis, ref, idx))
            return str(w["glossId"]), GLOSSES[str(w["glossId"])]

        antiochi = 0
        alcimus = 0
        phoenicis = 0
        for osis in ORDER:
            for vid, ws in words[osis].items():
                for w in ws:
                    gid = str(w["glossId"])
                    g = GLOSSES[gid]
                    if w["la"] == "Antiochi":
                        antiochi += 1
                        self.assertEqual("of Antiochus", g["primary"], (vid, gid))
                    if w["la"].lower() in ("alcimus", "alcimum", "alcimo", "alcimi"):
                        alcimus += 1
                        self.assertIn("Alcimus", g["primary"], (vid, gid))
                        self.assertNotIn("plantain", g["primary"].lower(), (vid, gid))
                    if w["la"] == "Phœnicis":
                        phoenicis += 1
                        self.assertEqual("of Phoenicia", g["primary"], (vid, gid))
                        self.assertNotIn("phoenix", g["primary"].lower(), (vid, gid))
        self.assertEqual(14, antiochi)
        self.assertEqual(15, alcimus)
        self.assertEqual(4, phoenicis)
        self.assertEqual("to the Romans", shipped("1Macc", "8.23", 2, "Romanis")[1]["primary"])
        self.assertEqual("by the Romans", shipped("1Macc", "14.40", 7, "Romanis")[1]["primary"])
        self.assertEqual("Tryphon", shipped("1Macc", "15.39", 23, "Typhonem")[1]["primary"])
        self.assertEqual("Cos (island)", shipped("1Macc", "15.23", 34, "Coo")[1]["primary"])
        self.assertEqual("you (pl.) resist", shipped("1Macc", "2.33", 4, "Resistitis")[1]["primary"])
        for ref, idx, la, gid, primary in (
            ("8.30", 14, "voluerint", "curated:voluerint_1macc", "they will have wished"),
            ("10.32", 20, "elegerit", "curated:elegerit_1macc", "he will have chosen"),
        ):
            got, g = shipped("1Macc", ref, idx, la)
            self.assertEqual(gid, got)
            self.assertEqual(primary, g["primary"])
            self.assertIn("will have ", g["primary"])
            self.assertEqual("Future perfect.", g["note"])
        own = {
            str(w["glossId"])
            for osis in ORDER
            for ws in words[osis].values()
            for w in ws
            if "_1macc" in str(w["glossId"]) or "_2macc" in str(w["glossId"])
        }
        self.assertEqual(2291, len(own))
        self.assertEqual([], sorted(k for k in own if "/" in (GLOSSES[k].get("note") or "")))

    def test_proper_name_fallback_fixes(self):
        words = {
            osis: {v["id"]: v["words"] for v in PACKS[osis]["verses"]}
            for osis in ORDER
        }
        for osis, ref, idx, la, gid, primary, definition in (
            ("1Macc", "4.33", 0, "Dejice", "curated:dejice_1macc", "cast down", "dejicio; verb 3rd impv. act. 2nd sg."),
            ("1Macc", "5.19", 4, "Præestote", "curated:praeestote_1macc", "take charge of", "praesum; verb irreg. fut. impv. act. 2nd pl."),
            ("1Macc", "8.9", 5, "Helladam", "curated:helladam_1macc", "Greece", "Hellas; noun f. acc. sg."),
            ("2Macc", "1.22", 0, "Utque", "curated:utque_2macc", "and when", "ut + -que; conj. + enclitic"),
            ("2Macc", "12.2", 18, "Cypriarches", "curated:cypriarches_2macc", "governor of Cyprus", "Cypriarches; noun m. nom. sg."),
            ("2Macc", "12.32", 2, "Pentecosten", "curated:pentecosten_2macc", "Pentecost", "Pentecoste; noun f. acc. sg."),
            ("2Macc", "4.30", 12, "Antiochidi", "curated:antiochidi_2macc", "to Antiochis", "Antiochis; noun f. dat. sg."),
        ):
            w = words[osis][f"{osis}.{ref}"][idx]
            self.assertEqual(la, w["la"], (osis, ref, idx))
            self.assertEqual(gid, str(w["glossId"]), (osis, ref, idx))
            self.assertEqual(primary, GLOSSES[gid]["primary"], gid)
            self.assertEqual(definition, GLOSSES[gid]["definition"], gid)
            self.assertNotIn("(proper name)", GLOSSES[gid]["primary"], gid)
        own = {
            str(w["glossId"])
            for osis in ORDER
            for ws in words[osis].values()
            for w in ws
            if "_1macc" in str(w["glossId"]) or "_2macc" in str(w["glossId"])
        }
        fallback = {
            w["la"].strip(".,;:")
            for osis in ORDER
            for ws in words[osis].values()
            for w in ws
            if str(w["glossId"]) in own and "(proper name)" in GLOSSES[str(w["glossId"])]["primary"]
        }
        self.assertEqual([], sorted(s for s in fallback if not s[:1].isupper()))
        self.assertEqual([], sorted(fallback & {"Dejice", "Præestote", "Helladam", "Utque", "Cypriarches", "Pentecosten", "Antiochidi"}))


    def test_r2_no_control_characters_in_glosses_or_scriba_sources(self):
        def strings(value):
            if isinstance(value, str):
                yield value
            elif isinstance(value, dict):
                for k, v in value.items():
                    yield k
                    yield from strings(v)
            elif isinstance(value, list):
                for v in value:
                    yield from strings(v)

        sources = {
            "glosses.json.gz": GLOSSES,
            "1maccabees_scriba_final.json": json.loads((DATA / "1maccabees_scriba_final.json").read_text(encoding="utf-8")),
            "2maccabees_scriba_final.json": json.loads((DATA / "2maccabees_scriba_final.json").read_text(encoding="utf-8")),
        }
        for name, obj in sources.items():
            bad = [t for t in strings(obj) if any(ord(c) < 0x20 or ord(c) == 0x7F for c in t)]
            self.assertEqual([], bad[:5], name)

    def test_r2_critic_gloss_fixes(self):
        words = {
            osis: {v["id"]: v["words"] for v in PACKS[osis]["verses"]}
            for osis in ORDER
        }
        for osis, ref, idx, la, gid, primary, definition in (
            ("1Macc", "1.41", 17, "honores", "curated:honores_1macc", "honours", "honor; noun m. acc. pl."),
            ("2Macc", "4.15", 3, "honores", "curated:honores_1macc", "honours", "honor; noun m. acc. pl."),
            ("2Macc", "4.15", 1, "patrios", "curated:patrios_2macc", "ancestral", "patrius; adj. m. acc. pl."),
            ("2Macc", "4.15", 6, "græcas", "curated:graecas_2macc", "Greek", "Graecus; adj. f. acc. pl."),
            ("2Macc", "4.15", 7, "glorias", "curated:glorias_2macc", "glories", "gloria; noun f. acc. pl."),
            ("2Macc", "4.15", 9, "arbitrabantur", "curated:arbitrabantur_2macc", "considered, esteemed", "arbitror; verb 1st dep. impf. ind. 3rd pl."),
            ("2Macc", "6.29", 24, "arbitrabantur", "curated:arbitrabantur_2macc", "considered, esteemed", "arbitror; verb 1st dep. impf. ind. 3rd pl."),
            ("1Macc", "1.6", 3, "decidit", "curated:decidit_1macc", "fell down, laid himself down", "decido; verb perf. ind. act. 3rd sg."),
            ("1Macc", "6.8", 14, "decidit", "curated:decidit_1macc", "fell down, laid himself down", "decido; verb perf. ind. act. 3rd sg."),
            ("1Macc", "1.46", 3, "libros", "curated:libros_eccl", "books", "liber; noun m. acc. pl."),
            ("1Macc", "1.59", 1, "libros", "curated:libros_eccl", "books", "liber; noun m. acc. pl."),
            ("1Macc", "3.48", 2, "libros", "curated:libros_eccl", "books", "liber; noun m. acc. pl."),
            ("1Macc", "12.9", 8, "libros", "curated:libros_eccl", "books", "liber; noun m. acc. pl."),
            ("2Macc", "2.13", 16, "libros", "curated:libros_eccl", "books", "liber; noun m. acc. pl."),
            ("2Macc", "4.3", 11, "necessarios", "curated:necessarios_2macc", "friends, kinsmen", "necessarius; noun m. acc. pl."),
            ("1Macc", "10.39", 13, "necessarios", "curated:necessarios_1macc", "necessary", "necessari; adj. acc. pl."),
        ):
            w = words[osis][f"{osis}.{ref}"][idx]
            self.assertEqual(la, w["la"], (osis, ref, idx))
            self.assertEqual(gid, str(w["glossId"]), (osis, ref, idx))
            self.assertNotEqual("curated:honores_f1", str(w["glossId"]), (osis, ref, idx))
            self.assertEqual(primary, GLOSSES[gid]["primary"], gid)
            self.assertEqual(definition, GLOSSES[gid]["definition"], gid)
        for osis in ORDER:
            for vid, ws in words[osis].items():
                for w in ws:
                    if w["la"].lower() == "honores":
                        self.assertEqual("curated:honores_1macc", str(w["glossId"]), vid)
                    if w["la"].lower() == "libros":
                        self.assertEqual("curated:libros_eccl", str(w["glossId"]), vid)
        with (DATA / "2maccabees_key_reuse_map.csv").open("r", encoding="utf-8", newline="") as fh:
            rows = list(csv.DictReader(fh))
        self.assertEqual(2769, len(rows))
        self.assertEqual([], [r for r in rows if r["older id"] == "curated:necessarios_1macc"])

    def test_r3_control_character_guard_rejects_control_characters(self):
        clean = {"curated:x": {"id": "curated:x", "primary": "had committed", "senses": ["had committed"], "note": "Gloss \u2260 verse translation."}}
        self.assertIsNone(B.reject_gloss_control_characters(clean))
        for bad in ("\x01", "\x7f"):
            for field in ("primary", "note", "definition", "source"):
                gloss = {"curated:x": {**clean["curated:x"], field: f"had{bad}committed"}}
                with self.assertRaises(ValueError, msg=(repr(bad), field)):
                    B.reject_gloss_control_characters(gloss)
            gloss = {"curated:x": {**clean["curated:x"], "senses": [f"had{bad}committed"]}}
            with self.assertRaises(ValueError, msg=repr(bad)):
                B.reject_gloss_control_characters(gloss)
            with self.assertRaises(ValueError, msg=repr(bad)):
                B.reject_gloss_control_characters({f"curated:x{bad}": clean["curated:x"]})

    def test_r3_critic_fixes(self):
        words = {v["id"]: v["words"] for v in PACKS["2Macc"]["verses"]}
        w438 = words["2Macc.4.38"][19]
        w1417 = words["2Macc.14.17"][4]
        self.assertEqual(("commiserat", "curated:commiserat_2macc"), (w438["la"], str(w438["glossId"])))
        self.assertEqual(("commiserat", "curated:commiserat_2macc_b"), (w1417["la"], str(w1417["glossId"])))
        self.assertEqual("had committed", GLOSSES["curated:commiserat_2macc"]["primary"])
        self.assertEqual("had joined battle", GLOSSES["curated:commiserat_2macc_b"]["primary"])
        self.assertEqual("committo; verb plupf. ind. act. 3rd sg.", GLOSSES["curated:commiserat_2macc_b"]["definition"])
        for vid, ws in words.items():
            for w in ws:
                if w["la"].lower() == "commiserat":
                    expected = "curated:commiserat_2macc_b" if vid == "2Macc.14.17" else "curated:commiserat_2macc"
                    self.assertEqual(expected, str(w["glossId"]), vid)
        rows = json.loads((DATA / "2maccabees_scriba_final.json").read_text(encoding="utf-8"))["rows"]
        occ = [r for r in rows if r["glossKey"] == "curated:occursantibus_2macc"]
        self.assertEqual(1, len(occ))
        self.assertEqual("occurso", occ[0]["lemma"])
        self.assertEqual([], [r["glossKey"] for r in rows if r["lemma"] == "ocurso"])
        self.assertEqual("occurso; verb part. pres. act. dat./abl. pl.", GLOSSES["curated:occursantibus_2macc"]["definition"])


if __name__ == "__main__":
    unittest.main()
