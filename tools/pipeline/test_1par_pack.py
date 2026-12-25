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


def load(rel: str):
    return json.loads(gzip.decompress((DATA / rel).read_bytes()))


GLOSSES = load("glosses.json.gz")
EARLIER = [load(f"books/{osis}.json.gz") for osis in ("Gen", "Exo", "Lev", "Num", "Deut", "Josh", "Judg", "Ruth", "1Sam", "2Sam", "1Kgs", "2Kgs")]
FIRST_PAR = load("books/1Chr.json.gz")
CATALOG = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
VERSES = {(v["chapter"], v["verse"]): v for v in FIRST_PAR["verses"]}
DRBO = B.load_drbo_first_par()
ENG = B.parse_douay(B.DOUAY_FIRST_PAR)
SOURCES = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
PINS = (ROOT / "vendor" / "SOURCE_PINS.md").read_text(encoding="utf-8")




def words(book):
    return [w for verse in book["verses"] for w in verse["words"]]


def scriba_tokens():
    tokens = {}
    for row in B.first_par_rows():
        for ref in row["tokenRefs"].split():
            verse, index = ref.split("#")
            tokens[(f"1Chr.{verse}", int(index))] = row
    return tokens


def toks(ref: str, form: str) -> list:
    c, v = map(int, ref.split("."))
    found = [GLOSSES[w["glossId"]] for w in VERSES[(c, v)]["words"] if w["la"] == form]
    if not found:
        raise KeyError((ref, form))
    return found


def tok(ref: str, form: str, n: int = 0) -> dict:
    return toks(ref, form)[n]


