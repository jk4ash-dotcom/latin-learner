import gzip
import re
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "pipeline"))
import build_genesis_pack as B
import user_notes

DATA = ROOT / "app" / "src" / "main" / "assets" / "data"
PACK_SHA = "dffd270641d3a755a35c9de92584cea72485b8fdccbc9edb8e36624e469bc116"


def load(rel: str):
    return json.loads(gzip.decompress((DATA / rel).read_bytes()))


GLOSSES = load("glosses.json.gz")
EARLIER_BOOKS = ("Gen", "Exo", "Lev", "Num", "Deut", "Josh", "Judg", "Ruth", "1Sam", "2Sam", "1Kgs", "2Kgs", "1Chr", "2Chr")
EARLIER = [load(f"books/{osis}.json.gz") for osis in EARLIER_BOOKS]
FIRST_ESDRAS = load("books/Ezra.json.gz")
CATALOG = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
VERSES = {(v["chapter"], v["verse"]): v for v in FIRST_ESDRAS["verses"]}
TOKENS = {f"{v['chapter']}.{v['verse']}#{i}": w for v in FIRST_ESDRAS["verses"] for i, w in enumerate(v["words"])}
DRBO = B.load_drbo_first_esdras()
ENG = B.parse_douay(B.DOUAY_FIRST_ESDRAS)
SOURCES = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
PINS = (ROOT / "vendor" / "SOURCE_PINS.md").read_text(encoding="utf-8")


def words(book):
    return [w for verse in book["verses"] for w in verse["words"]]


def scriba_tokens():
    tokens = {}
    for row in B.first_esdras_rows():
        for ref in row["tokenRefs"].split():
            tokens[ref] = row
    return tokens


def gloss_at(ref: str) -> dict:
    return GLOSSES[TOKENS[ref]["glossId"]]


