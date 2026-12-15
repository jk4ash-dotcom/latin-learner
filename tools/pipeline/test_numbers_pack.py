import gzip
import hashlib
import json
import re
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "pipeline"))
import build_genesis_pack
import scriba_v0119

DATA = ROOT / "app" / "src" / "main" / "assets" / "data"


def load(rel: str):
    return json.loads(gzip.decompress((DATA / rel).read_bytes()))


GLOSSES = load("glosses.json.gz")
GENESIS = load("books/Gen.json.gz")
EXODUS = load("books/Exo.json.gz")
LEVITICUS = load("books/Lev.json.gz")
NUMBERS = load("books/Num.json.gz")
CATALOG = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
VERSES = {(v["chapter"], v["verse"]): v for v in NUMBERS["verses"]}
DOUAY = build_genesis_pack.parse_douay(build_genesis_pack.DOUAY_NUMBERS)
DRBO_7_13 = (
    "And his offering was a silver dish weighing one hundred and thirty sicles, a silver bowl of seventy sicles "
    "according to the weight of the sanctuary, both full of flour tempered with oil for a sacrifice:"
)


def words(book):
    return [w for verse in book["verses"] for w in verse["words"]]


def scriba_tokens():
    tokens = {}
    for row in build_genesis_pack.numbers_rows():
        for ref in row["tokenRefs"].split():
            verse, index = ref.split("#")
            tokens[(f"Num.{verse}", int(index))] = row
    return tokens


