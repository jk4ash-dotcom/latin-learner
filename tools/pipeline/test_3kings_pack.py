import gzip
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
EARLIER = [load(f"books/{osis}.json.gz") for osis in ("Gen", "Exo", "Lev", "Num", "Deut", "Josh", "Judg", "Ruth", "1Sam", "2Sam")]
THIRD_KINGS = load("books/1Kgs.json.gz")
CATALOG = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
VERSES = {(v["chapter"], v["verse"]): v for v in THIRD_KINGS["verses"]}
DRBO = {k: t for k, t in B.load_drbo_douay().items() if k.startswith("1Kgs.")}
ENG = B.parse_douay(B.DOUAY_THIRD_KINGS)
SOURCES = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
PINS = (ROOT / "vendor" / "SOURCE_PINS.md").read_text(encoding="utf-8")
CH6_SOURCE = {(6, 25): (6, 26), **{(6, v): (6, v + 2) for v in range(26, 39)}}


def words(book):
    return [w for verse in book["verses"] for w in verse["words"]]


def scriba_tokens():
    tokens = {}
    for row in B.third_kings_rows():
        for ref in row["tokenRefs"].split():
            verse, index = ref.split("#")
            tokens[(f"1Kgs.{verse}", int(index))] = row
    return tokens


def toks(ref: str, form: str) -> list:
    c, v = map(int, ref.split("."))
    found = [GLOSSES[w["glossId"]] for w in VERSES[(c, v)]["words"] if w["la"] == form]
    if not found:
        raise KeyError((ref, form))
    return found


def tok(ref: str, form: str, n: int = 0) -> dict:
    return toks(ref, form)[n]


