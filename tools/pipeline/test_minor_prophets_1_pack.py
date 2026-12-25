import csv
import gzip
import hashlib
import io
import json
import re
import sys
import tokenize
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "pipeline"))
import build_genesis_pack as B
import user_notes

DATA = ROOT / "app" / "src" / "main" / "assets" / "data"
PIPE_DATA = ROOT / "tools" / "pipeline" / "data"
DRBO_SHA = "c9cc5294a4434b551e5f31e3442a3f5a0786c21c2a703592e94df2433930e2b9"
BOOKS = {
    "Hos": {"file": "hosea", "title": "Osee", "version": "0.1.53-poc", "order": 32, "chapters": [11, 24, 5, 19, 15, 11, 16, 14, 17, 15, 12, 14, 15, 10],
            "verses": 198, "tokens": 3511, "curated": 3499, "whitaker": 12, "rows": 1358, "reused": 1211, "new": 147, "reuseMap": 31, "fp": 10,
            "exempt": {"4.6#6": "had", "4.15#15": "do not go up!", "4.15#19": "do not swear!"},
            "report": (14, 198, 3511, 1351, 0, 3499, 12, 0, 0, 1211, 147)},
    "Joel": {"file": "joel", "title": "Joel", "version": "0.1.54-poc", "order": 33, "chapters": [20, 32, 21],
             "verses": 73, "tokens": 1358, "curated": 1357, "whitaker": 1, "rows": 636, "reused": 565, "new": 71, "reuseMap": 16, "fp": 3,
             "exempt": {"3.19#13": "(because) they acted", "3.19#18": "they have shed"},
             "report": (3, 73, 1358, 633, 0, 1357, 1, 0, 0, 565, 71)},
    "Amos": {"file": "amos", "title": "Amos", "version": "0.1.55-poc", "order": 34, "chapters": [15, 16, 15, 13, 27, 15, 17, 14, 15],
             "verses": 147, "tokens": 2801, "curated": 2797, "whitaker": 4, "rows": 1094, "reused": 907, "new": 187, "reuseMap": 30, "fp": 17,
             "exempt": {"1.3#15": "they have threshed", "1.6#15": "they have carried away", "1.9#15": "they have shut up",
                        "1.11#22": "he has violated", "1.11#26": "he has kept", "1.11#33": "kept", "1.13#16": "he has ripped open",
                        "2.1#15": "he has burned", "2.4#15": "he has cast away", "2.4#22": "kept", "2.6#16": "he has sold"},
             "report": (9, 147, 2801, 1091, 0, 2797, 4, 0, 1, 907, 187)},
    "Obad": {"file": "obadiah", "title": "Abdias", "version": "0.1.56-poc", "order": 35, "chapters": [21],
             "verses": 21, "tokens": 428, "curated": 428, "whitaker": 0, "rows": 240, "reused": 216, "new": 24, "reuseMap": 3, "fp": 3,
             "exempt": {},
             "report": (1, 21, 428, 240, 0, 428, 0, 0, 0, 216, 24)},
    "Jonah": {"file": "jonah", "title": "Jonas", "version": "0.1.57-poc", "order": 36, "chapters": [16, 11, 10, 11],
              "verses": 48, "tokens": 967, "curated": 964, "whitaker": 3, "rows": 425, "reused": 385, "new": 40, "reuseMap": 5, "fp": 0,
              "exempt": {},
              "report": (4, 48, 967, 425, 0, 964, 3, 0, 0, 385, 40)},
    "Mic": {"file": "micah", "title": "Micheas", "version": "0.1.58-poc", "order": 37, "chapters": [16, 13, 12, 13, 14, 16, 20],
            "verses": 104, "tokens": 2076, "curated": 2072, "whitaker": 4, "rows": 962, "reused": 860, "new": 102, "reuseMap": 19, "fp": 10,
            "exempt": {"6.5#5": "has determined", "6.5#11": "has answered"},
            "report": (7, 104, 2076, 958, 0, 2072, 4, 0, 0, 860, 102)},
}
ORDER = list(BOOKS)
SCRIBA_SHA = {title: sha for title, (_, sha, _) in B.MINOR_PROPHET_ROWS.items()}
DOUAY_FIX_COUNTS = {"Hos": 27, "Joel": 1, "Amos": 7, "Obad": 4, "Jonah": 2, "Mic": 5}
DRBO_KEYS = {"Hos": 198, "Joel": 73, "Amos": 146, "Obad": 21, "Jonah": 48, "Mic": 104}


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


