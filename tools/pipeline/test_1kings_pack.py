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
EARLIER = [load(f"books/{osis}.json.gz") for osis in ("Gen", "Exo", "Lev", "Num", "Deut", "Josh", "Judg", "Ruth")]
FIRST_KINGS = load("books/1Sam.json.gz")
CATALOG = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
VERSES = {(v["chapter"], v["verse"]): v for v in FIRST_KINGS["verses"]}
DRBO = {k: t for k, t in B.load_drbo_douay().items() if k.startswith("1Sam.")}
ENG = B.parse_douay(B.DOUAY_FIRST_KINGS)
SOURCES = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
PINS = (ROOT / "vendor" / "SOURCE_PINS.md").read_text(encoding="utf-8")


def words(book):
    return [w for verse in book["verses"] for w in verse["words"]]


def scriba_tokens():
    tokens = {}
    for row in B.first_kings_rows():
        for ref in row["tokenRefs"].split():
            verse, index = ref.split("#")
            tokens[(f"1Sam.{verse}", int(index))] = row
    return tokens


def tok(ref: str, form: str) -> dict:
    c, v = map(int, ref.split("."))
    for w in VERSES[(c, v)]["words"]:
        if w["la"] == form:
            return GLOSSES[w["glossId"]]
    raise KeyError((ref, form))


