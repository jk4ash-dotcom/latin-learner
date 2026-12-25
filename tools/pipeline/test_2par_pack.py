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
PACK_SHA = "334536a82fcbe74814d31687a76d1cd1afade1dcabe3ab664a0fe4f6e913cb6f"


def load(rel: str):
    return json.loads(gzip.decompress((DATA / rel).read_bytes()))


GLOSSES = load("glosses.json.gz")
EARLIER_BOOKS = ("Gen", "Exo", "Lev", "Num", "Deut", "Josh", "Judg", "Ruth", "1Sam", "2Sam", "1Kgs", "2Kgs", "1Chr")
EARLIER = [load(f"books/{osis}.json.gz") for osis in EARLIER_BOOKS]
SECOND_PAR = load("books/2Chr.json.gz")
CATALOG = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
VERSES = {(v["chapter"], v["verse"]): v for v in SECOND_PAR["verses"]}
TOKENS = {f"{v['chapter']}.{v['verse']}#{i}": w for v in SECOND_PAR["verses"] for i, w in enumerate(v["words"])}
DRBO = B.load_drbo_second_par()
ENG = B.parse_douay(B.DOUAY_SECOND_PAR)
SOURCES = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
PINS = (ROOT / "vendor" / "SOURCE_PINS.md").read_text(encoding="utf-8")


def words(book):
    return [w for verse in book["verses"] for w in verse["words"]]


def scriba_tokens():
    tokens = {}
    for row in B.second_par_rows():
        for ref in row["tokenRefs"].split():
            tokens[ref] = row
    return tokens


def gloss_at(ref: str) -> dict:
    return GLOSSES[TOKENS[ref]["glossId"]]


