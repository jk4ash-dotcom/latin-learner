import gzip
import hashlib
import json
import re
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
EARLIER = [load(f"books/{osis}.json.gz") for osis in ("Gen", "Exo", "Lev", "Num", "Deut", "Josh", "Judg", "Ruth", "1Sam")]
SECOND_KINGS = load("books/2Sam.json.gz")
CATALOG = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
VERSES = {(v["chapter"], v["verse"]): v for v in SECOND_KINGS["verses"]}
DRBO = {k: t for k, t in B.load_drbo_douay().items() if k.startswith("2Sam.")}
ENG = B.parse_douay(B.DOUAY_SECOND_KINGS)
SOURCES = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
PINS = (ROOT / "vendor" / "SOURCE_PINS.md").read_text(encoding="utf-8")


def words(book):
    return [w for verse in book["verses"] for w in verse["words"]]


def scriba_tokens():
    tokens = {}
    for row in B.second_kings_rows():
        for ref in row["tokenRefs"].split():
            verse, index = ref.split("#")
            tokens[(f"2Sam.{verse}", int(index))] = row
    return tokens


def tok(ref: str, form: str) -> dict:
    c, v = map(int, ref.split("."))
    for w in VERSES[(c, v)]["words"]:
        if w["la"] == form:
            return GLOSSES[w["glossId"]]
    raise KeyError((ref, form))


