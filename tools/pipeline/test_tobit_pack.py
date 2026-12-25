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
PACK_SHA = "3e053dd7214d7cbb85c0fd48b557cb168f81ab2e0dacef645622f57adb9fe971"


def load(rel: str):
    return json.loads(gzip.decompress((DATA / rel).read_bytes()))


GLOSSES = load("glosses.json.gz")
EARLIER_BOOKS = ("Gen", "Exo", "Lev", "Num", "Deut", "Josh", "Judg", "Ruth", "1Sam", "2Sam", "1Kgs", "2Kgs", "1Chr", "2Chr", "Ezra", "Neh")
EARLIER = [load(f"books/{osis}.json.gz") for osis in EARLIER_BOOKS]
TOBIT = load("books/Tob.json.gz")
CATALOG = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
VERSES = {(v["chapter"], v["verse"]): v for v in TOBIT["verses"]}
TOKENS = {f"{v['chapter']}.{v['verse']}#{i}": w for v in TOBIT["verses"] for i, w in enumerate(v["words"])}
DRBO = {k: t for k, t in B.load_drbo_douay().items() if k.startswith("Tob.")}
ENG = B.parse_douay(B.DOUAY_TOBIT)
SOURCES = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
PINS = (ROOT / "vendor" / "SOURCE_PINS.md").read_text(encoding="utf-8")


def words(book):
    return [w for verse in book["verses"] for w in verse["words"]]


def scriba_tokens():
    tokens = {}
    for row in B.tobit_rows():
        for ref in row["tokenRefs"].split():
            tokens[ref] = row
    return tokens


def gloss_at(ref: str) -> dict:
    return GLOSSES[TOKENS[ref]["glossId"]]