class ThirdKingsPackTest(unittest.TestCase):
    def test_scriba_file_is_pinned_by_hash_and_row_count(self):
        raw = B.THIRD_KINGS_SCRIBA_FINAL.read_bytes()
        self.assertEqual("e57daf9bea2f505280a2d38ab4c830d23c2e6876c6e1b7a98647c1249c9a1bcb", hashlib.sha256(raw).hexdigest())
        self.assertEqual(B.THIRD_KINGS_SCRIBA_SHA256, hashlib.sha256(raw).hexdigest())
        self.assertEqual(4074, len(json.loads(raw)["rows"]))
        self.assertEqual(4074, B.THIRD_KINGS_SCRIBA_ROWS)
        self.assertIn(B.THIRD_KINGS_SCRIBA_SHA256, SOURCES)

    def test_a_tampered_or_unfinished_scriba_file_is_refused(self):
        data = json.loads(B.THIRD_KINGS_SCRIBA_FINAL.read_text(encoding="utf-8"))
        data["rows"][0]["proposedPrimary"] += " x"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "final.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            with mock.patch.object(B, "THIRD_KINGS_SCRIBA_FINAL", path), self.assertRaises(AssertionError):
                B.third_kings_rows()
            data["rows"][0]["status"] = "draft"
            path.write_text(json.dumps(data), encoding="utf-8")
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            with mock.patch.object(B, "THIRD_KINGS_SCRIBA_FINAL", path), mock.patch.object(B, "THIRD_KINGS_SCRIBA_SHA256", digest), self.assertRaises(ValueError):
                B.third_kings_rows()

    def test_every_token_has_exactly_one_scriba_row_and_ships_its_gloss(self):
        rows = B.third_kings_rows()
        refs = [ref for row in rows for ref in row["tokenRefs"].split()]
        self.assertEqual(len(refs), len(set(refs)))
        self.assertEqual(17319, len(refs))
        by_token = scriba_tokens()
        for verse in THIRD_KINGS["verses"]:
            for i, word in enumerate(verse["words"]):
                row = by_token.pop((verse["id"], i))
                self.assertIn(word["la"], row["surfaceForms"])
                gloss = GLOSSES[word["glossId"]]
                self.assertEqual(row["proposedPrimary"], gloss["primary"])
                if row["note"]:
                    self.assertEqual(row["note"], gloss["note"])
                self.assertFalse(word["glossId"].startswith("stub:"))
        self.assertEqual({}, by_token)

    def test_catalog_lists_3kings_after_2kings(self):
        books = CATALOG["books"]
        self.assertEqual(["Gen", "Exo", "Lev", "Num", "Deut", "Josh", "Judg", "Ruth", "1Sam", "2Sam", "1Kgs", "2Kgs", "1Chr", "2Chr", "Ezra", "Neh", "Tob", "Jdt", "Esth", "Job", "Ps", "Prov", "Eccl", "Song", "Wis", "Sir", "Isa", "Jer", "Lam", "Bar", "Ezek", "Dan", "Hos", "Joel", "Amos", "Obad", "Jonah", "Mic", "Nah", "Hab", "Zeph", "Hag", "Zech", "Mal", "1Macc", "2Macc", "Matt", "Mark", "Luke", "John", "Acts", "Rom", "1Cor", "2Cor", "Gal", "Eph", "Phil", "Col", "1Thess", "2Thess", "1Tim", "2Tim", "Titus", "Phlm", "Heb", "Jas", "1Pet", "2Pet", "1John", "2John", "3John", "Jude", "Rev"], [b["osis"] for b in books])
        book = books[10]
        self.assertEqual(("3 Kings", 10, 22, 817, "data/books/1Kgs.json.gz"), (book["title"], book["order"], book["chapters"], book["verses"], book["assetGz"]))
        self.assertEqual(("1Kgs", "3 Kings", "0.1.31-poc"), (THIRD_KINGS["meta"]["book"], THIRD_KINGS["meta"]["title"], THIRD_KINGS["meta"]["version"]))

    def test_chapter_6_remaps_around_the_6_25_dummy_and_no_dummy_ships(self):
        self.assertEqual(CH6_SOURCE, B.THIRD_KINGS_DOUAY_SOURCE)
        self.assertIn("dummy", ENG[(6, 25)].lower())
        for v in THIRD_KINGS["verses"]:
            text = v["english"]["text"]
            self.assertTrue(text.strip(), v["id"])
            self.assertNotIn("dummy", text.lower(), v["id"])
            self.assertFalse(B.DOUAY_PLACEHOLDER.search(text), v["id"])
        shipped = json.dumps(THIRD_KINGS, ensure_ascii=False).lower()
        self.assertNotIn("dummy verses", shipped)

    def test_douay_equals_drbo_verse_for_verse(self):
        self.assertEqual(set(DRBO), {v["id"] for v in THIRD_KINGS["verses"]})
        self.assertEqual({}, {v["id"]: v["english"]["text"] for v in THIRD_KINGS["verses"] if v["english"]["text"] != DRBO[v["id"]]})
        self.assertEqual((81, 4), tuple(sum(len(f) for f in t.values()) for t in B.DOUAY_FIXES["1Kgs"]))

    def test_3kings_pages_are_in_the_single_drbo_pin(self):
        raw = B.DRBO_DOUAY.read_bytes()
        self.assertEqual(B.DRBO_DOUAY_SHA256, hashlib.sha256(raw).hexdigest())
        pages = json.loads(raw)["pages"]
        self.assertEqual([f"https://www.drbo.org/chapter/11{c:03d}.htm" for c in range(1, 23)], [u for u in pages if "/chapter/11" in u])
        for url in [u for u in pages if "/chapter/11" in u]:
            self.assertIn(f"| {url} | {pages[url]} |", SOURCES)
        self.assertIn(B.DRBO_DOUAY_SHA256, PINS)
        self.assertEqual(817, len(DRBO))
        self.assertFalse((ROOT / "vendor" / "drbo" / "drbo_douay_3kings.json").exists())

    def test_learner_text_has_no_agent_or_process_words_with_exact_exemptions(self):
        ids = {w["glossId"] for w in words(THIRD_KINGS)}
        self.assertEqual({}, {gid: user_notes.agent_text_in(GLOSSES[gid]) for gid in ids if user_notes.agent_text_in(GLOSSES[gid])})
        for gid in ids:
            g = GLOSSES[gid]
            primary = None if (gid == "curated:propositio_3kgs" and g["primary"] == "proposal") else g["primary"]
            senses = [] if (gid == "curated:propositio_3kgs" and g.get("senses") == ["proposal"]) else g.get("senses", [])
            definition = None if (gid == "curated:scribae_3kgs" and g.get("definition") == "scriba; noun m. nom. pl.") else g.get("definition")
            text = " ".join(filter(None, [primary, g.get("note"), definition, *senses]))
            self.assertNotRegex(text, r"(?i)\b(scriba|sofer|grammateus|sleuth|draft|proposal|todo|fixme|redraft)\b", gid)
            self.assertNotIn("MY CALL", text, gid)
        prop = GLOSSES["curated:propositio_3kgs"]
        self.assertEqual("proposal", prop["primary"])
        self.assertEqual([], user_notes.agent_text_in(prop))

    def test_confirmed_calls(self):
        self.assertEqual("death", tok("20.42", "morte")["primary"])
        self.assertTrue(tok("20.42", "morte")["note"].startswith("Hebrew check: cherem"))
        self.assertEqual("stands", toks("7.27", "bases")[0]["primary"])
        self.assertEqual("of the stand", tok("7.32", "basis")["primary"])
        for form, gloss in (("sibilus", "whistling"), ("auræ", "of a breeze"), ("tenuis", "thin")):
            g = tok("19.12", form)
            self.assertEqual(gloss, g["primary"], form)
            self.assertTrue(g["note"].startswith("Hebrew check: "), form)
        self.assertEqual("effeminate men", tok("14.24", "effeminati")["primary"])

    def test_earlier_books_keep_their_gloss_entries(self):
        for book in EARLIER:
            for w in words(book):
                self.assertNotIn("3 Kings", GLOSSES[w["glossId"]]["source"], w["glossId"])

    def test_versions(self):
        self.assertEqual("0.1.31-poc", THIRD_KINGS["meta"]["version"])
        self.assertEqual("0.1.73-poc", B.PACK_VERSION)
        report = json.loads((ROOT / "reports" / "pack_3kings.json").read_text(encoding="utf-8"))
        self.assertEqual((22, 817, 17319, 4074, 0), (report["chapters"], report["verses"], report["tokens"], report["scribaRows"], report["glossStubTokens"]))


if __name__ == "__main__":
    unittest.main()