class FirstParPackTest(unittest.TestCase):
    def test_scriba_file_is_pinned_by_hash_and_row_count(self):
        raw = B.FIRST_PAR_SCRIBA_FINAL.read_bytes()
        self.assertEqual("93a3442fae0e8198a2100353dfa1abad1747ec9062575e051d10617c455997d4", hashlib.sha256(raw).hexdigest())
        self.assertEqual(B.FIRST_PAR_SCRIBA_SHA256, hashlib.sha256(raw).hexdigest())
        self.assertEqual(3892, len(json.loads(raw)["rows"]))
        self.assertEqual(3892, B.FIRST_PAR_SCRIBA_ROWS)
        self.assertIn(B.FIRST_PAR_SCRIBA_SHA256, SOURCES)

    def test_a_tampered_or_unfinished_scriba_file_is_refused(self):
        data = json.loads(B.FIRST_PAR_SCRIBA_FINAL.read_text(encoding="utf-8"))
        data["rows"][0]["proposedPrimary"] += " x"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "final.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            with mock.patch.object(B, "FIRST_PAR_SCRIBA_FINAL", path), self.assertRaises(AssertionError):
                B.first_par_rows()
            data["rows"][0]["status"] = "draft"
            path.write_text(json.dumps(data), encoding="utf-8")
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            with mock.patch.object(B, "FIRST_PAR_SCRIBA_FINAL", path), mock.patch.object(B, "FIRST_PAR_SCRIBA_SHA256", digest), self.assertRaises(ValueError):
                B.first_par_rows()

    def test_every_token_has_exactly_one_scriba_row_and_ships_its_gloss(self):
        rows = B.first_par_rows()
        refs = [ref for row in rows for ref in row["tokenRefs"].split()]
        self.assertEqual(len(refs), len(set(refs)))
        self.assertEqual(14400, len(refs))
        self.assertEqual((940, 14400), (len(FIRST_PAR["verses"]), len(words(FIRST_PAR))))
        by_ref = {(v["id"], i): w for v in FIRST_PAR["verses"] for i, w in enumerate(v["words"])}
        reviewed = scriba_tokens()
        self.assertEqual(set(by_ref), set(reviewed))
        for ref, row in reviewed.items():
            w = by_ref[ref]
            self.assertIn(w["la"], row["surfaceForms"], ref)
            self.assertEqual(row["proposedPrimary"], GLOSSES[w["glossId"]]["primary"], ref)

    def test_every_new_key_carries_the_1chr_suffix(self):
        ids = {w["glossId"] for w in words(FIRST_PAR)}
        earlier = {w["glossId"] for b in EARLIER for w in words(b)}
        self.assertTrue(ids - earlier)
        for gid in ids - earlier:
            self.assertIn("_1chr", gid, gid)

    def test_every_token_has_a_reviewed_gloss_and_a_phonetic(self):
        for w in words(FIRST_PAR):
            self.assertIn(w["glossId"], GLOSSES)
            self.assertFalse(w["glossId"].startswith("stub:"), w["glossId"])
            self.assertFalse(w["phoneticPending"], w["la"])

    def test_douay_equals_drbo_verse_for_verse(self):
        self.assertEqual(set(DRBO), {v["id"] for v in FIRST_PAR["verses"]})
        self.assertEqual({}, {v["id"]: v["english"]["text"] for v in FIRST_PAR["verses"] if v["english"]["text"] != DRBO[v["id"]]})
        self.assertEqual((58, 3), tuple(sum(len(f) for f in t.values()) for t in B.DOUAY_FIXES["1Chr"]))

    def test_drbo_1par_pages_are_in_the_single_drbo_pin(self):
        raw = B.DRBO_DOUAY.read_bytes()
        self.assertEqual(B.DRBO_DOUAY_SHA256, hashlib.sha256(raw).hexdigest())
        pages = [u for u in json.loads(raw)["pages"] if "/chapter/13" in u]
        self.assertEqual([f"https://www.drbo.org/chapter/13{c:03d}.htm" for c in range(1, 30)], pages)
        for url in pages:
            self.assertIn(f"| {url} | {json.loads(raw)['pages'][url]} |", SOURCES)
        self.assertIn(B.DRBO_DOUAY_SHA256, SOURCES)
        self.assertIn(B.DRBO_DOUAY_SHA256, PINS)
        self.assertEqual(940, len(DRBO))
        self.assertEqual([], sorted((ROOT / "vendor" / "drbo").glob("drbo_douay_*.json")))

    def test_learner_text_has_no_agent_or_process_words(self):
        ids = {w["glossId"] for w in words(FIRST_PAR)}
        self.assertEqual({}, {gid: user_notes.agent_text_in(GLOSSES[gid]) for gid in ids if user_notes.agent_text_in(GLOSSES[gid])})
        exempt = {"curated:scriba_1chr": ("scribe", "scriba; noun m. nom. sg."), "curated:scribarum_1chr": ("of scribes", "scriba; noun m. gen. pl.")}
        for gid in ids:
            g = GLOSSES[gid]
            text = " ".join(filter(None, [g["primary"], g.get("note"), g.get("definition"), *g.get("senses", [])]))
            if gid in exempt and (g["primary"], g.get("definition")) == exempt[gid]:
                text = " ".join(filter(None, [g["primary"], g.get("note"), *g.get("senses", [])]))
            self.assertNotRegex(text, user_notes.DRAFT_OR_AGENT_WORDS, gid)
            self.assertNotIn("MY CALL", text, gid)

    def test_the_agent_name_scan_matches_a_known_banned_word(self):
        self.assertNotIn("\x08", user_notes.DRAFT_OR_AGENT_WORDS.pattern)
        for sample in ("redraft pending", "see Scriba note", "(TODO)"):
            self.assertRegex(sample, user_notes.DRAFT_OR_AGENT_WORDS)
        self.assertNotRegex("draftsman", user_notes.DRAFT_OR_AGENT_WORDS)

    def test_scriba_exemptions_are_exact_id_and_field(self):
        self.assertEqual("curated:scriba_1chr", user_notes.AGENT_EXEMPT_FIELDS[("curated:scriba_1chr", "id")])
        self.assertEqual("scriba; noun m. nom. sg.", user_notes.AGENT_EXEMPT_FIELDS[("curated:scriba_1chr", "definition")])
        self.assertEqual("scriba; noun m. gen. pl.", user_notes.AGENT_EXEMPT_FIELDS[("curated:scribarum_1chr", "definition")])
        self.assertNotIn(("curated:scribarum_1chr", "id"), user_notes.AGENT_EXEMPT_FIELDS)
        for gid, primary, definition in (("curated:scriba_1chr", "scribe", "scriba; noun m. nom. sg."), ("curated:scribarum_1chr", "of scribes", "scriba; noun m. gen. pl.")):
            base = dict(GLOSSES[gid])
            self.assertEqual((primary, definition), (base["primary"], base["definition"]))
            self.assertEqual([], user_notes.agent_text_in(base))
            for field in ("note", "primary"):
                bad = {**base, field: base.get(field, "") + " Scriba"}
                self.assertTrue(user_notes.agent_text_in(bad), (gid, field))
            self.assertTrue(user_notes.agent_text_in({**base, "id": "curated:other"}))
            self.assertTrue(user_notes.agent_text_in({**base, "definition": definition + " Scriba"}))

    def test_catalog_lists_1chr_after_4kings(self):
        books = CATALOG["books"]
        self.assertEqual(["Gen", "Exo", "Lev", "Num", "Deut", "Josh", "Judg", "Ruth", "1Sam", "2Sam", "1Kgs", "2Kgs", "1Chr", "2Chr", "Ezra", "Neh", "Tob", "Jdt", "Esth", "Job", "Ps", "Prov", "Eccl", "Song", "Wis", "Sir", "Isa", "Jer", "Lam", "Bar", "Ezek", "Dan", "Hos", "Joel", "Amos", "Obad", "Jonah", "Mic", "Nah", "Hab", "Zeph", "Hag", "Zech", "Mal", "1Macc", "2Macc", "Matt", "Mark", "Luke", "John", "Acts", "Rom", "1Cor", "2Cor", "Gal", "Eph", "Phil", "Col", "1Thess", "2Thess", "1Tim", "2Tim", "Titus", "Phlm", "Heb", "Jas", "1Pet", "2Pet", "1John", "2John", "3John", "Jude", "Rev"], [b["osis"] for b in books])
        book = next(b for b in books if b["osis"] == "1Chr")
        self.assertEqual(("1 Paralipomenon", 12, 29, 940, "data/books/1Chr.json.gz"), (book["title"], book["order"], book["chapters"], book["verses"], book["assetGz"]))
        self.assertEqual(("0.1.73-poc", "0.1.73-poc", 73, 35809, 0), (B.PACK_VERSION, CATALOG["version"], CATALOG["totals"]["books"], CATALOG["totals"]["verses"], CATALOG["totals"]["glossStubs"]))
        self.assertEqual("0.1.33-poc", FIRST_PAR["meta"]["version"])
        self.assertEqual(("1Chr", "1 Paralipomenon"), (FIRST_PAR["meta"]["book"], FIRST_PAR["meta"]["title"]))
        self.assertTrue(all(v["id"] == f"1Chr.{v['chapter']}.{v['verse']}" for v in FIRST_PAR["verses"]))

    def test_chapter_21_shift_is_the_only_remap(self):
        self.assertEqual({(21, v): (21, v + 1) for v in range(9, 31)}, B.FIRST_PAR_DOUAY_SOURCE)
        self.assertEqual(set(), set(B.DRBO_RESTORES["1Chr"]))
        self.assertEqual(set(DRBO), {v["id"] for v in FIRST_PAR["verses"]})
        self.assertFalse([t for t in ENG.values() if "dummy" in t.lower()])
        self.assertEqual(DRBO["1Chr.21.9"], VERSES[(21, 9)]["english"]["text"])
        self.assertEqual(DRBO["1Chr.21.30"], VERSES[(21, 30)]["english"]["text"])
        for v in FIRST_PAR["verses"]:
            self.assertTrue(v["english"]["text"].strip(), v["id"])
            self.assertFalse(B.DOUAY_PLACEHOLDER.search(v["english"]["text"]), v["id"])

    def test_scribe_tokens(self):
        found = [(c, v) for (c, v), verse in VERSES.items() for w in verse["words"] if w["la"] == "scriba"]
        self.assertEqual([(18, 16), (24, 6)], found)
        for c, v in found:
            self.assertEqual("scribe", tok(f"{c}.{v}", "scriba")["primary"])
        self.assertEqual("of scribes", tok("2.55", "scribarum")["primary"])

    def test_hebrew_rule_calls(self):
        self.assertEqual("kill!", tok("10.4", "interfice")["primary"])
        self.assertIn("Hebrew check: daqar, run through.", tok("10.4", "interfice")["note"])
        self.assertEqual("sin", tok("21.3", "peccatum")["primary"])
        self.assertIn("ashmah", tok("21.3", "peccatum")["note"])
        self.assertEqual("mercy", tok("16.34", "misericordia")["primary"])
        self.assertIn("chesed", tok("16.34", "misericordia")["note"])
        for ref in ("6.32", "6.48", "16.39", "21.29", "23.26"):
            hits = [GLOSSES[w["glossId"]] for w in VERSES[tuple(map(int, ref.split(".")))]["words"] if "mishkan" in (GLOSSES[w["glossId"]].get("note") or "")]
            self.assertTrue(hits, ref)
            self.assertTrue(all(g["primary"].endswith("tabernacle") for g in hits), ref)
        self.assertEqual("the LORD (YHWH)", tok("14.10", "Dominum")["primary"])

    def test_printed_oddities_and_line_read(self):
        self.assertEqual("its", tok("6.77", "sus")["primary"])
        self.assertEqual("will have struck", tok("11.6", "percusserit")["primary"])
        self.assertEqual("Future perfect.", tok("11.6", "percusserit")["note"])
        self.assertEqual("lest", tok("10.4", "ne")["primary"])
        self.assertEqual("faces", tok("12.8", "facies")["primary"])
        self.assertEqual("Ira (proper name)", tok("11.28", "Ira")["primary"])
        self.assertEqual("has given", tok("22.18", "dederit")["primary"])

    def test_earlier_books_keep_their_gloss_entries(self):
        for b in EARLIER:
            for w in words(b):
                self.assertNotIn("1 Paralipomenon", GLOSSES[w["glossId"]]["source"], w["glossId"])

    def test_not_clean_fixes(self):
        for ref in ("2.19", "2.20", "2.50", "4.1", "4.4"):
            g = tok(ref, "Hur")
            self.assertEqual(("Hur (proper name)", "curated:hur_1chr"), (g["primary"], g["id"]), ref)
        for ref, form, primary, gid in (("1.8", "Mesraim", "Mesraim (proper name: Mizraim)", "curated:mesraim_1chr"),
                                        ("1.42", "Aran", "Aran (proper name)", "curated:aran_aran_proper_name_1chr"),
                                        ("23.9", "Aran", "Aran (proper name: Haran)", "curated:aran_aran_proper_name_1chr2"),
                                        ("2.3", "Sela", "Sela (proper name: Shelah)", "curated:sela_1chr"),
                                        ("6.76", "Cariathaim", "Cariathaim (proper name: Kiriathaim)", "curated:cariathaim_1chr"),
                                        ("19.6", "Mesopotamia", "Mesopotamia (proper name)", "curated:mesopotamia_1chr")):
            g = tok(ref, form)
            self.assertEqual((primary, gid), (g["primary"], g["id"]), ref)
        import re as _re
        ids = {w["glossId"] for w in words(FIRST_PAR)}
        self.assertEqual([], [gid for gid in ids if _re.search(r"\([^()]*\(", GLOSSES[gid]["primary"] + " " + (GLOSSES[gid].get("note") or ""))])
        self.assertEqual("to the soldiers", tok("12.14", "militibus")["primary"])
        self.assertEqual("remaining", tok("23.31", "reliquis")["primary"])
        self.assertEqual(("act (do)", "ago; verb imper. 2 sg."), (tok("22.13", "age")["primary"], tok("22.13", "age")["definition"]))
        self.assertEqual(("act (do)", "ago; verb imper. 2 sg."), (tok("28.20", "age")["primary"], tok("28.20", "age")["definition"]))
        self.assertEqual(("of the thing", "res; noun f. gen. sg."), (tok("23.31", "rei")["primary"], tok("23.31", "rei")["definition"]))