class NumbersPackTest(unittest.TestCase):
    def test_every_verse_carries_the_pinned_latin_and_the_resolved_douay_text(self):
        lat = build_genesis_pack.numbers_latin(build_genesis_pack.VULGATE_NUMBERS)
        self.assertEqual((1288, 36), (len(NUMBERS["verses"]), len(NUMBERS["chapters"])))
        for key, verse in VERSES.items():
            self.assertEqual(f"Num.{key[0]}.{key[1]}", verse["id"])
            self.assertEqual(lat[key], verse["latin"])
            self.assertEqual(build_genesis_pack.numbers_english(*key, DOUAY)[0], verse["english"]["text"])
            self.assertEqual(build_genesis_pack.tokenize_latin(lat[key]), [w["la"] for w in verse["words"]])
            if key[0] != 7 or not 4 <= key[1] <= 89:
                self.assertEqual(DOUAY[key], verse["english"]["text"], key)

    def test_douay_chapter_7_follows_vulgate_numbering(self):
        for v in range(1, 4):
            self.assertEqual(DOUAY[(7, v)], VERSES[(7, v)]["english"]["text"])
        for v in range(4, 90):
            text = VERSES[(7, v)]["english"]["text"]
            if v == 13:
                self.assertEqual(DRBO_7_13, text)
                self.assertEqual("Douay-Rheims Challoner (curated PD)", VERSES[(7, v)]["english"]["source"])
            elif v == 31:
                self.assertEqual(DOUAY[(7, 6)], text)
            elif v == 49:
                self.assertEqual(DOUAY[(7, 52)].replace("full of hour tempered", "full of flour tempered"), text)
                self.assertIn("full of hour tempered", DOUAY[(7, 52)])
            else:
                self.assertEqual(DOUAY[(7, v + 3)], text, v)
        self.assertTrue(DOUAY[(7, 16)].endswith("oil for"))
        self.assertEqual("And the Lord said to Moses:", VERSES[(7, 4)]["english"]["text"])
        self.assertTrue(VERSES[(7, 89)]["english"]["text"].startswith("And when Moses entered into the tabernacle of the covenant"))
        self.assertFalse([k for k, v in VERSES.items() if "dummy" in v["english"]["text"].lower() or " hour tempered" in v["english"]["text"]])
        self.assertEqual(86, len(NUMBERS["meta"]["gaps"]))
        sources = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
        self.assertIn("https://www.drbo.org/chapter/04007.htm", sources)
        for wrong, right in build_genesis_pack.NUMBERS_DOUAY_FIXES.values():
            self.assertIn(wrong, sources)
            self.assertIn(right, sources)

    def test_num_35_1_reads_campestribus(self):
        raw = build_genesis_pack.parse_vulgate(build_genesis_pack.VULGATE_NUMBERS, "NUM")
        self.assertIn("in campes tribus Moab", raw[(35, 1)])
        verse = VERSES[(35, 1)]
        self.assertIn("in campestribus Moab", verse["latin"])
        self.assertNotIn("campes ", verse["latin"])
        self.assertEqual(len(build_genesis_pack.tokenize_latin(raw[(35, 1)])) - 1, len(verse["words"]))
        token = next(w for w in verse["words"] if w["la"] == "campestribus")
        self.assertEqual("plains", GLOSSES[token["glossId"]]["primary"])
        sources = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
        for wrong, right in build_genesis_pack.NUMBERS_LATIN_FIXES.values():
            self.assertIn(wrong, sources)
            self.assertIn(right, sources)

    def test_every_token_ships_scribas_final_text(self):
        tokens = words(NUMBERS)
        self.assertEqual(19410, len(tokens))
        self.assertEqual([], [w["la"] for w in tokens if w["glossId"].startswith("stub:")])
        by_ref = {(v["id"], i): w for v in NUMBERS["verses"] for i, w in enumerate(v["words"])}
        reviewed = scriba_tokens()
        self.assertEqual(set(by_ref), set(reviewed))
        for ref, row in reviewed.items():
            w = by_ref[ref]
            gloss = GLOSSES[w["glossId"]]
            self.assertIn(w["la"], row["surfaceForms"], ref)
            self.assertEqual(row["proposedPrimary"], gloss["primary"], ref)
            if gloss["source"] in (build_genesis_pack.NUMBERS_SOURCE, build_genesis_pack.NUMBERS_HEBREW_SOURCE):
                self.assertEqual(row["note"] or scriba_v0119.NOTE, gloss["note"], ref)
                self.assertEqual(row["hebrewCheck"] == "applied", gloss["source"] == build_genesis_pack.NUMBERS_HEBREW_SOURCE, ref)
            else:
                self.assertIn(row["note"] or None, (None, gloss["note"]), ref)

    def test_no_numbers_token_reuses_a_verse_bound_hebrew_check_gloss(self):
        self.assertEqual(
            {"curated Biblical Latin (Exodus); Hebrew check", "curated Biblical Latin (Leviticus); Hebrew check"},
            set(build_genesis_pack.VERSE_BOUND_SOURCES),
        )
        self.assertEqual([], [w["glossId"] for w in words(NUMBERS) if GLOSSES[w["glossId"]]["source"] in build_genesis_pack.VERSE_BOUND_SOURCES])
        for gid in ("curated:affligetis", "curated:separationis", "curated:lepra_people_lepra"):
            self.assertNotIn(gid, {w["glossId"] for w in words(NUMBERS)})

    def test_an_older_id_is_reused_only_when_its_wording_and_note_match(self):
        older = {"primary": "plains", "note": "older note", "source": "curated Biblical Latin (Genesis POC); reviewed"}
        ids = {"curated:old": older}
        reuse = lambda note: build_genesis_pack.numbers_row_id("curated:new", "curated:old", "plains", note, dict(ids), set())
        self.assertEqual("curated:old", reuse(None))
        self.assertEqual("curated:old", reuse("older note"))
        self.assertEqual("curated:new", reuse("a note of its own"))
        hebrew = {"curated:old": {**older, "source": build_genesis_pack.LEVITICUS_HEBREW_SOURCE}}
        self.assertEqual("curated:new", build_genesis_pack.numbers_row_id("curated:new", "curated:old", "plains", None, hebrew, set()))

    def test_scriba_file_is_pinned_and_the_campestribus_patch_applies_once(self):
        data = json.loads(build_genesis_pack.NUMBERS_SCRIBA_FINAL.read_text(encoding="utf-8"))
        self.assertEqual(4879, len(data["rows"]))
        self.assertEqual({"final"}, {r["status"] for r in data["rows"]})
        self.assertEqual(19411, sum(len(r["tokenRefs"].split()) for r in data["rows"]))
        sources = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
        self.assertIn(hashlib.sha256(build_genesis_pack.NUMBERS_SCRIBA_FINAL.read_bytes()).hexdigest(), sources)
        self.assertIn(f"{build_genesis_pack.NUMBERS_SCRIBA_ROWS:,} rows", sources)
        rows = build_genesis_pack.numbers_rows()
        self.assertEqual((4877, 19410), (len(rows), sum(len(r["tokenRefs"].split()) for r in rows)))
        patched = {**data, "rows": rows}
        with tempfile.TemporaryDirectory() as tmp:
            edited = Path(tmp) / "final.json"
            edited.write_text(json.dumps(patched), encoding="utf-8")
            with mock.patch.object(build_genesis_pack, "NUMBERS_SCRIBA_FINAL", edited), \
                    mock.patch.object(build_genesis_pack, "NUMBERS_SCRIBA_ROWS", 4877):
                again = build_genesis_pack.numbers_rows()
        self.assertEqual(rows, again)
        report = json.loads((ROOT / "reports" / "pack_numbers.json").read_text(encoding="utf-8"))
        self.assertEqual((1288, 19410, 4879, 4877, 0), (report["verses"], report["tokens"], report["scribaRows"], report["scribaRowsApplied"], report["glossStubTokens"]))

    def test_the_build_refuses_any_row_status_but_final(self):
        for status in ("draft", "pending-james"):
            data = json.loads(build_genesis_pack.NUMBERS_SCRIBA_FINAL.read_text(encoding="utf-8"))
            data["rows"][0]["status"] = status
            with tempfile.TemporaryDirectory() as tmp:
                edited = Path(tmp) / "final.json"
                edited.write_text(json.dumps(data), encoding="utf-8")
                with mock.patch.object(build_genesis_pack, "NUMBERS_SCRIBA_FINAL", edited):
                    with self.subTest(status=status), self.assertRaisesRegex(ValueError, status):
                        build_genesis_pack.numbers_scriba_glosses({})

    def test_lepra_on_people_in_numbers_reads_leprosy(self):
        found = {(v["id"], w["la"]): GLOSSES[w["glossId"]]["primary"] for v in NUMBERS["verses"] for w in v["words"] if "lepr" in w["la"].lower()}
        self.assertEqual({("Num.5.2", "leprosum"): "leprous (one)", ("Num.12.10", "lepra"): "leprosy", ("Num.12.12", "lepra"): "leprosy"}, found)
        for gid in {w["glossId"] for w in words(NUMBERS)}:
            g = GLOSSES[gid]
            text = " ".join(filter(None, [g["primary"], g.get("note"), *g["senses"], g.get("definition")]))
            self.assertIsNone(re.search(r"(?i)\(tsara'at\)|person with leprosy|skin disease", text), gid)

    def test_earlier_books_keep_their_gloss_entries(self):
        for w in words(GENESIS) + words(EXODUS) + words(LEVITICUS):
            self.assertNotIn("Numbers", GLOSSES[w["glossId"]]["source"], w["glossId"])

    def test_every_book_declares_its_pack_version(self):
        for book in (GENESIS, EXODUS, LEVITICUS, NUMBERS):
            self.assertEqual(build_genesis_pack.BOOK_VERSIONS[book["meta"]["book"]], book["meta"]["version"])
        self.assertEqual("0.1.23-poc", NUMBERS["meta"]["version"])

    def test_catalog_lists_numbers(self):
        num = CATALOG["books"][3]
        self.assertEqual(("Num", "Numbers", 3, 36, 1288), (num["osis"], num["title"], num["order"], num["chapters"], num["verses"]))
        self.assertEqual("data/books/Num.json.gz", num["assetGz"])
        self.assertEqual(("0.1.23-poc", 4, 4887, 0), (CATALOG["version"], CATALOG["totals"]["books"], CATALOG["totals"]["verses"], CATALOG["totals"]["glossStubs"]))


if __name__ == "__main__":
    unittest.main()
