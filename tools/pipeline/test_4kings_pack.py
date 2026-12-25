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
EARLIER = [load(f"books/{osis}.json.gz") for osis in ("Gen", "Exo", "Lev", "Num", "Deut", "Josh", "Judg", "Ruth", "1Sam", "2Sam", "1Kgs")]
FOURTH_KINGS = load("books/2Kgs.json.gz")
CATALOG = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
VERSES = {(v["chapter"], v["verse"]): v for v in FOURTH_KINGS["verses"]}
DRBO = {k: t for k, t in B.load_drbo_douay().items() if k.startswith("2Kgs.")}
SOURCES = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
PINS = (ROOT / "vendor" / "SOURCE_PINS.md").read_text(encoding="utf-8")


def words(book):
    return [w for verse in book["verses"] for w in verse["words"]]


def scriba_tokens():
    tokens = {}
    for row in B.fourth_kings_rows():
        for ref in row["tokenRefs"].split():
            verse, index = ref.split("#")
            tokens[(f"2Kgs.{verse}", int(index))] = row
    return tokens


def toks(ref: str, form: str) -> list:
    c, v = map(int, ref.split("."))
    found = [GLOSSES[w["glossId"]] for w in VERSES[(c, v)]["words"] if w["la"] == form]
    if not found:
        raise KeyError((ref, form))
    return found


def tok(ref: str, form: str, n: int = 0) -> dict:
    return toks(ref, form)[n]