class TobitPackTest(unittest.TestCase):
    def test_scriba_file_is_pinned_by_hash_and_row_count(self):
        raw = B.TOBIT_SCRIBA_FINAL.read_bytes()
        self.assertEqual(PACK_SHA, hashlib.sha256(raw).hexdigest())
        self.assertEqual(B.TOBIT_SCRIBA_SHA256, hashlib.sha256(raw).hexdigest())
        self.assertEqual(2100, len(json.loads(raw)["rows"]))
        self.assertEqual(2100, B.TOBIT_SCRIBA_ROWS)
        self.assertIn(B.TOBIT_SCRIBA_SHA256, SOURCES)

    def test_a_tampered_or_unfinished_scriba_file_is_refused(self):
        data = json.loads(B.TOBIT_SCRIBA_FINAL.read_text(encoding="utf-8"))
        data["rows"][0]["proposedPrimary"] += " x"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "final.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            with mock.patch.object(B, "TOBIT_SCRIBA_FINAL", path), self.assertRaises(AssertionError):
                B.tobit_rows()
            data["rows"][0]["status"] = "draft"
            path.write_text(json.dumps(data), encoding="utf-8")
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            with mock.patch.object(B, "TOBIT_SCRIBA_FINAL", path), mock.patch.object(B, "TOBIT_SCRIBA_SHA256", digest), self.assertRaises(ValueError):
                B.tobit_rows()

    def test_every_token_has_exactly_one_scriba_row_and_ships_its_gloss(self):
        rows = B.tobit_rows()
        refs = [ref for row in rows for ref in row["tokenRefs"].split()]
        self.assertEqual(len(refs), len(set(refs)))
        self.assertEqual(5041, len(refs))
        self.assertEqual((298, 5041), (len(TOBIT["verses"]), len(words(TOBIT))))
        reviewed = scriba_tokens()
        self.assertEqual(set(TOKENS), set(reviewed))
        for ref, row in reviewed.items():
            w = TOKENS[ref]
            self.assertIn(w["la"], row["surfaceForms"], ref)
            primary, note = B.scriba_row_text(row)
            self.assertEqual(primary, GLOSSES[w["glossId"]]["primary"], ref)
            if note:
                self.assertEqual(note, GLOSSES[w["glossId"]].get("note"), ref)

    def test_every_new_key_carries_the_tob_suffix(self):
        ids = {w["glossId"] for w in words(TOBIT)}
        earlier = {w["glossId"] for b in EARLIER for w in words(b)}
        self.assertEqual(898, len(ids - earlier))
        for gid in ids - earlier:
            self.assertTrue(gid.endswith("_tob") or re.search(r"_tob\d+$", gid), gid)

    def test_every_token_has_a_reviewed_gloss_and_a_phonetic(self):
        for w in words(TOBIT):
            self.assertIn(w["glossId"], GLOSSES)
            self.assertFalse(w["glossId"].startswith("stub:"), w["glossId"])
            self.assertFalse(w["phoneticPending"], w["la"])

    def test_douay_equals_drbo_verse_for_verse(self):
        self.assertEqual(set(DRBO), {v["id"] for v in TOBIT["verses"]})
        self.assertEqual({}, {v["id"]: v["english"]["text"] for v in TOBIT["verses"] if v["english"]["text"] != DRBO[v["id"]]})
        self.assertEqual((1, 3), tuple(sum(len(f) for f in t.values()) for t in B.DOUAY_FIXES["Tob"]))
        self.assertEqual((1, 2), tuple(len(t) for t in B.DOUAY_FIXES["Tob"]))

    def test_drbo_tobias_pages_are_in_the_single_drbo_pin(self):
        raw = B.DRBO_DOUAY.read_bytes()
        self.assertEqual(B.DRBO_DOUAY_SHA256, hashlib.sha256(raw).hexdigest())
        pages = [u for u in json.loads(raw)["pages"] if "/chapter/17" in u]
        self.assertEqual([f"https://www.drbo.org/chapter/17{c:03d}.htm" for c in range(1, 15)], pages)
        for url in pages:
            self.assertIn(f"| {url} | {json.loads(raw)['pages'][url]} |", SOURCES)
        self.assertIn(B.DRBO_DOUAY_SHA256, SOURCES)
        self.assertIn(B.DRBO_DOUAY_SHA256, PINS)
        self.assertEqual(298, len(DRBO))
        self.assertEqual([], sorted((ROOT / "vendor" / "drbo").glob("drbo_douay_*.json")))

    def test_no_remap_and_no_dummy_verses(self):
        self.assertEqual({}, B.DOUAY_SOURCES["Tob"])
        self.assertEqual(set(), set(B.DRBO_RESTORES["Tob"]))
        self.assertFalse([t for t in ENG.values() if "dummy" in t.lower()])
        for v in TOBIT["verses"]:
            self.assertTrue(v["english"]["text"].strip(), v["id"])
            self.assertFalse(B.DOUAY_PLACEHOLDER.search(v["english"]["text"]), v["id"])

    def test_catalog_lists_tob_after_neh(self):
        books = CATALOG["books"]
        self.assertEqual([*EARLIER_BOOKS, "Tob", "Jdt", "Esth", "Job", "Ps", "Prov", "Eccl", "Song", "Wis", "Sir", "Isa", "Jer", "Lam", "Bar", "Ezek", "Dan", "Hos", "Joel", "Amos", "Obad", "Jonah", "Mic", "Nah", "Hab", "Zeph", "Hag", "Zech", "Mal", "1Macc", "2Macc", "Matt", "Mark", "Luke", "John", "Acts", "Rom", "1Cor", "2Cor", "Gal", "Eph", "Phil", "Col", "1Thess", "2Thess", "1Tim", "2Tim", "Titus", "Phlm", "Heb", "Jas", "1Pet", "2Pet", "1John", "2John", "3John", "Jude", "Rev"], [b["osis"] for b in books])
        book = next(b for b in books if b["osis"] == "Tob")
        self.assertEqual(("Tobias", 16, 14, 298, "data/books/Tob.json.gz"), (book["title"], book["order"], book["chapters"], book["verses"], book["assetGz"]))
        self.assertEqual(("0.1.73-poc", "0.1.73-poc", 73, 35809, 0), (B.PACK_VERSION, CATALOG["version"], CATALOG["totals"]["books"], CATALOG["totals"]["verses"], CATALOG["totals"]["glossStubs"]))
        self.assertEqual("0.1.37-poc", TOBIT["meta"]["version"])
        self.assertEqual(("Tob", "Tobias"), (TOBIT["meta"]["book"], TOBIT["meta"]["title"]))
        self.assertTrue(all(v["id"] == f"Tob.{v['chapter']}.{v['verse']}" for v in TOBIT["verses"]))
        gradle = (ROOT / "app" / "build.gradle.kts").read_text(encoding="utf-8")
        self.assertIn("versionCode = 74", gradle)
        self.assertIn('versionName = "0.1.73-poc"', gradle)

    def test_future_perfect_tokens_read_will_have_with_the_exact_note(self):
        checked = []
        for row in B.tobit_rows():
            if not (re.search(r"fut\. ?perf", row["parse"] or "") or row["note"] == "Future perfect."):
                continue
            for ref in row["tokenRefs"].split():
                checked.append(ref)
                g = gloss_at(ref)
                self.assertIn("will have", g["primary"], ref)
                self.assertEqual("Future perfect.", g["note"], ref)
        self.assertEqual(24, len(checked))
        for gid in {w["glossId"] for w in words(TOBIT)}:
            text = json.dumps(GLOSSES[gid], ensure_ascii=False)
            self.assertNotIn("usually uses", text, gid)
            self.assertNotIn("often uses", text, gid)

    def test_no_lepra_tokens_and_no_skin_disease_wording(self):
        self.assertEqual([], [ref for ref, w in TOKENS.items() if "lepr" in w["la"].lower()])
        for gid in {w["glossId"] for w in words(TOBIT)}:
            self.assertNotIn("skin disease", json.dumps(GLOSSES[gid], ensure_ascii=False).lower(), gid)

    def test_greek_check_rows_keep_the_latin_base_and_carry_the_note(self):
        rows = B.tobit_rows()
        noted = [r for r in rows if "Greek check:" in (r["note"] or "")]
        self.assertEqual(285, len(noted))
        self.assertEqual(316, sum(len(r["tokenRefs"].split()) for r in noted))
        self.assertEqual(17, sum(r["greekCheck"] == "applied" for r in rows))
        for r in noted:
            for ref in r["tokenRefs"].split():
                self.assertIn("Greek check:", gloss_at(ref).get("note") or "", ref)
        broader = [ref for ref, w in TOKENS.items() if "Latin is broader; Greek check:" in (gloss_at(ref).get("note") or "")]
        self.assertEqual(23, len(broader))
        greek_source = [gid for gid in {w["glossId"] for w in words(TOBIT)} if GLOSSES[gid]["source"] == B.TOBIT_GREEK_SOURCE]
        self.assertEqual(17, len(greek_source))
        for gid in greek_source:
            self.assertIn("Greek check:", GLOSSES[gid].get("note") or "", gid)
        self.assertEqual(1773, sum(g["source"].endswith("Hebrew check") for g in GLOSSES.values()))
        self.assertEqual([], [ref for ref in TOKENS if "Hebrew check" in json.dumps(gloss_at(ref), ensure_ascii=False)])

    def test_learner_text_has_no_agent_or_process_words(self):
        ids = {w["glossId"] for w in words(TOBIT)}
        self.assertEqual({}, {gid: user_notes.agent_text_in(GLOSSES[gid]) for gid in ids if user_notes.agent_text_in(GLOSSES[gid])})
        exempt = {
            "curated:scribae_gen_2chr": ("of the scribe", "scriba; noun m. gen. sg."),
            "curated:scribae_ezra": ("scribe", "scriba; noun m. dat. sg."),
            "curated:scriba_4kgs": ("scribe", "scriba; noun m. nom. sg."),
            "curated:scribam_4kgs": ("scribe", "scriba; noun m. acc. sg."),
            "curated:scribae_3kgs": ("scribes", "scriba; noun m. nom. pl."),
            "curated:scribaeque_neh": ("and the scribe", "scriba; noun m. gen. sg. + -que"),
        }
        for gid in ids:
            g = GLOSSES[gid]
            text = " ".join(filter(None, [g["primary"], g.get("note"), g.get("definition"), *g.get("senses", [])]))
            if gid in exempt and (g["primary"], g.get("definition")) == exempt[gid]:
                text = " ".join(filter(None, [g["primary"], g.get("note"), *g.get("senses", [])]))
            self.assertNotRegex(text, user_notes.DRAFT_OR_AGENT_WORDS, gid)
            self.assertNotIn("MY CALL", text, gid)

    def test_no_scriba_exemption_is_needed_for_tobias(self):
        self.assertEqual([], [ref for ref, w in TOKENS.items() if "scrib" in w["la"].lower()])
        self.assertEqual([], sorted(k for k in user_notes.AGENT_EXEMPT_FIELDS if k[0].endswith("_tob") or "_tob" in k[0]))
        ids = {w["glossId"] for w in words(TOBIT)}
        self.assertEqual([], [gid for gid in ids if re.search(r"scriba|sofer|grammateus", json.dumps(GLOSSES[gid], ensure_ascii=False), re.I)])

    def test_ruled_future_perfect_rows(self):
        for ref, gid, primary in (
            ("4.3#1", "curated:acceperit_tob", "will have taken"),
            ("4.23#21", "curated:fecerimus_tob", "we will have done"),
            ("14.12#12", "curated:sepelieritis_tob", "you will have buried"),
        ):
            g = gloss_at(ref)
            self.assertEqual((gid, primary, "Future perfect."), (g["id"], g["primary"], g["note"]), ref)
        self.assertEqual([], [ref for ref in TOKENS if "sofer" in json.dumps(gloss_at(ref), ensure_ascii=False).lower()])

    def test_earlier_books_keep_their_gloss_entries(self):
        for b in EARLIER:
            for w in words(b):
                self.assertNotIn("Tobias", GLOSSES[w["glossId"]]["source"], w["glossId"])

    def test_proper_name_style_and_no_lowercase_proper_names(self):
        ids = {w["glossId"] for w in words(TOBIT)}
        self.assertEqual([], [gid for gid in ids if re.search(r"\([^()]*\(", GLOSSES[gid]["primary"] + " " + (GLOSSES[gid].get("note") or ""))])
        self.assertEqual([], [gid for gid in ids if "\u2014 proper name" in GLOSSES[gid]["primary"]])
        bad = [ref for ref, w in TOKENS.items() if w["la"][0].islower() and "proper name" in GLOSSES[w["glossId"]]["primary"]]
        self.assertEqual([], bad)
