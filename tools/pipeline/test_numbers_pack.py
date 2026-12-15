import csv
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


SICLES_FIXES = {
    (3, 47): 1, (7, 14): 1, (7, 19): 2, (7, 20): 1, (7, 25): 2, (7, 26): 1, (7, 31): 2, (7, 32): 1, (7, 37): 2, (7, 38): 1,
    (7, 43): 2, (7, 44): 1, (7, 49): 2, (7, 50): 1, (7, 61): 2, (7, 62): 1, (7, 67): 2, (7, 68): 1, (7, 73): 2, (7, 74): 1,
    (7, 79): 2, (7, 80): 1, (7, 85): 3, (7, 86): 2,
}
SIDES_THE_REAL_WORD = {(8, 4), (22, 27), (33, 55)}


def sicles(text, key):
    return re.sub(r"\bsides\b", "sicles", text) if key in SICLES_FIXES else text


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
                self.assertEqual(sicles(DOUAY[key], key), verse["english"]["text"], key)

    def test_douay_chapter_7_follows_vulgate_numbering(self):
        for v in range(1, 4):
            self.assertEqual(DOUAY[(7, v)], VERSES[(7, v)]["english"]["text"])
        for v in range(4, 90):
            text = VERSES[(7, v)]["english"]["text"]
            if v == 13:
                self.assertEqual(DRBO_7_13, text)
                self.assertEqual("Douay-Rheims Challoner (curated PD)", VERSES[(7, v)]["english"]["source"])
            elif v == 31:
                self.assertEqual(sicles(DOUAY[(7, 6)], (7, 31)), text)
            elif v == 49:
                self.assertEqual(sicles(DOUAY[(7, 52)].replace("full of hour tempered", "full of flour tempered"), (7, 49)), text)
                self.assertIn("full of hour tempered", DOUAY[(7, 52)])
            else:
                self.assertEqual(sicles(DOUAY[(7, v + 3)], (7, v)), text, v)
        self.assertTrue(DOUAY[(7, 16)].endswith("oil for"))
        self.assertEqual("And the Lord said to Moses:", VERSES[(7, 4)]["english"]["text"])
        self.assertTrue(VERSES[(7, 89)]["english"]["text"].startswith("And when Moses entered into the tabernacle of the covenant"))
        self.assertFalse([k for k, v in VERSES.items() if "dummy" in v["english"]["text"].lower() or " hour tempered" in v["english"]["text"]])
        self.assertEqual(86, len(NUMBERS["meta"]["gaps"]))
        sources = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
        self.assertIn("https://www.drbo.org/chapter/04007.htm", sources)
        for fixes in build_genesis_pack.NUMBERS_DOUAY_FIXES.values():
            for wrong, right, _ in fixes:
                self.assertIn(wrong, sources)
                self.assertIn(right, sources)

    def test_sides_becomes_sicles_in_exactly_the_verses_drbo_reads_sicles(self):
        self.assertEqual((24, 37), (len(SICLES_FIXES), sum(SICLES_FIXES.values())))
        pinned = {key: sum(n for wrong, right, n in fixes if (wrong, right) == ("sides", "sicles"))
                  for key, fixes in build_genesis_pack.NUMBERS_DOUAY_FIXES.items()}
        self.assertEqual(SICLES_FIXES, pinned)
        word = lambda w, t: len(re.findall(rf"\b{w}\b", t))
        for key, n in SICLES_FIXES.items():
            shipped = VERSES[key]["english"]["text"]
            self.assertEqual(0, word("sides", shipped), key)
            self.assertGreaterEqual(word("sicles", shipped), n, key)
        left = {key for key, v in VERSES.items() if word("sides", v["english"]["text"])}
        self.assertEqual(SIDES_THE_REAL_WORD, left)
        self.assertEqual([1, 1, 1], [word("sides", VERSES[k]["english"]["text"]) for k in sorted(left)])
        raw = {key: word("sides", text) for key, text in DOUAY.items() if word("sides", text)}
        self.assertEqual((28, 42), (len(raw), sum(raw.values())))
        self.assertIn((7, 16), raw)
        self.assertEqual(0, word("sides", VERSES[(7, 13)]["english"]["text"]))
        shipped = {k if k == (3, 47) else (7, 31) if k == (7, 6) else (7, k[1] - 3): n
                   for k, n in raw.items() if k not in SIDES_THE_REAL_WORD and k != (7, 16)}
        self.assertEqual(SICLES_FIXES, shipped)
        sources = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
        self.assertIn(f"{sum(SICLES_FIXES.values())} occurrences in {len(SICLES_FIXES)} verses", sources)
        for chapter in ("04003", "04007", "04008", "04022", "04033"):
            self.assertIn(f"https://www.drbo.org/chapter/{chapter}.htm", sources)

    def test_the_build_refuses_a_sicles_fix_whose_count_is_off(self):
        wrong = {**build_genesis_pack.NUMBERS_DOUAY_FIXES, (3, 47): (("sides", "sicles", 2),)}
        with mock.patch.object(build_genesis_pack, "NUMBERS_DOUAY_FIXES", wrong), self.assertRaises(AssertionError):
            build_genesis_pack.numbers_english(3, 47, DOUAY)
        besides = {**DOUAY, (3, 47): "and besides the sides of it"}
        with mock.patch.object(build_genesis_pack, "NUMBERS_DOUAY_FIXES", {(3, 47): (("sides", "sicles", 1),)}):
            self.assertEqual("and besides the sicles of it", build_genesis_pack.numbers_english(3, 47, besides)[0])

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
            self.assertEqual("leprous person" if ref == ("Num.5.2", 8) else row["proposedPrimary"], gloss["primary"], ref)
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

    def test_an_exodus_per_verse_amendment_id_is_never_reused(self):
        amendment = {"id": "curated:exo_aquae_m10a", "primary": "waters", "note": "aqua declined.", "source": "curated Biblical Latin (Genesis POC)"}
        reuse = lambda older: build_genesis_pack.numbers_row_id("curated:aquae_waters", older, "waters", None, {older: dict(amendment)}, set())
        self.assertEqual("curated:aquae_waters", reuse("curated:exo_aquae_m10a"))
        self.assertEqual("curated:exo_aquae", reuse("curated:exo_aquae"))
        refs = [(v["id"], i) for v in NUMBERS["verses"] for i, w in enumerate(v["words"]) if w["glossId"] == "curated:aquae_waters"]
        self.assertEqual([("Num.5.19", 21), ("Num.5.22", 1), ("Num.5.27", 13), ("Num.20.11", 10), ("Num.21.5", 19), ("Num.27.14", 19)], refs)
        self.assertEqual(build_genesis_pack.NUMBERS_SOURCE, GLOSSES["curated:aquae_waters"]["source"])
        self.assertNotIn("curated:exo_aquae_m10a", {w["glossId"] for w in words(NUMBERS)})
        sources = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
        self.assertIn("curated:exo_*_mN", sources)
        self.assertIn("curated:exo_aquae_m10a", sources)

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
        self.assertEqual((1397, 3480, 14426), (report["scribaRowsOnEarlierIds"], report["newGlossEntries"], len(GLOSSES)))

    def test_the_campestribus_patch_describes_how_the_build_applies_it(self):
        patch = json.loads(build_genesis_pack.NUMBERS_CAMPESTRIBUS_PATCH.read_text(encoding="utf-8"))
        self.assertNotIn("NOT applied", patch["status"])
        effect = patch["effect"]
        rows = build_genesis_pack.numbers_rows()
        self.assertEqual(
            (build_genesis_pack.NUMBERS_SCRIBA_ROWS, len(rows), 19411, 19410),
            (effect["rowsBefore"], effect["rowsAfter"], effect["tokensBefore"], effect["tokensAfter"]),
        )

    def test_a_scriba_file_that_already_carries_the_patch_stops_the_build(self):
        data = json.loads(build_genesis_pack.NUMBERS_SCRIBA_FINAL.read_text(encoding="utf-8"))
        patched = {**data, "rows": build_genesis_pack.numbers_rows()}
        with tempfile.TemporaryDirectory() as tmp:
            edited = Path(tmp) / "final.json"
            edited.write_text(json.dumps(patched), encoding="utf-8")
            with mock.patch.object(build_genesis_pack, "NUMBERS_SCRIBA_FINAL", edited), self.assertRaises(AssertionError):
                build_genesis_pack.numbers_rows()
        sources = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
        self.assertIn("A file that already carries the patch has 4,877 rows, so the build stops at the row-count pin", sources)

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
        self.assertEqual({("Num.5.2", "leprosum"): "leprous person", ("Num.12.10", "lepra"): "leprosy", ("Num.12.12", "lepra"): "leprosy"}, found)
        for gid in {w["glossId"] for w in words(NUMBERS)}:
            g = GLOSSES[gid]
            text = " ".join(filter(None, [g["primary"], g.get("note"), *g["senses"], g.get("definition")]))
            self.assertIsNone(re.search(r"(?i)\(tsara'at\)|person with leprosy|skin disease", text), gid)

    def test_num_5_2_leprosum_reads_leprous_person_on_an_id_only_numbers_uses(self):
        token = VERSES[(5, 2)]["words"][8]
        self.assertEqual("leprosum", token["la"])
        gloss = GLOSSES[token["glossId"]]
        self.assertEqual(("curated:leprosum", "leprous person", ["leprous person"]), (token["glossId"], gloss["primary"], gloss["senses"]))
        self.assertEqual(build_genesis_pack.NUMBERS_SOURCE, gloss["source"])
        self.assertEqual(["Num.5.2"], [v["id"] for v in NUMBERS["verses"] for w in v["words"] if w["glossId"] == "curated:leprosum"])
        for book in (GENESIS, EXODUS, LEVITICUS):
            self.assertNotIn("curated:leprosum", {w["glossId"] for w in words(book)})
        self.assertIn('"leprous person"', (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8"))
        self.assertEqual({"curated:leprosum": ("leprous (one)", "leprous person")}, build_genesis_pack.NUMBERS_GLOSS_FIXES)

    def test_the_gloss_fix_refuses_a_row_that_no_longer_reads_as_expected(self):
        data = json.loads(build_genesis_pack.NUMBERS_SCRIBA_FINAL.read_text(encoding="utf-8"))
        next(r for r in data["rows"] if r["glossKey"] == "curated:leprosum")["proposedPrimary"] = "leprous"
        with tempfile.TemporaryDirectory() as tmp:
            edited = Path(tmp) / "final.json"
            edited.write_text(json.dumps(data), encoding="utf-8")
            with mock.patch.object(build_genesis_pack, "NUMBERS_SCRIBA_FINAL", edited), self.assertRaises(AssertionError):
                build_genesis_pack.numbers_scriba_glosses({})

    def test_the_hebrew_check_exclusion_covers_16_reuse_map_ids_and_4_colliding_keys(self):
        bound = {gid for gid, g in GLOSSES.items() if g["source"] in build_genesis_pack.VERSE_BOUND_SOURCES}
        self.assertEqual(964, len(bound))
        with build_genesis_pack.NUMBERS_KEY_REUSE.open(encoding="utf-8", newline="") as f:
            older = {r["new glossKey"]: r["older id"] for r in csv.DictReader(f) if r["same wording"] == "True"}
        rows = build_genesis_pack.numbers_rows()
        count = lambda picked: (len({r["glossKey"] for r in picked}), sum(len(r["tokenRefs"].split()) for r in picked))
        by_reuse_map = [r for r in rows if older.get(r["glossKey"]) in bound]
        by_key = [r for r in rows if r["glossKey"] in bound]
        self.assertEqual((16, 404), count(by_reuse_map))
        self.assertEqual((4, 5), count(by_key))
        self.assertEqual((20, 409), count(by_reuse_map + by_key))
        sources = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
        self.assertIn("16 such ids, carried by 404 Numbers tokens, and 4 more Scriba keys, carried by 5 tokens", sources)
        self.assertIn("20 ids and 409 tokens", sources)
        shipped = {w["glossId"] for w in words(NUMBERS)}
        self.assertEqual(set(), shipped & bound)
        self.assertEqual(set(), {older[r["glossKey"]] for r in by_reuse_map} & shipped)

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