class MinorProphets1PackTest(unittest.TestCase):
    def test_catalog_totals_and_book_metadata(self):
        self.assertEqual("0.1.73-poc", CATALOG["version"])
        self.assertEqual("0.1.73-poc", B.PACK_VERSION)
        self.assertEqual(73, CATALOG["totals"]["books"])
        self.assertEqual(73, len(CATALOG["books"]))
        self.assertEqual(35809, CATALOG["totals"]["verses"])
        self.assertEqual(62667, CATALOG["totals"]["glosses"])
        self.assertEqual(len(GLOSSES), CATALOG["totals"]["glosses"])
        self.assertEqual(612226, CATALOG["totals"]["glossHits"])
        self.assertEqual(594471, CATALOG["totals"]["glossCurated"])
        self.assertEqual(0, CATALOG["totals"]["glossStubs"])
        self.assertEqual(0, CATALOG["totals"]["phoneticPending"])
        self.assertEqual(177, CATALOG["totals"]["englishGaps"])
        self.assertEqual(ORDER, [b["osis"] for b in CATALOG["books"][-41:-35]])
        self.assertEqual(list(range(32, 38)), [b["order"] for b in CATALOG["books"][-41:-35]])
        for entry in CATALOG["books"][-41:-35]:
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

    def test_drbo_parity_zero_restores_amos_join_and_micah_shift(self):
        for b in BOOKS:
            self.assertEqual({}, B.DRBO_RESTORES[b], b)
            self.assertEqual(DRBO_KEYS[b], sum(k.startswith(b + ".") for k in DRBO), b)
            fixes = B.DOUAY_FIXES[b]
            self.assertEqual(1, len(fixes), b)
            self.assertEqual(DOUAY_FIX_COUNTS[b], len(fixes[0]), b)
            self.assertFalse(any("restore" in v["english"]["source"].lower() for v in PACKS[b]["verses"]), b)
            self.assertFalse(any("dummy" in v["english"]["text"].lower() for v in PACKS[b]["verses"]), b)
        for b in ("Hos", "Joel", "Obad", "Jonah"):
            self.assertEqual({}, B.DOUAY_SOURCES[b], b)
        self.assertEqual({}, B.DOUAY_SOURCES["Amos"])
        self.assertEqual({"Amos": {(9, 15): (9, 14)}}, {k: v for k, v in B.DOUAY_JOINED.items() if k in BOOKS})
        matched = 0
        for b in BOOKS:
            for v in PACKS[b]["verses"]:
                if v["id"] == "Amos.9.15":
                    continue
                self.assertEqual(DRBO[v["id"]], v["english"]["text"], v["id"])
                matched += 1
        self.assertEqual(198 + 73 + 146 + 21 + 48 + 104, matched)
        amos = {v["id"]: v for v in PACKS["Amos"]["verses"]}
        self.assertEqual("", amos["Amos.9.15"]["english"]["text"])
        self.assertEqual("Douay-Rheims Challoner (joined with Amos.9.14)", amos["Amos.9.15"]["english"]["source"])
        self.assertEqual("Amos.9.14", amos["Amos.9.15"]["english"]["joinedWith"])
        self.assertNotIn("Amos.9.15", DRBO)
        self.assertIn("And I will plant them upon their own land", amos["Amos.9.14"]["english"]["text"])
        self.assertEqual([{"vulgate": "Amos.9.15", "douay": "Amos.9.14", "reason": "the Douay prints this verse together with the verse before",
                           "resolution": "joined_with_previous"}], PACKS["Amos"]["meta"]["gaps"])
        for b in ("Hos", "Joel", "Obad", "Jonah", "Mic", "Nah", "Hab", "Zeph", "Hag", "Zech", "Mal", "1Macc", "2Macc"):
            self.assertEqual([], PACKS[b]["meta"]["gaps"], b)
        expected = {(6, 5): (6, 6)} | {(6, v): (6, v + 2) for v in range(6, 17)}
        self.assertEqual(expected, B.MICAH_DOUAY_SOURCE)
        self.assertEqual(12, len(B.MICAH_DOUAY_SOURCE))
        root = ET.parse(B.DOUAY_MICAH).getroot()
        ch6 = [c for c in root.findall(".//CHAPTER") if c.get("cnumber") == "6"][0]
        dummy = [v for v in ch6.findall("VERS") if v.get("vnumber") == "5"]
        self.assertEqual(1, len(dummy))
        self.assertIn("dummy", "".join(dummy[0].itertext()).lower())
        self.assertEqual(17, len(ch6.findall("VERS")))
        for v in PACKS["Mic"]["verses"]:
            s = B.MICAH_DOUAY_SOURCE.get((v["chapter"], v["verse"]), (v["chapter"], v["verse"]))
            label = "Douay-Rheims Challoner (eng-dra)" if s == (v["chapter"], v["verse"]) else f"Douay-Rheims Challoner (eng-dra Mic.{s[0]}.{s[1]})"
            self.assertEqual(label, v["english"]["source"], v["id"])
        self.assertEqual(92, sum(v["english"]["source"] == "Douay-Rheims Challoner (eng-dra)" for v in PACKS["Mic"]["verses"]))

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
