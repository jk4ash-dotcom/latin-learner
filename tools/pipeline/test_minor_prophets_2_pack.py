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
PIPE_DATA = ROOT / "tools" / "pipeline" / "data"
DRBO_SHA = "c9cc5294a4434b551e5f31e3442a3f5a0786c21c2a703592e94df2433930e2b9"
BOOKS = {
    "Nah": {"file": "nahum", "title": "Nahum", "version": "0.1.59-poc", "order": 38, "chapters": [15, 13, 19],
            "verses": 47, "tokens": 853, "curated": 852, "whitaker": 1, "rows": 496, "reused": 409, "new": 87, "reuseMap": 19, "fp": 3,
            "exempt": {"3.17#29": "they have been"},
            "report": (3, 47, 853, 494, 0, 852, 1, 0, 0, 409, 87)},
    "Hab": {"file": "habakkuk", "title": "Habacuc", "version": "0.1.60-poc", "order": 39, "chapters": [17, 20, 19],
            "verses": 56, "tokens": 1003, "curated": 1001, "whitaker": 2, "rows": 571, "reused": 499, "new": 72, "reuseMap": 15, "fp": 4,
            "exempt": {},
            "report": (3, 56, 1003, 569, 0, 1001, 2, 0, 0, 499, 72)},
    "Zeph": {"file": "zephaniah", "title": "Sophonias", "version": "0.1.61-poc", "order": 40, "chapters": [18, 15, 20],
             "verses": 53, "tokens": 1066, "curated": 1064, "whitaker": 2, "rows": 535, "reused": 489, "new": 46, "reuseMap": 14, "fp": 2,
             "exempt": {},
             "report": (3, 53, 1066, 535, 0, 1064, 2, 0, 0, 489, 46)},
    "Hag": {"file": "haggai", "title": "Aggeus", "version": "0.1.62-poc", "order": 41, "chapters": [14, 24],
            "verses": 38, "tokens": 797, "curated": 794, "whitaker": 3, "rows": 349, "reused": 317, "new": 32, "reuseMap": 10, "fp": 3,
            "exempt": {},
            "report": (2, 38, 797, 346, 0, 794, 3, 0, 0, 317, 32)},
    "Zech": {"file": "zechariah", "title": "Zacharias", "version": "0.1.63-poc", "order": 42, "chapters": [21, 13, 10, 14, 11, 15, 14, 23, 17, 12, 17, 14, 9, 21],
             "verses": 211, "tokens": 4375, "curated": 4360, "whitaker": 15, "rows": 1393, "reused": 1259, "new": 134, "reuseMap": 14, "fp": 15,
             "exempt": {},
             "report": (14, 211, 4375, 1388, 0, 4360, 15, 0, 0, 1259, 134)},
    "Mal": {"file": "malachi", "title": "Malachias", "version": "0.1.64-poc", "order": 43, "chapters": [14, 17, 18, 6],
            "verses": 55, "tokens": 1220, "curated": 1219, "whitaker": 1, "rows": 566, "reused": 501, "new": 65, "reuseMap": 24, "fp": 10,
            "exempt": {},
            "report": (4, 55, 1220, 559, 0, 1219, 1, 0, 0, 501, 65)},
}
ORDER = list(BOOKS)
SCRIBA_SHA = {title: sha for title, (_, sha, _) in B.MINOR_PROPHET_ROWS.items()}
DOUAY_FIX_COUNTS = {"Nah": 1, "Hab": 0, "Zeph": 0, "Hag": 0, "Zech": 26, "Mal": 1}
DRBO_KEYS = {"Nah": 47, "Hab": 56, "Zeph": 53, "Hag": 38, "Zech": 211, "Mal": 55}


def load_gz(rel):
    return json.loads(gzip.decompress((DATA / rel).read_bytes()))


def words(pack):
    return [w for v in pack["verses"] for w in v["words"]]


def tokens(pack):
    return {f"{v['chapter']}.{v['verse']}#{i}": w for v in pack["verses"] for i, w in enumerate(v["words"])}