class FourthKingsPackTest(unittest.TestCase):
    def test_scriba_file_is_pinned_by_hash_and_row_count(self):
        raw = B.FOURTH_KINGS_SCRIBA_FINAL.read_bytes()
        self.assertEqual("845445043e8fadcffd75b16faf6f8486eb961d5d75cc48ea5eff82ef87032336", hashlib.sha256(raw).hexdigest())
        self.assertEqual(B.FOURTH_KINGS_SCRIBA_SHA256, hashlib.sha256(raw).hexdigest())
        self.assertEqual(3706, len(json.loads(raw)["rows"]))
        self.assertEqual(3706, B.FOURTH_KINGS_SCRIBA_ROWS)
        self.assertIn(B.FOURTH_KINGS_SCRIBA_SHA256, SOURCES)

    def test_a_tampered_or_unfinished_scriba_file_is_refused(self):
        data = json.loads(B.FOURTH_KINGS_SCRIBA_FINAL.read_text(encoding="utf-8"))
        data["rows"][0]["proposedPrimary"] += " x"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "final.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            with mock.patch.object(B, "FOURTH_KINGS_SCRIBA_FINAL", path), self.assertRaises(AssertionError):
                B.fourth_kings_rows()
            data["rows"][0]["status"] = "draft"
            path.write_text(json.dumps(data), encoding="utf-8")
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            with mock.patch.object(B, "FOURTH_KINGS_SCRIBA_FINAL", path), mock.patch.object(B, "FOURTH_KINGS_SCRIBA_SHA256", digest), self.assertRaises(ValueError):
                B.fourth_kings_rows()

    def test_every_token_has_exactly_one_scriba_row_and_ships_its_gloss(self):
        rows = B.fourth_kings_rows()
        refs = [ref for row in rows for ref in row["tokenRefs"].split()]
        self.assertEqual(len(refs), len(set(refs)))
        self.assertEqual(16061, len(refs))
        by_token = scriba_tokens()
        for verse in FOURTH_KINGS["verses"]:
            for i, word in enumerate(verse["words"]):
                row = by_token.pop((verse["id"], i))
                self.assertIn(word["la"], row["surfaceForms"])
                gloss = GLOSSES[word["glossId"]]
                self.assertEqual(row["proposedPrimary"], gloss["primary"])
                if row["note"]:
                    self.assertEqual(row["note"], gloss["note"])
                self.assertFalse(word["glossId"].startswith("stub:"))
        self.assertEqual({}, by_token)

    def test_catalog_lists_4kings_after_3kings(self):
        books = CATALOG["books"]
        self.assertEqual(["Gen", "Exo", "Lev", "Num", "Deut", "Josh", "Judg", "Ruth", "1Sam", "2Sam", "1Kgs", "2Kgs", "1Chr", "2Chr", "Ezra", "Neh", "Tob", "Jdt", "Esth", "Job", "Ps", "Prov", "Eccl", "Song", "Wis", "Sir", "Isa", "Jer", "Lam", "Bar", "Ezek", "Dan", "Hos", "Joel", "Amos", "Obad", "Jonah", "Mic", "Nah", "Hab", "Zeph", "Hag", "Zech", "Mal", "1Macc", "2Macc", "Matt", "Mark", "Luke", "John", "Acts", "Rom", "1Cor", "2Cor", "Gal", "Eph", "Phil", "Col", "1Thess", "2Thess", "1Tim", "2Tim", "Titus", "Phlm", "Heb", "Jas", "1Pet", "2Pet", "1John", "2John", "3John", "Jude", "Rev"], [b["osis"] for b in books])
        book = books[11]
        self.assertEqual(("4 Kings", 11, 25, 719, "data/books/2Kgs.json.gz"), (book["title"], book["order"], book["chapters"], book["verses"], book["assetGz"]))
        self.assertEqual(("2Kgs", "4 Kings", "0.1.32-poc"), (FOURTH_KINGS["meta"]["book"], FOURTH_KINGS["meta"]["title"], FOURTH_KINGS["meta"]["version"]))

    def test_douay_equals_drbo_verse_for_verse(self):
        self.assertEqual(set(DRBO), {v["id"] for v in FOURTH_KINGS["verses"]})
        self.assertEqual({}, {v["id"]: v["english"]["text"] for v in FOURTH_KINGS["verses"] if v["english"]["text"] != DRBO[v["id"]]})
        self.assertEqual((75, 5), tuple(sum(len(f) for f in t.values()) for t in B.DOUAY_FIXES["2Kgs"]))
        for v in FOURTH_KINGS["verses"]:
            self.assertFalse(B.DOUAY_PLACEHOLDER.search(v["english"]["text"]), v["id"])
            self.assertNotIn("dummy", v["english"]["text"].lower(), v["id"])

    def test_4kings_pages_are_in_the_single_drbo_pin(self):
        raw = B.DRBO_DOUAY.read_bytes()
        self.assertEqual(B.DRBO_DOUAY_SHA256, hashlib.sha256(raw).hexdigest())
        pages = json.loads(raw)["pages"]
        self.assertEqual([f"https://www.drbo.org/chapter/12{c:03d}.htm" for c in range(1, 26)], [u for u in pages if "/chapter/12" in u])
        for url in [u for u in pages if "/chapter/12" in u]:
            self.assertIn(f"| {url} | {pages[url]} |", SOURCES)
        self.assertIn(B.DRBO_DOUAY_SHA256, PINS)
        self.assertEqual(719, len(DRBO))
        self.assertFalse((ROOT / "vendor" / "drbo" / "drbo_douay_4kings.json").exists())

    def test_15_13_trigesimo_novo_anno_is_glossed_as_printed_with_note(self):
        g = tok("15.13", "novo")
        self.assertEqual("new", g["primary"])
        self.assertEqual('As printed: novo ("new"), between trigesimo and anno.', g["note"])

    def test_lepra_notes_follow_dec_14_ruling(self):
        for gid in ("curated:lepra_4kgs", "curated:leprae_4kgs", "curated:leprosus_4kgs", "curated:leprosi_leprous_4kgs", "curated:leprosi_leprous_men_4kgs"):
            g = GLOSSES[gid]
            self.assertFalse(B.lepra_ruled_out(g["primary"]), gid)
            self.assertFalse(B.lepra_ruled_out(g["note"]), gid)
            self.assertNotIn("skin disease", g["note"].lower(), gid)

    def test_learner_text_has_no_agent_or_process_words_with_exact_exemptions(self):
        ids = {w["glossId"] for w in words(FOURTH_KINGS)}
        self.assertEqual({}, {gid: user_notes.agent_text_in(GLOSSES[gid]) for gid in ids if user_notes.agent_text_in(GLOSSES[gid])})
        for gid in ids:
            g = GLOSSES[gid]
            definition = None if (gid, "definition") in user_notes.AGENT_EXEMPT_FIELDS and g.get("definition") == user_notes.AGENT_EXEMPT_FIELDS[(gid, "definition")] else g.get("definition")
            text = " ".join(filter(None, [g["primary"], g.get("note"), definition, *g.get("senses", [])]))
            self.assertNotRegex(text, r"(?i)\b(scriba|sofer|grammateus|sleuth|draft|proposal|todo|fixme|redraft)\b", gid)
            self.assertNotIn("MY CALL", text, gid)

    def test_perfect_subjunctive_exempt_and_line_read_senses(self):
        g = tok("2.16", "tulerit")
        self.assertEqual("(it) has taken away", g["primary"])
        self.assertIn("Perfect subjunctive", g["note"])
        for ref, form, gloss in (("18.17", "juxta", "beside"), ("19.2", "scribam", "scribe"), ("20.9", "lineis", "lines (degrees)"), ("25.19", "Sopher", "Sopher (proper name)")):
            self.assertIn(gloss, [x["primary"] for x in toks(ref, form)], (ref, form))

    def test_divine_name_and_earlier_books_unchanged(self):
        for w in words(FOURTH_KINGS):
            g = GLOSSES[w["glossId"]]
            text = " ".join(filter(None, [g["primary"], g.get("note")]))
            self.assertNotRegex(text, r"\b(Yahweh|Jehovah)\b", w["glossId"])
        for book in EARLIER:
            for w in words(book):
                self.assertNotIn("4 Kings", GLOSSES[w["glossId"]]["source"], w["glossId"])

    def test_versions(self):
        self.assertEqual("0.1.32-poc", FOURTH_KINGS["meta"]["version"])
        self.assertEqual("0.1.73-poc", B.PACK_VERSION)
        self.assertEqual(("0.1.73-poc", 73, 35809, 0), (CATALOG["version"], CATALOG["totals"]["books"], CATALOG["totals"]["verses"], CATALOG["totals"]["glossStubs"]))
        report = json.loads((ROOT / "reports" / "pack_4kings.json").read_text(encoding="utf-8"))
        self.assertEqual((25, 719, 16061, 3706, 0), (report["chapters"], report["verses"], report["tokens"], report["scribaRows"], report["glossStubTokens"]))


if __name__ == "__main__":
    unittest.main()