class SecondKingsPackTest(unittest.TestCase):
    def test_scriba_file_is_pinned_by_hash_and_row_count(self):
        raw = B.SECOND_KINGS_SCRIBA_FINAL.read_bytes()
        self.assertEqual("dbe1e290e1a50ad918ec86a3796c51130dac57ff64bfc91dd84bb23f191cca05", hashlib.sha256(raw).hexdigest())
        self.assertEqual(B.SECOND_KINGS_SCRIBA_SHA256, hashlib.sha256(raw).hexdigest())
        self.assertEqual(3704, len(json.loads(raw)["rows"]))
        self.assertEqual(3704, B.SECOND_KINGS_SCRIBA_ROWS)
        self.assertIn(B.SECOND_KINGS_SCRIBA_SHA256, SOURCES)

    def test_a_tampered_or_unfinished_scriba_file_is_refused(self):
        data = json.loads(B.SECOND_KINGS_SCRIBA_FINAL.read_text(encoding="utf-8"))
        data["rows"][0]["proposedPrimary"] += " x"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "final.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            with mock.patch.object(B, "SECOND_KINGS_SCRIBA_FINAL", path), self.assertRaises(AssertionError):
                B.second_kings_rows()
            data["rows"][0]["status"] = "draft"
            path.write_text(json.dumps(data), encoding="utf-8")
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            with mock.patch.object(B, "SECOND_KINGS_SCRIBA_FINAL", path), mock.patch.object(B, "SECOND_KINGS_SCRIBA_SHA256", digest), self.assertRaises(ValueError):
                B.second_kings_rows()

    def test_every_token_has_exactly_one_scriba_row_and_ships_its_gloss(self):
        rows = B.second_kings_rows()
        refs = [ref for row in rows for ref in row["tokenRefs"].split()]
        self.assertEqual(len(refs), len(set(refs)))
        self.assertEqual(14723, len(refs))
        self.assertEqual((695, 14723), (len(SECOND_KINGS["verses"]), len(words(SECOND_KINGS))))
        by_ref = {(v["id"], i): w for v in SECOND_KINGS["verses"] for i, w in enumerate(v["words"])}
        reviewed = scriba_tokens()
        self.assertEqual(set(by_ref), set(reviewed))
        for ref, row in reviewed.items():
            w = by_ref[ref]
            self.assertIn(w["la"], row["surfaceForms"], ref)
            self.assertEqual(row["proposedPrimary"], GLOSSES[w["glossId"]]["primary"], ref)

    def test_every_token_has_a_reviewed_gloss_and_a_phonetic(self):
        for w in words(SECOND_KINGS):
            self.assertIn(w["glossId"], GLOSSES)
            self.assertFalse(w["glossId"].startswith("stub:"), w["glossId"])
            self.assertFalse(w["phoneticPending"], w["la"])

    def test_the_reuse_map_reads_the_same_with_crlf_or_lf_line_endings(self):
        raw = B.SECOND_KINGS_KEY_REUSE.read_bytes()
        built = {}
        with tempfile.TemporaryDirectory() as tmp:
            for name, data in (("lf", raw.replace(b"\r\n", b"\n")), ("crlf", raw.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))):
                path = Path(tmp) / f"{name}.csv"
                path.write_bytes(data)
                with mock.patch.object(B, "SECOND_KINGS_KEY_REUSE", path):
                    glosses = {}
                    by_token, _, _ = B.second_kings_scriba_glosses(glosses)
                built[name] = ({k: gid for k, (gid, _) in by_token.items()}, glosses)
        self.assertEqual(built["lf"], built["crlf"])

    def test_the_reuse_map_parses_the_same_with_lf_crlf_or_cr_line_endings(self):
        raw = B.SECOND_KINGS_KEY_REUSE.read_bytes().replace(b"\r\n", b"\n").replace(b"\r", b"\n")
        built = {}
        with tempfile.TemporaryDirectory() as tmp:
            for name, data in (("lf", raw), ("crlf", raw.replace(b"\n", b"\r\n")), ("cr", raw.replace(b"\n", b"\r"))):
                path = Path(tmp) / f"{name}.csv"
                path.write_bytes(data)
                with mock.patch.object(B, "SECOND_KINGS_KEY_REUSE", path):
                    glosses = {}
                    by_token, _, _ = B.second_kings_scriba_glosses(glosses)
                built[name] = ({k: gid for k, (gid, _) in by_token.items()}, glosses)
        self.assertEqual(built["lf"], built["crlf"])
        self.assertEqual(built["lf"], built["cr"])

    def test_2sam_owned_ids_end_with_the_2sam_suffix(self):
        owned = [gid for gid, g in GLOSSES.items() if g.get("source", "").startswith("curated Biblical Latin (2 Kings)")]
        self.assertEqual(2039, len(owned))
        self.assertIn("curated:scribe_2sam", owned)
        self.assertEqual([], [gid for gid in owned if not re.search(r"_2sam\d*$", gid)])

    def test_learner_text_has_no_agent_or_process_words(self):
        ids = {w["glossId"] for w in words(SECOND_KINGS)}
        self.assertEqual({}, {gid: user_notes.agent_text_in(GLOSSES[gid]) for gid in ids if user_notes.agent_text_in(GLOSSES[gid])})
        for gid in ids:
            g = GLOSSES[gid]
            text = " ".join(filter(None, [gid.replace("_", " "), g["primary"], g.get("note"), g["source"], *g.get("senses", [])]))
            self.assertNotRegex(text, r"(?i)\b(scriba|sofer|grammateus|sleuth|draft|proposal|todo|fixme|redraft)\b", gid)

    def test_divine_name(self):
        for w in words(SECOND_KINGS):
            g = GLOSSES[w["glossId"]]
            text = " ".join(filter(None, [g["primary"], g.get("note")]))
            self.assertNotRegex(text, r"\b(Yahweh|Jehovah)\b", w["glossId"])
            if "YHWH" in g["primary"]:
                self.assertTrue(w["la"].lower().startswith("domin"), (w["la"], w["glossId"]))

    def test_no_shipped_gloss_names_an_agent(self):
        self.assertEqual({}, {gid: user_notes.agent_text_in(g) for gid, g in GLOSSES.items() if user_notes.agent_text_in(g)})
        self.assertEqual([], [gid for gid in GLOSSES if user_notes.AGENT_NAMES.search(gid)])

    def test_earlier_books_keep_their_gloss_entries(self):
        for book in EARLIER:
            for w in words(book):
                self.assertNotIn("2 Kings", GLOSSES[w["glossId"]]["source"], w["glossId"])

    def test_catalog_lists_2kings_after_1kings(self):
        books = CATALOG["books"]
        self.assertEqual(["Gen", "Exo", "Lev", "Num", "Deut", "Josh", "Judg", "Ruth", "1Sam", "2Sam"], [b["osis"] for b in books][:10])
        book = books[9]
        self.assertEqual(("2 Kings", 9, 24, 695, "data/books/2Sam.json.gz"), (book["title"], book["order"], book["chapters"], book["verses"], book["assetGz"]))
        self.assertEqual(("2Sam", "2 Kings"), (SECOND_KINGS["meta"]["book"], SECOND_KINGS["meta"]["title"]))

    def test_chapter_5_source_map_and_the_5_10_restore(self):
        self.assertEqual({(5, v): (5, v + 1) for v in [*range(2, 10), *range(11, 26)]}, B.SECOND_KINGS_DOUAY_SOURCE)
        self.assertEqual({(5, 10)}, set(B.DRBO_RESTORES["2Sam"]))
        self.assertEqual((DRBO["2Sam.5.10"], B.DRBO_RESTORE_SOURCE), (VERSES[(5, 10)]["english"]["text"], VERSES[(5, 10)]["english"]["source"]))
        self.assertTrue(ENG[(5, 11)].lower().startswith("dummy"))
        self.assertNotIn((5, 11), set(B.SECOND_KINGS_DOUAY_SOURCE.values()))

    def test_13_39_is_joined_with_13_38_and_its_english_is_not_repeated(self):
        self.assertEqual({"2Sam": {(13, 39): (13, 38)}, "Jdt": {(4, 6): (4, 5)}, "Ps": {(19, 10): (19, 9), (28, 11): (28, 10), (150, 6): (150, 5)}, "Sir": {(29, 17): (29, 16)}, "Isa": {(46, 12): (46, 11)}, "Amos": {(9, 15): (9, 14)}, "1Thess": {(4, 12): (4, 11)}, "2Thess": {(2, 11): (2, 10)}}, B.DOUAY_JOINED)
        self.assertNotIn("2Sam.13.39", DRBO)
        host, joined = VERSES[(13, 38)]["english"], VERSES[(13, 39)]["english"]
        self.assertEqual(DRBO["2Sam.13.38"], host["text"])
        self.assertIn("And king David ceased to pursue after Absalom", host["text"])
        self.assertNotIn("joinedWith", host)
        self.assertEqual(("", "2Sam.13.38"), (joined["text"], joined["joinedWith"]))
        self.assertEqual(1, sum("ceased to pursue after Absalom" in v["english"]["text"] for v in SECOND_KINGS["verses"]))
        self.assertEqual(["2Sam.13.39"], [v["id"] for v in SECOND_KINGS["verses"] if "joinedWith" in v["english"]])
        gap = [g for g in SECOND_KINGS["meta"]["gaps"] if g["vulgate"] == "2Sam.13.39"]
        self.assertEqual([("2Sam.13.38", "joined_with_previous")], [(g["douay"], g["resolution"]) for g in gap])
        self.assertEqual(["2Sam.13.38", "2Sam.13.39"], next(c["verseIds"] for c in SECOND_KINGS["chapters"] if c["chapter"] == 13)[-2:])

    def test_the_guard_refuses_a_joined_verse_that_repeats_text_or_drops_its_link(self):
        for change in ({"text": DRBO["2Sam.13.38"]}, {"joinedWith": None}, {"joinedWith": "2Sam.13.37"}):
            pack = json.loads(json.dumps(SECOND_KINGS))
            english = next(v for v in pack["verses"] if v["id"] == "2Sam.13.39")["english"]
            english.update({k: v for k, v in change.items() if v is not None})
            if change == {"joinedWith": None}:
                del english["joinedWith"]
            with self.subTest(change=change), self.assertRaises(AssertionError):
                B.douay_guard({"2Sam": pack})
        B.douay_guard({"2Sam": SECOND_KINGS})

    def test_douay_equals_drbo_verse_for_verse(self):
        self.assertEqual(set(DRBO), {v["id"] for v in SECOND_KINGS["verses"]} - {"2Sam.13.39"})
        self.assertEqual({}, {v["id"]: v["english"]["text"] for v in SECOND_KINGS["verses"] if v["id"] != "2Sam.13.39" and v["english"]["text"] != DRBO[v["id"]]})
        self.assertEqual((25, 4), tuple(sum(len(f) for f in t.values()) for t in B.DOUAY_FIXES["2Sam"]))
        for v in SECOND_KINGS["verses"]:
            self.assertFalse(B.DOUAY_PLACEHOLDER.search(v["english"]["text"]), v["id"])
            self.assertNotIn("dummy", v["english"]["text"].lower(), v["id"])

    def test_the_2kings_pages_are_in_the_single_drbo_pin(self):
        raw = B.DRBO_DOUAY.read_bytes()
        pages = json.loads(raw)["pages"]
        self.assertEqual([f"https://www.drbo.org/chapter/10{c:03d}.htm" for c in range(1, 25)], [u for u in pages if u.startswith("https://www.drbo.org/chapter/10")])
        for url in [u for u in pages if u.startswith("https://www.drbo.org/chapter/10")]:
            self.assertIn(f"| {url} | {pages[url]} |", SOURCES)
        self.assertIn(B.DRBO_DOUAY_SHA256, PINS)
        self.assertEqual(694, len(DRBO))

    def test_the_scribe_row_ships_under_a_neutral_id_with_its_latin_lemma(self):
        self.assertEqual({"curated:scriba_2sam": "curated:scribe_2sam"}, B.SECOND_KINGS_IDS)
        self.assertNotIn("curated:scriba_2sam", GLOSSES)
        g = GLOSSES["curated:scribe_2sam"]
        self.assertEqual(("scribe", "scriba; noun m. nom. sg."), (g["primary"], g["definition"]))
        self.assertEqual([], user_notes.agent_text_in(g))
        for ref in ("8.17", "20.25"):
            self.assertEqual(g, tok(ref, "scriba"))
        self.assertEqual(["curated scriba 2sam", "scriba; noun m. nom. sg."], user_notes.agent_text_in({**g, "id": "curated:scriba_2sam"}))
        self.assertTrue(user_notes.agent_text_in({**g, "note": "Checked by Scriba."}))

    def test_line_read_senses(self):
        self.assertEqual("sawed", tok("12.31", "serravit")["primary"])
        self.assertEqual("noon", tok("11.2", "meridiem")["primary"])
        self.assertEqual("south", tok("24.7", "meridiem")["primary"])
        self.assertEqual("seer", tok("15.27", "videns")["primary"])
        self.assertEqual("three", tok("13.38", "tribus")["primary"])
        self.assertEqual("Eleazar (proper name)", tok("23.9", "Eleazar")["primary"])

    def test_human_and_divine_lord(self):
        self.assertEqual("the LORD (YHWH)", tok("7.18", "Domino")["primary"])
        self.assertEqual("O Lord", tok("7.18", "Domine")["primary"])
        self.assertEqual("lord (master)", tok("14.9", "domine")["primary"])

    def test_hebrew_check(self):
        self.assertEqual("avengers of blood (go'el ha-dam)", tok("14.11", "proximi")["primary"])
        self.assertTrue(tok("14.11", "proximi")["note"].startswith("Latin is broader; Hebrew check:"))

    def test_versions(self):
        self.assertEqual("0.1.30-poc", SECOND_KINGS["meta"]["version"])
        self.assertEqual("0.1.72-poc", B.PACK_VERSION)
        self.assertEqual(("0.1.72-poc", 72, 35404, 0), (CATALOG["version"], CATALOG["totals"]["books"], CATALOG["totals"]["verses"], CATALOG["totals"]["glossStubs"]))
        report = json.loads((ROOT / "reports" / "pack_2kings.json").read_text(encoding="utf-8"))
        self.assertEqual((24, 695, 14723, 3704, 0), (report["chapters"], report["verses"], report["tokens"], report["scribaRows"], report["glossStubTokens"]))


if __name__ == "__main__":
    unittest.main()