class SecondParPackTest(unittest.TestCase):
    def test_scriba_file_is_pinned_by_hash_and_row_count(self):
        raw = B.SECOND_PAR_SCRIBA_FINAL.read_bytes()
        self.assertEqual(PACK_SHA, hashlib.sha256(raw).hexdigest())
        self.assertEqual(B.SECOND_PAR_SCRIBA_SHA256, hashlib.sha256(raw).hexdigest())
        self.assertEqual(4531, len(json.loads(raw)["rows"]))
        self.assertEqual(4531, B.SECOND_PAR_SCRIBA_ROWS)
        self.assertIn(B.SECOND_PAR_SCRIBA_SHA256, SOURCES)

    def test_a_tampered_or_unfinished_scriba_file_is_refused(self):
        data = json.loads(B.SECOND_PAR_SCRIBA_FINAL.read_text(encoding="utf-8"))
        data["rows"][0]["proposedPrimary"] += " x"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "final.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            with mock.patch.object(B, "SECOND_PAR_SCRIBA_FINAL", path), self.assertRaises(AssertionError):
                B.second_par_rows()
            data["rows"][0]["status"] = "draft"
            path.write_text(json.dumps(data), encoding="utf-8")
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            with mock.patch.object(B, "SECOND_PAR_SCRIBA_FINAL", path), mock.patch.object(B, "SECOND_PAR_SCRIBA_SHA256", digest), self.assertRaises(ValueError):
                B.second_par_rows()

    def test_every_token_has_exactly_one_scriba_row_and_ships_its_gloss(self):
        rows = B.second_par_rows()
        refs = [ref for row in rows for ref in row["tokenRefs"].split()]
        self.assertEqual(len(refs), len(set(refs)))
        self.assertEqual(18019, len(refs))
        self.assertEqual((822, 18019), (len(SECOND_PAR["verses"]), len(words(SECOND_PAR))))
        reviewed = scriba_tokens()
        self.assertEqual(set(TOKENS), set(reviewed))
        for ref, row in reviewed.items():
            w = TOKENS[ref]
            self.assertIn(w["la"], row["surfaceForms"], ref)
            primary, note = B.scriba_row_text(row)
            self.assertEqual(primary, GLOSSES[w["glossId"]]["primary"], ref)
            if note:
                self.assertEqual(note, GLOSSES[w["glossId"]].get("note"), ref)

    def test_every_new_key_carries_the_2chr_suffix(self):
        ids = {w["glossId"] for w in words(SECOND_PAR)}
        earlier = {w["glossId"] for b in EARLIER for w in words(b)}
        self.assertEqual(1197, len(ids - earlier))
        for gid in ids - earlier:
            self.assertTrue(gid.endswith("_2chr") or re.search(r"_2chr\d+$", gid), gid)

    def test_every_token_has_a_reviewed_gloss_and_a_phonetic(self):
        for w in words(SECOND_PAR):
            self.assertIn(w["glossId"], GLOSSES)
            self.assertFalse(w["glossId"].startswith("stub:"), w["glossId"])
            self.assertFalse(w["phoneticPending"], w["la"])

    def test_douay_equals_drbo_verse_for_verse(self):
        self.assertEqual(set(DRBO), {v["id"] for v in SECOND_PAR["verses"]})
        self.assertEqual({}, {v["id"]: v["english"]["text"] for v in SECOND_PAR["verses"] if v["english"]["text"] != DRBO[v["id"]]})
        self.assertEqual((72, 9), tuple(sum(len(f) for f in t.values()) for t in B.DOUAY_FIXES["2Chr"]))
        self.assertEqual((68, 9), tuple(len(t) for t in B.DOUAY_FIXES["2Chr"]))

    def test_drbo_2par_pages_are_in_the_single_drbo_pin(self):
        raw = B.DRBO_DOUAY.read_bytes()
        self.assertEqual(B.DRBO_DOUAY_SHA256, hashlib.sha256(raw).hexdigest())
        pages = [u for u in json.loads(raw)["pages"] if "/chapter/14" in u]
        self.assertEqual([f"https://www.drbo.org/chapter/14{c:03d}.htm" for c in range(1, 37)], pages)
        for url in pages:
            self.assertIn(f"| {url} | {json.loads(raw)['pages'][url]} |", SOURCES)
        self.assertIn(B.DRBO_DOUAY_SHA256, SOURCES)
        self.assertIn(B.DRBO_DOUAY_SHA256, PINS)
        self.assertEqual(822, len(DRBO))
        self.assertEqual([], sorted((ROOT / "vendor" / "drbo").glob("drbo_douay_*.json")))

    def test_chapters_4_and_30_shifts_are_the_only_remap(self):
        expected = {**{(4, v): (4, v + 1) for v in range(2, 23)}, **{(30, v): (30, v + 1) for v in range(2, 28)}}
        self.assertEqual(expected, B.SECOND_PAR_DOUAY_SOURCE)
        self.assertEqual(set(), set(B.DRBO_RESTORES["2Chr"]))
        self.assertFalse([t for t in ENG.values() if "dummy" in t.lower()])
        for ref in ("4.2", "4.22", "30.2", "30.27"):
            c, v = map(int, ref.split("."))
            self.assertEqual(DRBO[f"2Chr.{ref}"], VERSES[(c, v)]["english"]["text"], ref)
        for v in SECOND_PAR["verses"]:
            self.assertTrue(v["english"]["text"].strip(), v["id"])
            self.assertFalse(B.DOUAY_PLACEHOLDER.search(v["english"]["text"]), v["id"])

    def test_catalog_lists_2chr_after_1chr(self):
        books = CATALOG["books"]
        self.assertEqual([*EARLIER_BOOKS, "2Chr", "Ezra", "Neh", "Tob", "Jdt", "Esth", "Job", "Ps", "Prov", "Eccl", "Song", "Wis", "Sir", "Isa", "Jer", "Lam", "Bar", "Ezek", "Dan", "Hos", "Joel", "Amos", "Obad", "Jonah", "Mic", "Nah", "Hab", "Zeph", "Hag", "Zech", "Mal", "1Macc", "2Macc", "Matt", "Mark", "Luke", "John", "Acts", "Rom", "1Cor", "2Cor", "Gal", "Eph", "Phil", "Col", "1Thess", "2Thess", "1Tim", "2Tim", "Titus", "Phlm", "Heb", "Jas", "1Pet", "2Pet", "1John", "2John", "3John", "Jude", "Rev"], [b["osis"] for b in books])
        book = next(b for b in books if b["osis"] == "2Chr")
        self.assertEqual(("2 Paralipomenon", 13, 36, 822, "data/books/2Chr.json.gz"), (book["title"], book["order"], book["chapters"], book["verses"], book["assetGz"]))
        self.assertEqual(("0.1.73-poc", "0.1.73-poc", 73, 35809, 0), (B.PACK_VERSION, CATALOG["version"], CATALOG["totals"]["books"], CATALOG["totals"]["verses"], CATALOG["totals"]["glossStubs"]))
        self.assertEqual("0.1.34-poc", SECOND_PAR["meta"]["version"])
        self.assertEqual(("2Chr", "2 Paralipomenon"), (SECOND_PAR["meta"]["book"], SECOND_PAR["meta"]["title"]))
        self.assertTrue(all(v["id"] == f"2Chr.{v['chapter']}.{v['verse']}" for v in SECOND_PAR["verses"]))
        gradle = (ROOT / "app" / "build.gradle.kts").read_text(encoding="utf-8")
        self.assertIn("versionCode = 74", gradle)
        self.assertIn('versionName = "0.1.73-poc"', gradle)

    def test_future_perfect_tokens_read_will_have_with_the_exact_note(self):
        checked = []
        for row in B.second_par_rows():
            if not (re.search(r"fut\. ?perf", row["parse"] or "") or row["note"] == "Future perfect."):
                continue
            for ref in row["tokenRefs"].split():
                checked.append(ref)
                g = gloss_at(ref)
                self.assertIn("will have", g["primary"], ref)
                self.assertEqual("Future perfect.", g["note"], ref)
        self.assertEqual(66, len(checked))
        for gid in {w["glossId"] for w in words(SECOND_PAR)}:
            text = json.dumps(GLOSSES[gid], ensure_ascii=False)
            self.assertNotIn("usually uses", text, gid)
            self.assertNotIn("often uses", text, gid)

    def test_lepra_tokens_keep_the_leviticus_wording(self):
        noun = "Hebrew check: Hebrew tsara'at, a range of scaly or discolouring skin conditions."
        person = "Hebrew check: metsora', one with tsara'at; Hebrew tsara'at, a range of scaly or discolouring skin conditions."
        expected = {
            "26.19#14": ("lepra", "leprosy", noun),
            "26.20#10": ("lepram", "leprosy", noun),
            "26.21#4": ("leprosus", "leprous", person),
            "26.21#16": ("lepra", "leprosy", noun),
            "26.23#15": ("leprosus", "leprous", person),
        }
        found = sorted(ref for ref, w in TOKENS.items() if "lepr" in w["la"].lower())
        self.assertEqual(sorted(expected), found)
        rows = scriba_tokens()
        for ref, (form, primary, note) in expected.items():
            g = gloss_at(ref)
            self.assertEqual((form, primary, note), (TOKENS[ref]["la"], g["primary"], g["note"]), ref)
            self.assertEqual("lepra_people", rows[ref]["swapGroup"], ref)
            self.assertTrue(g["id"].endswith("_2chr"), g["id"])
        for gid in {w["glossId"] for w in words(SECOND_PAR)}:
            self.assertNotIn("skin disease", json.dumps(GLOSSES[gid], ensure_ascii=False).lower(), gid)

    def test_human_lord_13_6_has_its_own_2chr_entry(self):
        g = gloss_at("13.6#12")
        self.assertEqual(("dominum", "curated:dominum_2chr", "lord (master)", "dominus; noun m. acc. sg."), (TOKENS["13.6#12"]["la"], g["id"], g["primary"], g["definition"]))
        for ref in ("2.14#52", "2.15#11"):
            self.assertIn("lord (master)", gloss_at(ref)["primary"], ref)
            self.assertNotIn("LORD", gloss_at(ref)["primary"], ref)

    def test_learner_text_has_no_agent_or_process_words(self):
        ids = {w["glossId"] for w in words(SECOND_PAR)}
        self.assertEqual({}, {gid: user_notes.agent_text_in(GLOSSES[gid]) for gid in ids if user_notes.agent_text_in(GLOSSES[gid])})
        exempt = {
            "curated:scribae_gen_2chr": ("of the scribe", "scriba; noun m. gen. sg."),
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
        self.assertEqual("scriba; noun m. gen. sg.", user_notes.AGENT_EXEMPT_FIELDS[("curated:scribae_gen_2chr", "definition")])
        self.assertNotIn(("curated:scribae_gen_2chr", "id"), user_notes.AGENT_EXEMPT_FIELDS)
        self.assertNotIn(("curated:scribae_gen_2chr", "note"), user_notes.AGENT_EXEMPT_FIELDS)
        base = dict(GLOSSES["curated:scribae_gen_2chr"])
        self.assertEqual(("of the scribe", "scriba; noun m. gen. sg."), (base["primary"], base["definition"]))
        self.assertEqual([], user_notes.agent_text_in(base))
        for field in ("note", "primary"):
            self.assertTrue(user_notes.agent_text_in({**base, field: base.get(field, "") + " Scriba"}), field)
        self.assertTrue(user_notes.agent_text_in({**base, "definition": "scriba; noun m. gen. sg. Scriba"}))
        found = sorted(ref for ref, w in TOKENS.items() if "scrib" in w["la"].lower())
        self.assertEqual(["24.11#16", "26.11#12", "34.13#10", "34.15#4", "34.20#13"], found)
        self.assertEqual("curated:scribae_gen_2chr", TOKENS["26.11#12"]["glossId"])
        self.assertEqual("curated:scribae_gen_2chr", TOKENS["34.20#13"]["glossId"])

    def test_earlier_books_keep_their_gloss_entries(self):
        for b in EARLIER:
            for w in words(b):
                self.assertNotIn("2 Paralipomenon", GLOSSES[w["glossId"]]["source"], w["glossId"])

    def test_proper_name_style_and_no_lowercase_proper_names(self):
        ids = {w["glossId"] for w in words(SECOND_PAR)}
        self.assertEqual([], [gid for gid in ids if re.search(r"\([^()]*\(", GLOSSES[gid]["primary"] + " " + (GLOSSES[gid].get("note") or ""))])
        self.assertEqual([], [gid for gid in ids if "\u2014 proper name" in GLOSSES[gid]["primary"]])
        bad = [ref for ref, w in TOKENS.items() if w["la"][0].islower() and "proper name" in GLOSSES[w["glossId"]]["primary"]]
        self.assertEqual([], bad)