class FirstEsdrasPackTest(unittest.TestCase):
    def test_scriba_file_is_pinned_by_hash_and_row_count(self):
        raw = B.FIRST_ESDRAS_SCRIBA_FINAL.read_bytes()
        self.assertEqual(PACK_SHA, hashlib.sha256(raw).hexdigest())
        self.assertEqual(B.FIRST_ESDRAS_SCRIBA_SHA256, hashlib.sha256(raw).hexdigest())
        self.assertEqual(1723, len(json.loads(raw)["rows"]))
        self.assertEqual(1723, B.FIRST_ESDRAS_SCRIBA_ROWS)
        self.assertIn(B.FIRST_ESDRAS_SCRIBA_SHA256, SOURCES)

    def test_a_tampered_or_unfinished_scriba_file_is_refused(self):
        data = json.loads(B.FIRST_ESDRAS_SCRIBA_FINAL.read_text(encoding="utf-8"))
        data["rows"][0]["proposedPrimary"] += " x"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "final.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            with mock.patch.object(B, "FIRST_ESDRAS_SCRIBA_FINAL", path), self.assertRaises(AssertionError):
                B.first_esdras_rows()
            data["rows"][0]["status"] = "draft"
            path.write_text(json.dumps(data), encoding="utf-8")
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            with mock.patch.object(B, "FIRST_ESDRAS_SCRIBA_FINAL", path), mock.patch.object(B, "FIRST_ESDRAS_SCRIBA_SHA256", digest), self.assertRaises(ValueError):
                B.first_esdras_rows()

    def test_every_token_has_exactly_one_scriba_row_and_ships_its_gloss(self):
        rows = B.first_esdras_rows()
        refs = [ref for row in rows for ref in row["tokenRefs"].split()]
        self.assertEqual(len(refs), len(set(refs)))
        self.assertEqual(5134, len(refs))
        self.assertEqual((280, 5134), (len(FIRST_ESDRAS["verses"]), len(words(FIRST_ESDRAS))))
        reviewed = scriba_tokens()
        self.assertEqual(set(TOKENS), set(reviewed))
        for ref, row in reviewed.items():
            w = TOKENS[ref]
            self.assertIn(w["la"], row["surfaceForms"], ref)
            primary, note = B.scriba_row_text(row)
            self.assertEqual(primary, GLOSSES[w["glossId"]]["primary"], ref)
            if note:
                self.assertEqual(note, GLOSSES[w["glossId"]].get("note"), ref)

    def test_every_new_key_carries_the_ezra_suffix(self):
        ids = {w["glossId"] for w in words(FIRST_ESDRAS)}
        earlier = {w["glossId"] for b in EARLIER for w in words(b)}
        self.assertEqual(568, len(ids - earlier))
        for gid in ids - earlier:
            self.assertTrue(gid.endswith("_ezra") or re.search(r"_ezra\d+$", gid), gid)

    def test_every_token_has_a_reviewed_gloss_and_a_phonetic(self):
        for w in words(FIRST_ESDRAS):
            self.assertIn(w["glossId"], GLOSSES)
            self.assertFalse(w["glossId"].startswith("stub:"), w["glossId"])
            self.assertFalse(w["phoneticPending"], w["la"])

    def test_douay_equals_drbo_verse_for_verse(self):
        self.assertEqual(set(DRBO), {v["id"] for v in FIRST_ESDRAS["verses"]})
        self.assertEqual({}, {v["id"]: v["english"]["text"] for v in FIRST_ESDRAS["verses"] if v["english"]["text"] != DRBO[v["id"]]})
        self.assertEqual((21, 1), tuple(sum(len(f) for f in t.values()) for t in B.DOUAY_FIXES["Ezra"]))
        self.assertEqual((21, 1), tuple(len(t) for t in B.DOUAY_FIXES["Ezra"]))

    def test_drbo_1esdras_pages_are_in_the_single_drbo_pin(self):
        raw = B.DRBO_DOUAY.read_bytes()
        self.assertEqual(B.DRBO_DOUAY_SHA256, hashlib.sha256(raw).hexdigest())
        pages = [u for u in json.loads(raw)["pages"] if "/chapter/15" in u]
        self.assertEqual([f"https://www.drbo.org/chapter/15{c:03d}.htm" for c in range(1, 11)], pages)
        for url in pages:
            self.assertIn(f"| {url} | {json.loads(raw)['pages'][url]} |", SOURCES)
        self.assertIn(B.DRBO_DOUAY_SHA256, SOURCES)
        self.assertIn(B.DRBO_DOUAY_SHA256, PINS)
        self.assertEqual(280, len(DRBO))
        self.assertEqual([], sorted((ROOT / "vendor" / "drbo").glob("drbo_douay_*.json")))

    def test_no_remap_and_no_dummy_verses(self):
        self.assertEqual({}, B.DOUAY_SOURCES["Ezra"])
        self.assertEqual(set(), set(B.DRBO_RESTORES["Ezra"]))
        self.assertFalse([t for t in ENG.values() if "dummy" in t.lower()])
        for v in FIRST_ESDRAS["verses"]:
            self.assertTrue(v["english"]["text"].strip(), v["id"])
            self.assertFalse(B.DOUAY_PLACEHOLDER.search(v["english"]["text"]), v["id"])

    def test_catalog_lists_ezra_after_2chr(self):
        books = CATALOG["books"]
        self.assertEqual([*EARLIER_BOOKS, "Ezra", "Neh", "Tob", "Jdt", "Esth", "Job", "Ps", "Prov", "Eccl", "Song", "Wis", "Sir", "Isa", "Jer", "Lam", "Bar", "Ezek", "Dan", "Hos", "Joel", "Amos", "Obad", "Jonah", "Mic", "Nah", "Hab", "Zeph", "Hag", "Zech", "Mal", "1Macc", "2Macc", "Matt", "Mark", "Luke", "John", "Acts", "Rom", "1Cor", "2Cor", "Gal", "Eph", "Phil", "Col", "1Thess", "2Thess", "1Tim", "2Tim", "Titus", "Phlm", "Heb", "Jas", "1Pet", "2Pet", "1John", "2John", "3John", "Jude", "Rev"], [b["osis"] for b in books])
        book = next(b for b in books if b["osis"] == "Ezra")
        self.assertEqual(("1 Esdras", 14, 10, 280, "data/books/Ezra.json.gz"), (book["title"], book["order"], book["chapters"], book["verses"], book["assetGz"]))
        self.assertEqual(("0.1.73-poc", "0.1.73-poc", 73, 35809, 0), (B.PACK_VERSION, CATALOG["version"], CATALOG["totals"]["books"], CATALOG["totals"]["verses"], CATALOG["totals"]["glossStubs"]))
        self.assertEqual("0.1.35-poc", FIRST_ESDRAS["meta"]["version"])
        self.assertEqual(("Ezra", "1 Esdras"), (FIRST_ESDRAS["meta"]["book"], FIRST_ESDRAS["meta"]["title"]))
        self.assertTrue(all(v["id"] == f"Ezra.{v['chapter']}.{v['verse']}" for v in FIRST_ESDRAS["verses"]))
        gradle = (ROOT / "app" / "build.gradle.kts").read_text(encoding="utf-8")
        self.assertIn("versionCode = 74", gradle)
        self.assertIn('versionName = "0.1.73-poc"', gradle)

    def test_future_perfect_tokens_read_will_have_with_the_exact_note(self):
        checked = []
        for row in B.first_esdras_rows():
            if not (re.search(r"fut\. ?perf", row["parse"] or "") or row["note"] == "Future perfect."):
                continue
            for ref in row["tokenRefs"].split():
                checked.append(ref)
                g = gloss_at(ref)
                self.assertIn("will have", g["primary"], ref)
                self.assertEqual("Future perfect.", g["note"], ref)
        self.assertEqual(16, len(checked))
        for gid in {w["glossId"] for w in words(FIRST_ESDRAS)}:
            text = json.dumps(GLOSSES[gid], ensure_ascii=False)
            self.assertNotIn("usually uses", text, gid)
            self.assertNotIn("often uses", text, gid)

    def test_no_lepra_tokens_and_no_skin_disease_wording(self):
        self.assertEqual([], [ref for ref, w in TOKENS.items() if "lepr" in w["la"].lower()])
        for gid in {w["glossId"] for w in words(FIRST_ESDRAS)}:
            self.assertNotIn("skin disease", json.dumps(GLOSSES[gid], ensure_ascii=False).lower(), gid)

    def test_hebrew_check_rows_keep_the_latin_base_and_carry_the_note(self):
        rows = B.first_esdras_rows()
        noted = [r for r in rows if "Hebrew check:" in (r["note"] or "")]
        self.assertEqual(73, len(noted))
        self.assertEqual(120, sum(len(r["tokenRefs"].split()) for r in noted))
        self.assertEqual(23, sum(r["hebrewCheck"] == "applied" for r in rows))
        for r in noted:
            for ref in r["tokenRefs"].split():
                self.assertIn("Hebrew check:", gloss_at(ref).get("note") or "", ref)
        for gid in {w["glossId"] for w in words(FIRST_ESDRAS)}:
            if GLOSSES[gid]["source"] == B.FIRST_ESDRAS_HEBREW_SOURCE:
                self.assertIn("Hebrew check:", GLOSSES[gid].get("note") or "", gid)

    def test_learner_text_has_no_agent_or_process_words(self):
        ids = {w["glossId"] for w in words(FIRST_ESDRAS)}
        self.assertEqual({}, {gid: user_notes.agent_text_in(GLOSSES[gid]) for gid in ids if user_notes.agent_text_in(GLOSSES[gid])})
        exempt = {
            "curated:scribae_gen_2chr": ("of the scribe", "scriba; noun m. gen. sg."),
            "curated:scribae_ezra": ("scribe", "scriba; noun m. dat. sg."),
            "curated:scriba_4kgs": ("scribe", "scriba; noun m. nom. sg."),
            "curated:scribam_4kgs": ("scribe", "scriba; noun m. acc. sg."),
            "curated:scribae_3kgs": ("scribes", "scriba; noun m. nom. pl."),
        }
        for gid in ids:
            g = GLOSSES[gid]
            text = " ".join(filter(None, [g["primary"], g.get("note"), g.get("definition"), *g.get("senses", [])]))
            if gid in exempt and (g["primary"], g.get("definition")) == exempt[gid]:
                text = " ".join(filter(None, [g["primary"], g.get("note"), *g.get("senses", [])]))
            self.assertNotRegex(text, user_notes.DRAFT_OR_AGENT_WORDS, gid)
            self.assertNotIn("MY CALL", text, gid)

    def test_scriba_exemption_is_exact_id_and_field(self):
        self.assertEqual("scriba; noun m. dat. sg.", user_notes.AGENT_EXEMPT_FIELDS[("curated:scribae_ezra", "definition")])
        self.assertNotIn(("curated:scribae_ezra", "id"), user_notes.AGENT_EXEMPT_FIELDS)
        self.assertNotIn(("curated:scribae_ezra", "note"), user_notes.AGENT_EXEMPT_FIELDS)
        base = dict(GLOSSES["curated:scribae_ezra"])
        self.assertEqual(("scribe", "scriba; noun m. dat. sg."), (base["primary"], base["definition"]))
        self.assertEqual([], user_notes.agent_text_in(base))
        for field in ("note", "primary"):
            self.assertTrue(user_notes.agent_text_in({**base, field: base.get(field, "") + " Scriba"}), field)
        self.assertTrue(user_notes.agent_text_in({**base, "definition": "scriba; noun m. dat. sg. Scriba"}))
        found = sorted(ref for ref, w in TOKENS.items() if "scrib" in w["la"].lower())
        self.assertEqual(["4.17#8", "4.23#12", "4.8#4", "4.9#4", "7.11#12", "7.12#5", "7.21#24", "7.6#7"], found)
        self.assertEqual("curated:scribae_ezra", TOKENS["7.11#12"]["glossId"])
        self.assertEqual("curated:scribae_ezra", TOKENS["7.12#5"]["glossId"])

    def test_ruled_future_perfect_and_scribae_rows(self):
        for ref, gid, primary in (
            ("7.16#14", "curated:voluerit_ezra", "will have wished"),
            ("7.26#4", "curated:fecerit_ezra", "will have done"),
        ):
            g = gloss_at(ref)
            self.assertEqual((gid, primary, "Future perfect."), (g["id"], g["primary"], g["note"]), ref)
        for ref in ("7.11#12", "7.12#5"):
            self.assertEqual("scribe", gloss_at(ref)["primary"], ref)

    def test_earlier_books_keep_their_gloss_entries(self):
        for b in EARLIER:
            for w in words(b):
                self.assertNotIn("1 Esdras", GLOSSES[w["glossId"]]["source"], w["glossId"])

    def test_proper_name_style_and_no_lowercase_proper_names(self):
        ids = {w["glossId"] for w in words(FIRST_ESDRAS)}
        self.assertEqual([], [gid for gid in ids if re.search(r"\([^()]*\(", GLOSSES[gid]["primary"] + " " + (GLOSSES[gid].get("note") or ""))])
        self.assertEqual([], [gid for gid in ids if "\u2014 proper name" in GLOSSES[gid]["primary"]])
        bad = [ref for ref, w in TOKENS.items() if w["la"][0].islower() and "proper name" in GLOSSES[w["glossId"]]["primary"]]
        self.assertEqual([], bad)