class FirstKingsPackTest(unittest.TestCase):
    def test_scriba_file_is_pinned_by_hash_and_row_count(self):
        raw = B.FIRST_KINGS_SCRIBA_FINAL.read_bytes()
        self.assertEqual("4312863dbdd640be94ab82c943192ad82960157a6206885e7457b7c3dde2f301", hashlib.sha256(raw).hexdigest())
        self.assertEqual(B.FIRST_KINGS_SCRIBA_SHA256, hashlib.sha256(raw).hexdigest())
        self.assertEqual(4444, len(json.loads(raw)["rows"]))
        self.assertEqual(4444, B.FIRST_KINGS_SCRIBA_ROWS)
        self.assertIn(B.FIRST_KINGS_SCRIBA_SHA256, SOURCES)

    def test_a_tampered_or_unfinished_scriba_file_is_refused(self):
        data = json.loads(B.FIRST_KINGS_SCRIBA_FINAL.read_text(encoding="utf-8"))
        data["rows"][0]["proposedPrimary"] += " x"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "final.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            with mock.patch.object(B, "FIRST_KINGS_SCRIBA_FINAL", path), self.assertRaises(AssertionError):
                B.first_kings_rows()
            data["rows"][0]["status"] = "draft"
            path.write_text(json.dumps(data), encoding="utf-8")
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            with mock.patch.object(B, "FIRST_KINGS_SCRIBA_FINAL", path), mock.patch.object(B, "FIRST_KINGS_SCRIBA_SHA256", digest), self.assertRaises(ValueError):
                B.first_kings_rows()

    def test_every_token_has_exactly_one_scriba_row_and_ships_its_gloss(self):
        rows = B.first_kings_rows()
        refs = [ref for row in rows for ref in row["tokenRefs"].split()]
        self.assertEqual(len(refs), len(set(refs)))
        self.assertEqual(18395, len(refs))
        self.assertEqual((811, 18395), (len(FIRST_KINGS["verses"]), len(words(FIRST_KINGS))))
        by_ref = {(v["id"], i): w for v in FIRST_KINGS["verses"] for i, w in enumerate(v["words"])}
        reviewed = scriba_tokens()
        self.assertEqual(set(by_ref), set(reviewed))
        for ref, row in reviewed.items():
            w = by_ref[ref]
            self.assertIn(w["la"], row["surfaceForms"], ref)
            self.assertEqual(row["proposedPrimary"], GLOSSES[w["glossId"]]["primary"], ref)

    def test_catalog_lists_1kings_after_ruth(self):
        books = CATALOG["books"]
        self.assertEqual(["Gen", "Exo", "Lev", "Num", "Deut", "Josh", "Judg", "Ruth", "1Sam"], [b["osis"] for b in books][:9])
        book = books[8]
        self.assertEqual(("1 Kings", 8, 31, 811, "data/books/1Sam.json.gz"), (book["title"], book["order"], book["chapters"], book["verses"], book["assetGz"]))
        self.assertEqual(("1Sam", "1 Kings"), (FIRST_KINGS["meta"]["book"], FIRST_KINGS["meta"]["title"]))
        self.assertEqual(["1Sam"], sorted({v["book"] for v in FIRST_KINGS["verses"]} | {c["book"] for c in FIRST_KINGS["chapters"]}))
        self.assertTrue(all(v["id"] == f"1Sam.{v['chapter']}.{v['verse']}" for v in FIRST_KINGS["verses"]))

    def test_every_token_has_a_reviewed_gloss_and_a_phonetic(self):
        for w in words(FIRST_KINGS):
            self.assertIn(w["glossId"], GLOSSES)
            self.assertFalse(w["glossId"].startswith("stub:"), w["glossId"])
            self.assertFalse(w["phoneticPending"], w["la"])

    def test_numbering_is_one_to_one_with_no_restores_or_gaps(self):
        self.assertEqual({}, B.FIRST_KINGS_DOUAY_SOURCE)
        self.assertEqual({}, B.DRBO_RESTORES["1Sam"])
        self.assertEqual(set(VERSES), set(ENG))
        self.assertEqual([], FIRST_KINGS["meta"]["gaps"])
        self.assertEqual(31, len(FIRST_KINGS["chapters"]))
        self.assertEqual({"Douay-Rheims Challoner (eng-dra)"}, {v["english"]["source"] for v in FIRST_KINGS["verses"]})
        self.assertTrue(VERSES[(21, 1)]["english"]["text"].startswith("And David came to Nobe"))

    def test_no_dummy_verses_text_ships(self):
        for v in FIRST_KINGS["verses"]:
            text = v["english"]["text"]
            self.assertTrue(text.strip(), v["id"])
            self.assertNotIn("dummy", text.lower(), v["id"])
            self.assertFalse(B.DOUAY_PLACEHOLDER.search(text), v["id"])
        shipped = json.dumps(FIRST_KINGS, ensure_ascii=False).lower()
        self.assertNotIn("dummy verses", shipped)
        for g in (GLOSSES[w["glossId"]] for w in words(FIRST_KINGS)):
            self.assertNotIn("dummy", " ".join(filter(None, [g["primary"], g.get("note")])).lower())

    def test_douay_equals_drbo_verse_for_verse(self):
        self.assertEqual(set(DRBO), {v["id"] for v in FIRST_KINGS["verses"]})
        self.assertEqual({}, {v["id"]: v["english"]["text"] for v in FIRST_KINGS["verses"] if v["english"]["text"] != DRBO[v["id"]]})
        self.assertEqual((23, 20), tuple(sum(len(f) for f in t.values()) for t in B.DOUAY_FIXES["1Sam"]))

    def test_the_1kings_pages_are_in_the_single_drbo_pin(self):
        raw = B.DRBO_DOUAY.read_bytes()
        self.assertEqual(B.DRBO_DOUAY_SHA256, hashlib.sha256(raw).hexdigest())
        pages = [url for url in json.loads(raw)["pages"] if url.startswith("https://www.drbo.org/chapter/09")]
        self.assertEqual([f"https://www.drbo.org/chapter/09{c:03d}.htm" for c in range(1, 32)], pages)
        for url in pages:
            self.assertIn(f"| {url} | {json.loads(raw)['pages'][url]} |", SOURCES)
        self.assertIn(B.DRBO_DOUAY_SHA256, SOURCES)
        self.assertIn(B.DRBO_DOUAY_SHA256, PINS)
        self.assertEqual(811, len(DRBO))
        self.assertEqual([], sorted((ROOT / "vendor" / "drbo").glob("drbo_douay_*.json")))

    def test_the_reuse_map_reads_the_same_with_crlf_or_lf_line_endings(self):
        raw = B.FIRST_KINGS_KEY_REUSE.read_bytes()
        built = {}
        with tempfile.TemporaryDirectory() as tmp:
            for name, data in (("lf", raw.replace(b"\r\n", b"\n")), ("crlf", raw.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))):
                path = Path(tmp) / f"{name}.csv"
                path.write_bytes(data)
                with mock.patch.object(B, "FIRST_KINGS_KEY_REUSE", path):
                    glosses = {}
                    by_token, _, _ = B.first_kings_scriba_glosses(glosses)
                built[name] = ({k: gid for k, (gid, _) in by_token.items()}, glosses)
        self.assertEqual(built["lf"], built["crlf"])

    def test_learner_text_has_no_agent_or_process_words(self):
        ids = {w["glossId"] for w in words(FIRST_KINGS)}
        self.assertEqual({}, {gid: user_notes.agent_text_in(GLOSSES[gid]) for gid in ids if user_notes.agent_text_in(GLOSSES[gid])})
        for gid in ids:
            g = GLOSSES[gid]
            text = " ".join(filter(None, [g["primary"], g.get("note"), g.get("definition"), *g.get("senses", [])]))
            self.assertNotRegex(text, r"(?i)\b(scriba|sofer|grammateus|sleuth|draft|proposal|todo|fixme|redraft)\b", gid)

    def test_line_read_senses(self):
        self.assertEqual("called", tok("4.21", "vocabit")["primary"])
        self.assertIn("printed vocabit (b/v spelling of vocavit)", tok("4.21", "vocabit")["note"])
        self.assertEqual("Sene (proper name: Seneh)", tok("14.4", "Sene")["primary"])
        self.assertEqual("in vain", tok("25.21", "frustra")["primary"])
        self.assertEqual("three", tok("30.12", "tribus")["primary"])
        self.assertEqual("I come", tok("10.8", "veniam")["primary"])
        self.assertEqual("seeing", tok("26.3", "Videns")["primary"])

    def test_human_and_divine_lord(self):
        self.assertEqual("the LORD (YHWH)", tok("13.14", "Dominus")["primary"])
        self.assertEqual("O Lord", tok("1.11", "Domine")["primary"])
        self.assertEqual("to (my) lord (master)", tok("24.7", "domino")["primary"])
        self.assertEqual("lord (master)", tok("26.16", "dominum")["primary"])

    def test_hebrew_check(self):
        self.assertEqual("devoted to destruction", tok("15.8", "interfecit")["primary"])
        self.assertTrue(tok("15.8", "interfecit")["note"].startswith("Latin is broader; Hebrew check:"))
        self.assertEqual("bribes", tok("8.3", "munera")["primary"])
        self.assertEqual("bribe (ransom)", tok("12.3", "munus")["primary"])
        self.assertEqual("strong", tok("2.2", "fortis")["primary"])
        self.assertIn("tsur", tok("2.2", "fortis")["note"])
        self.assertEqual("mercy", tok("20.8", "misericordiam")["primary"])
        self.assertTrue(tok("20.8", "misericordiam")["note"].startswith("Hebrew check: chesed, steadfast love."))

    def test_divine_name(self):
        for w in words(FIRST_KINGS):
            g = GLOSSES[w["glossId"]]
            text = " ".join(filter(None, [g["primary"], g.get("note")]))
            self.assertNotRegex(text, r"\b(Yahweh|Jehovah)\b", w["glossId"])
            if "YHWH" in g["primary"]:
                self.assertTrue(w["la"].lower().startswith("domin"), (w["la"], w["glossId"]))

    def test_no_shipped_gloss_names_an_agent(self):
        self.assertEqual({}, {gid: user_notes.agent_text_in(g) for gid, g in GLOSSES.items() if user_notes.agent_text_in(g)})
        self.assertEqual([], [gid for gid in GLOSSES if user_notes.AGENT_NAMES.search(gid)])

    def test_versions(self):
        self.assertEqual("0.1.29-poc", FIRST_KINGS["meta"]["version"])
        self.assertEqual("0.1.29-poc", B.BOOK_VERSIONS["1Sam"])
        report = json.loads((ROOT / "reports" / "pack_1kings.json").read_text(encoding="utf-8"))
        self.assertEqual((31, 811, 18395, 4444, 0), (report["chapters"], report["verses"], report["tokens"], report["scribaRows"], report["glossStubTokens"]))

    def test_earlier_books_keep_their_gloss_entries(self):
        for book in EARLIER:
            for w in words(book):
                self.assertNotIn("1 Kings", GLOSSES[w["glossId"]]["source"], w["glossId"])


if __name__ == "__main__":
    unittest.main()