CATALOG = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
GLOSSES = load_gz("glosses.json.gz")
PACKS = {b["osis"]: load_gz(f"books/{b['osis']}.json.gz") for b in CATALOG["books"]}
EARLIER = [PACKS[b["osis"]] for b in CATALOG["books"] if b["osis"] not in BOOKS and b["osis"] not in ("Nah", "Hab", "Zeph", "Hag", "Zech", "Mal", "1Macc", "2Macc", "Matt", "Mark", "Luke", "John", "Acts", "Rom", "1Cor", "2Cor", "Gal", "Eph", "Phil", "Col", "1Thess", "2Thess", "1Tim", "2Tim", "Titus", "Phlm", "Heb", "Jas", "1Pet", "2Pet", "1John", "2John", "3John", "Jude", "Rev")]
DRAFTS = {b: json.loads((PIPE_DATA / f"{s['file']}_scriba_final.json").read_text(encoding="utf-8")) for b, s in BOOKS.items()}
DRBO = B.load_drbo_douay()
MISEREOR_FUTURE = "will have mercy"


class MinorProphets2PackTest(unittest.TestCase):
    def test_catalog_totals_and_book_metadata(self):
        self.assertEqual("0.1.73-poc", CATALOG["version"])
        self.assertEqual("0.1.73-poc", B.PACK_VERSION)
        self.assertEqual(73, CATALOG["totals"]["books"])
        self.assertEqual(73, len(CATALOG["books"]))
        self.assertEqual(35809, CATALOG["totals"]["verses"])
        self.assertEqual(62585, CATALOG["totals"]["glosses"])
        self.assertEqual(len(GLOSSES), CATALOG["totals"]["glosses"])
        self.assertEqual(612226, CATALOG["totals"]["glossHits"])
        self.assertEqual(594471, CATALOG["totals"]["glossCurated"])
        self.assertEqual(0, CATALOG["totals"]["glossStubs"])
        self.assertEqual(0, CATALOG["totals"]["phoneticPending"])
        self.assertEqual(177, CATALOG["totals"]["englishGaps"])
        self.assertEqual(ORDER, [b["osis"] for b in CATALOG["books"][-35:-29]])
        self.assertEqual(list(range(38, 44)), [b["order"] for b in CATALOG["books"][-35:-29]])
        for entry in CATALOG["books"][-35:-29]:
            spec = BOOKS[entry["osis"]]
            self.assertEqual(spec["title"], entry["title"], entry["osis"])
            self.assertEqual("Prophetic books", entry["division"], entry["osis"])
            self.assertEqual((len(spec["chapters"]), spec["verses"]), (entry["chapters"], entry["verses"]), entry["osis"])
        self.assertTrue(CATALOG["scope"].endswith("Daniel, Osee, Joel, Amos, Abdias, Jonas, Micheas, Nahum, Habacuc, Sophonias, Aggeus, Zacharias, Malachias, 1 Machabees, 2 Machabees, Matthew, Mark, Luke, John, Acts, Romans, 1 Corinthians, 2 Corinthians, Galatians, Ephesians, Philippians, Colossians, 1 Thessalonians, 2 Thessalonians, 1 Timothy, 2 Timothy, Titus, Philemon, Hebrews, James, 1 Peter, 2 Peter, 1 John, 2 John, 3 John, Jude and Revelation (POC)"))
        self.assertTrue(CATALOG["navOrder"].endswith("Daniel, Osee, Joel, Amos, Abdias, Jonas, Micheas, Nahum, Habacuc, Sophonias, Aggeus, Zacharias, Malachias, 1 Machabees, 2 Machabees, Matthew, Mark, Luke, John, Acts, Romans, 1 Corinthians, 2 Corinthians, Galatians, Ephesians, Philippians, Colossians, 1 Thessalonians, 2 Thessalonians, 1 Timothy, 2 Timothy, Titus, Philemon, Hebrews, James, 1 Peter, 2 Peter, 1 John, 2 John, 3 John, Jude, Revelation)"))
        gradle = (ROOT / "app" / "build.gradle.kts").read_text(encoding="utf-8")
        self.assertIn("versionCode = 74", gradle)
        self.assertIn('versionName = "0.1.73-poc"', gradle)
        titles = (ROOT / "app" / "src" / "main" / "java" / "com" / "latinpoc" / "learner" / "data" / "BookTitles.kt").read_text(encoding="utf-8")
        pin = (ROOT / "app" / "src" / "test" / "java" / "com" / "latinpoc" / "learner" / "ShippedCatalogPinTest.kt").read_text(encoding="utf-8")
        self.assertIn("assertEquals(74, BuildConfig.VERSION_CODE)", pin)
        for b, spec in BOOKS.items():
            pack = PACKS[b]
            self.assertEqual(spec["version"], B.BOOK_VERSIONS[b])
            self.assertEqual(spec["version"], pack["meta"]["version"], b)
            self.assertEqual(b, pack["meta"]["book"])
            self.assertEqual(spec["title"], pack["meta"]["title"])
            self.assertEqual("Prophetic books", pack["meta"]["division"], b)
            self.assertNotIn("order", pack["meta"])
            self.assertEqual(set(PACKS["Dan"]["meta"]), set(pack["meta"]), b)
            self.assertIn(f'"{b}" to "{spec["title"]}"', titles)
            self.assertIn(f'it.ensureBook("{b}")', pin)

    def test_per_book_counts_and_zero_stubs_or_pending_phonetics(self):
        for b, spec in BOOKS.items():
            pack = PACKS[b]
            self.assertEqual(len(spec["chapters"]), len(pack["chapters"]), b)
            self.assertEqual(spec["chapters"], [len(c["verseIds"]) for c in pack["chapters"]], b)
            self.assertEqual(spec["verses"], len(pack["verses"]), b)
            ws = words(pack)
            self.assertEqual(spec["tokens"], len(ws), b)
            self.assertEqual(spec["curated"], sum(w["glossId"].startswith("curated:") for w in ws), b)
            self.assertEqual(spec["whitaker"], sum(w["glossId"].startswith("w:") for w in ws), b)
            self.assertEqual(spec["tokens"], spec["curated"] + spec["whitaker"], b)
            self.assertEqual(0, sum(w["glossId"].startswith("stub:") for w in ws), b)
            self.assertEqual(0, sum(bool(w["phoneticPending"]) for w in ws), b)
            self.assertEqual(spec["new"], len({gid for gid in GLOSSES if gid.endswith("_" + b.lower())}), b)
            report = json.loads((ROOT / "reports" / f"pack_{b.lower()}.json").read_text(encoding="utf-8"))
            self.assertEqual(spec["report"], tuple(report[k] for k in (
                "chapters", "verses", "tokens", "distinctWords", "glossStubTokens", "curatedTokens",
                "whitakerTokens", "phoneticPending", "metaGaps", "scribaRowsOnEarlierIds", "newGlossEntries")), b)
        self.assertEqual(0, sum(gid.startswith("stub:") for gid in GLOSSES))
        self.assertEqual(0, sum(bool(w["phoneticPending"]) for p in PACKS.values() for w in words(p)))

    def test_source_pins_and_reuse_maps(self):
        self.assertEqual(DRBO_SHA, hashlib.sha256(B.DRBO_DOUAY.read_bytes()).hexdigest())
        self.assertIn(DRBO_SHA, (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8"))
        self.assertIn(DRBO_SHA, (ROOT / "vendor" / "SOURCE_PINS.md").read_text(encoding="utf-8"))
        for b, spec in BOOKS.items():
            raw = (PIPE_DATA / f"{spec['file']}_scriba_final.json").read_bytes()
            self.assertEqual(SCRIBA_SHA[spec["title"]], hashlib.sha256(raw).hexdigest(), b)
            self.assertEqual(spec["rows"], B.MINOR_PROPHET_ROWS[spec["title"]][2], b)
            draft = DRAFTS[b]
            self.assertEqual((b, spec["version"]), (draft["book"], draft["version"]))
            self.assertEqual((spec["rows"], spec["reused"], spec["new"]), tuple(draft[k] for k in ("rowCount", "reusedRows", "newRows")), b)
            reuse = (PIPE_DATA / f"{spec['file']}_key_reuse_map.csv").read_bytes()
            self.assertNotIn(b"\r", reuse, b)
            rows = list(csv.DictReader(reuse.decode("utf-8").splitlines()))
            self.assertEqual(spec["reuseMap"], len(rows), b)
            self.assertEqual({"False"}, {r["same wording"] for r in rows}, b)
            self.assertEqual(spec["reuseMap"], len({r["new glossKey"] for r in rows}), b)

    def test_drbo_parity_zero_restores_and_counted_ocr_fixes(self):
        for b in BOOKS:
            self.assertEqual({}, B.DRBO_RESTORES[b], b)
            self.assertEqual(DRBO_KEYS[b], sum(k.startswith(b + ".") for k in DRBO), b)
            fixes = B.DOUAY_FIXES[b]
            self.assertEqual(1, len(fixes), b)
            self.assertEqual(DOUAY_FIX_COUNTS[b], sum(len(f) for f in fixes[0].values()), b)
            self.assertEqual({}, B.DOUAY_SOURCES[b], b)
            self.assertFalse(any("restore" in v["english"]["source"].lower() for v in PACKS[b]["verses"]), b)
            self.assertFalse(any("dummy" in v["english"]["text"].lower() for v in PACKS[b]["verses"]), b)
            self.assertEqual([], PACKS[b]["meta"]["gaps"], b)
            self.assertEqual({"Douay-Rheims Challoner (eng-dra)"}, {v["english"]["source"] for v in PACKS[b]["verses"]}, b)
        self.assertEqual({}, {k: v for k, v in B.DOUAY_JOINED.items() if k in BOOKS})
        self.assertEqual(1334, len(json.loads(B.DRBO_DOUAY.read_text(encoding="utf-8"))["pages"]))
        self.assertEqual(35804, len(DRBO))
        matched = 0
        for b in BOOKS:
            for v in PACKS[b]["verses"]:
                self.assertEqual(DRBO[v["id"]], v["english"]["text"], v["id"])
                matched += 1
        self.assertEqual(47 + 56 + 53 + 38 + 211 + 55, matched)
        self.assertEqual(460, matched)
        self.assertEqual({(1, 4): (("dower of Libanus", "flower of Libanus", 1),)}, B.DOUAY_FIXES["Nah"][0])
        self.assertEqual({(2, 11): (("strange God.", "strange god.", 1),)}, B.DOUAY_FIXES["Mal"][0])
        zech = B.DOUAY_FIXES["Zech"][0]
        self.assertEqual(25, len(zech))
        self.assertEqual((("double at, I declare to day.", "double as I declare today.", 1),), zech[(9, 12)])
        self.assertEqual(2, len(zech[(11, 7)]))

    def test_every_gloss_id_resolves_and_none_unused(self):
        used = {w["glossId"] for p in PACKS.values() for w in words(p)}
        self.assertEqual(set(), used - set(GLOSSES))
        self.assertEqual(set(), set(GLOSSES) - used)

    def test_own_ids_are_book_suffixed_and_reused_rows_carry_no_own_copy(self):
        seen = {w["glossId"] for p in EARLIER for w in words(p)}
        for b, spec in BOOKS.items():
            suf = "_" + b.lower()
            toks = tokens(PACKS[b])
            ids = {w["glossId"] for w in toks.values()}
            own = {gid for gid in GLOSSES if gid.endswith(suf)}
            self.assertEqual(spec["new"], len(own), b)
            self.assertEqual(spec["rows"], len(ids), b)
            self.assertEqual(own, {gid for gid in ids if gid.endswith(suf)}, b)
            self.assertEqual(set(), own & seen, b)
            self.assertEqual(spec["reused"], len(ids - own), b)
            draft = DRAFTS[b]
            reused = [r for r in draft["rows"] if r["stubStatus"] == "reused_from_earlier_books"]
            new = [r for r in draft["rows"] if r["stubStatus"] == "new_curated" + suf]
            self.assertEqual((spec["rows"], spec["reused"], spec["new"]), (len(draft["rows"]), len(reused), len(new)), b)
            self.assertEqual(set(), {r["glossKey"] for r in reused if r["glossKey"].endswith(suf)}, b)
            self.assertEqual({""}, {r["note"] for r in reused}, b)
            for r in reused:
                for x in r["tokenRefs"].split():
                    self.assertEqual(r["glossKey"], toks[x]["glossId"], (b, r["glossKey"], x))
                    self.assertIn(toks[x]["glossId"], seen, (b, x))
            for r in new:
                self.assertTrue(r["glossKey"].endswith(suf), r["glossKey"])
                for x in r["tokenRefs"].split():
                    self.assertEqual(r["glossKey"], toks[x]["glossId"], (b, r["glossKey"], x))
            self.assertEqual(spec["tokens"], sum(len(r["tokenRefs"].split()) for r in draft["rows"]), b)
            seen |= ids

    def test_hebrew_checks_and_no_slash_notes_in_own_entries(self):
        for b, spec in BOOKS.items():
            suf = "_" + b.lower()
            own = {gid: g for gid, g in GLOSSES.items() if gid.endswith(suf)}
            heb_source = f"curated Biblical Latin ({spec['title']}); Hebrew check"
            reviewed = f"curated Biblical Latin ({spec['title']}); reviewed"
            self.assertEqual({heb_source, reviewed}, {g["source"] for g in own.values()}, b)
            for gid, g in own.items():
                note = g.get("note") or ""
                self.assertNotIn("/", note, gid)
                if g["source"] == heb_source:
                    self.assertIn("Hebrew check:", note, gid)

    def test_future_perfect_exempt_psubj_and_hygiene(self):
        for b, spec in BOOKS.items():
            toks = tokens(PACKS[b])
            fp = set()
            for ref, w in toks.items():
                g = GLOSSES[w["glossId"]]
                note = g.get("note") or ""
                defn = (g.get("definition") or "").lower()
                if note == "Future perfect." or re.search(r"fut\.? ?perf", defn):
                    fp.add(ref)
                    self.assertNotIn(ref, spec["exempt"], (b, ref))
                    self.assertIn("will have", g["primary"].lower(), (b, ref, g))
                    self.assertEqual("Future perfect.", note, (b, ref, g))
                if "will have" in g["primary"].lower() and ref not in fp:
                    self.assertIn(MISEREOR_FUTURE, g["primary"].lower(), (b, ref, g))
                    self.assertIn("misereor", defn, (b, ref, g))
                    self.assertNotEqual("Future perfect.", note, (b, ref))
            self.assertEqual(spec["fp"], len(fp), b)
            for ref, primary in spec["exempt"].items():
                g = GLOSSES[toks[ref]["glossId"]]
                self.assertNotEqual("Future perfect.", g.get("note") or "", (b, ref))
                self.assertNotIn("will have", g["primary"].lower(), (b, ref))
                self.assertEqual(primary, g["primary"], (b, ref))
            self.assertEqual([], [(ref, w["glossId"]) for ref, w in toks.items() if "lepr" in (w["lemmaId"] or "")], b)
            suf = "_" + b.lower()
            leaks = []
            for gid, g in GLOSSES.items():
                if not gid.endswith(suf):
                    continue
                for field in ("primary", "note", "definition"):
                    val = g.get(field) or ""
                    if user_notes.DRAFT_OR_AGENT_WORDS.search(val):
                        leaks.append((gid, field, val))
                    self.assertNotIn("skin disease", val.lower(), (gid, field, val))
            self.assertEqual([], leaks, b)
            for r in DRAFTS[b]["rows"]:
                self.assertIsNone(user_notes.DRAFT_OR_AGENT_WORDS.search(" ".join(str(r.get(k) or "") for k in ("proposedPrimary", "note"))), (b, r["glossKey"]))

    def test_this_file_has_no_comments(self):
        src = Path(__file__).read_bytes()
        comments = [t for t in tokenize.tokenize(io.BytesIO(src).readline) if t.type == tokenize.COMMENT]
        self.assertEqual([], comments)


if __name__ == "__main__":
    unittest.main()
