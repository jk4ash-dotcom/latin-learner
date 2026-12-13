import gzip
import json
import re
import sys
import tempfile
import unittest
from unittest import mock
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "pipeline"))
import build_genesis_pack
import scriba_v0119
import user_notes

DATA = ROOT / "app" / "src" / "main" / "assets" / "data"


def load(rel: str):
    return json.loads(gzip.decompress((DATA / rel).read_bytes()))


GLOSSES = load("glosses.json.gz")
GENESIS = load("books/Gen.json.gz")
EXODUS = load("books/Exo.json.gz")
LEVITICUS = load("books/Lev.json.gz")
CATALOG = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))


def scriba_rows():
    return json.loads(build_genesis_pack.LEVITICUS_SCRIBA_FINAL.read_text(encoding="utf-8"))["rows"]


def scriba_tokens():
    tokens = {}
    for row in scriba_rows():
        for ref in row["tokenRefs"].split():
            verse, index = ref.split("#")
            tokens[(f"Lev.{verse}", int(index))] = row
    return tokens


def words(book):
    return [w for verse in book["verses"] for w in verse["words"]]


class LeviticusPackTest(unittest.TestCase):
    def test_every_verse_carries_the_pinned_latin_and_douay_text(self):
        lat = build_genesis_pack.parse_vulgate(build_genesis_pack.VULGATE_LEVITICUS, "LEV")
        eng = build_genesis_pack.parse_douay(build_genesis_pack.DOUAY_LEVITICUS)
        self.assertEqual(858, len(LEVITICUS["verses"]))
        self.assertEqual(27, len(LEVITICUS["chapters"]))
        for verse in LEVITICUS["verses"]:
            key = (verse["chapter"], verse["verse"])
            self.assertEqual(f"Lev.{key[0]}.{key[1]}", verse["id"])
            self.assertEqual(lat[key], verse["latin"])
            self.assertEqual(eng[key], verse["english"]["text"])
            self.assertEqual(build_genesis_pack.tokenize_latin(lat[key]), [w["la"] for w in verse["words"]])
        self.assertEqual([], LEVITICUS["meta"]["gaps"])

    def test_every_token_ships_a_reviewed_gloss(self):
        tokens = words(LEVITICUS)
        self.assertEqual(13809, len(tokens))
        self.assertEqual(3227, len({w["lemmaId"] for w in tokens}))
        self.assertEqual([], [w["la"] for w in tokens if w["glossId"].startswith("stub:")])
        self.assertEqual([], [gid for gid in GLOSSES if gid.startswith("stub:") or GLOSSES[gid]["primary"] == "[pending review]"])

    def test_a_token_without_a_scriba_row_reuses_the_one_form_wide_gloss_the_earlier_books_ship(self):
        earlier = defaultdict(set)
        for w in words(GENESIS) + words(EXODUS):
            earlier[w["lemmaId"]].add(w["glossId"])
        reviewed = scriba_tokens()
        for verse in LEVITICUS["verses"]:
            for index, w in enumerate(verse["words"]):
                if (verse["id"], index) in reviewed:
                    continue
                self.assertEqual({w["glossId"]}, earlier[w["lemmaId"]], w["la"])
                gloss = GLOSSES[w["glossId"]]
                self.assertNotEqual(user_notes.HEBREW_CHECK_SOURCE, gloss["source"], w["glossId"])
                self.assertIsNone(re.match(r"^curated:exo_.+_m\d+[a-z]?$", w["glossId"]), w["glossId"])

    def test_a_genesis_only_gloss_is_reused_only_when_it_is_the_pipeline_pick_or_a_final_fix(self):
        whitaker = build_genesis_pack.load_whitaker_index(build_genesis_pack.DICTLINE)
        key, vid = "pater", "Lev.1.1"
        pick = build_genesis_pack.resolve_gloss(key, whitaker, {})
        other = "curated:synthetic_other"
        ids = {pick: {"source": "curated"}, other: {"source": "curated"}}

        def gloss(only, exodus=frozenset(), final=frozenset()):
            return build_genesis_pack.leviticus_gloss(vid, key, whitaker, {key: {only}}, exodus, final, ids)

        self.assertEqual((pick, "reused"), gloss(pick))
        self.assertEqual((f"stub:{key}", "stub"), gloss(other))
        self.assertEqual((other, "reused"), gloss(other, final=frozenset({other})))
        self.assertEqual((other, "reused"), gloss(other, exodus=frozenset({other})))

    def test_every_scriba_token_ships_her_text_verbatim(self):
        lepra = build_genesis_pack.lepra_people_primaries()
        by_ref = {(v["id"], i): w for v in LEVITICUS["verses"] for i, w in enumerate(v["words"])}
        tokens = scriba_tokens()
        self.assertEqual(4620, len(tokens))
        on_earlier_ids = 0
        for ref, row in tokens.items():
            w = by_ref[ref]
            gloss = GLOSSES[w["glossId"]]
            self.assertIn(w["la"], row["surfaceForms"], ref)
            self.assertEqual(lepra.get(row["glossKey"], row["proposedPrimary"]), gloss["primary"], ref)
            if gloss["source"] in (build_genesis_pack.LEVITICUS_SOURCE, build_genesis_pack.LEVITICUS_HEBREW_SOURCE):
                held = row["glossKey"] in build_genesis_pack.LEVITICUS_NOTES_HELD
                self.assertEqual(scriba_v0119.NOTE if held or not row["note"] else row["note"], gloss["note"], ref)
                hebrew = row["hebrewCheck"] == "applied"
                self.assertEqual(hebrew, gloss["source"] == build_genesis_pack.LEVITICUS_HEBREW_SOURCE, ref)
            else:
                on_earlier_ids += 1
                self.assertIn(row["note"] or None, (None, gloss["note"]), ref)
        self.assertEqual(211, on_earlier_ids)

    def test_earlier_books_keep_their_gloss_entries(self):
        for w in words(GENESIS) + words(EXODUS):
            self.assertNotIn("Leviticus", GLOSSES[w["glossId"]]["source"], w["glossId"])

    def test_lepra_on_people_swaps_by_one_noun(self):
        rows = [r for r in scriba_rows() if r["swapGroup"] == "lepra_people"]
        keys = {r["glossKey"] for r in rows}
        refs = {(f"Lev.{ref.split('#')[0]}", int(ref.split("#")[1])) for r in rows for ref in r["tokenRefs"].split()}
        shipped = {(v["id"], i): w["glossId"] for v in LEVITICUS["verses"] for i, w in enumerate(v["words"])}
        self.assertEqual(29, len(refs))
        self.assertEqual(keys, {shipped[ref] for ref in refs})
        self.assertEqual(set(), {ref for ref, gid in shipped.items() if gid in keys} - refs)
        self.assertEqual({r["glossKey"]: r["proposedPrimary"] for r in rows}, build_genesis_pack.lepra_people_primaries())
        swapped = build_genesis_pack.lepra_people_primaries("leprosy")
        self.assertEqual(keys, set(swapped))
        self.assertTrue(all("leprosy" in p and "skin disease" not in p for p in swapped.values()))
        for key in keys:
            self.assertEqual(GLOSSES[key]["primary"], build_genesis_pack.lepra_people_primaries()[key])

    def test_one_noun_edit_in_the_swap_file_rewords_every_lepra_people_gloss(self):
        swap = json.loads(build_genesis_pack.LEVITICUS_LEPRA_PEOPLE.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as tmp:
            edited = Path(tmp) / "swap.json"
            edited.write_text(json.dumps({**swap, "noun": "leprosy"}), encoding="utf-8")
            with mock.patch.object(build_genesis_pack, "LEVITICUS_LEPRA_PEOPLE", edited):
                glosses = {}
                build_genesis_pack.leviticus_scriba_glosses(glosses)
        lepra = {gid: g["primary"] for gid, g in glosses.items() if gid.startswith("curated:lepra_people_") and "related" not in gid}
        self.assertEqual(set(swap["primary"]), set(lepra))
        self.assertTrue(all("leprosy" in p and "skin disease" not in p for p in lepra.values()), lepra)

    def test_every_book_declares_its_pack_version(self):
        self.assertEqual(list(build_genesis_pack.BOOK_VERSIONS), [b["osis"] for b in CATALOG["books"]])
        self.assertEqual(
            {"Gen": "0.1.21-poc", "Exo": "0.1.21-poc", "Lev": build_genesis_pack.PACK_VERSION},
            build_genesis_pack.BOOK_VERSIONS,
        )
        for book in (GENESIS, EXODUS, LEVITICUS):
            self.assertEqual(build_genesis_pack.BOOK_VERSIONS[book["meta"]["book"]], book["meta"]["version"])

    def test_catalog_lists_leviticus(self):
        lev = CATALOG["books"][2]
        self.assertEqual(("Lev", "Leviticus", 2, 27, 858), (lev["osis"], lev["title"], lev["order"], lev["chapters"], lev["verses"]))
        self.assertEqual("data/books/Lev.json.gz", lev["assetGz"])
        self.assertEqual(build_genesis_pack.PACK_VERSION, CATALOG["version"])
        self.assertEqual(0, CATALOG["totals"]["glossStubs"])
        report = json.loads((ROOT / "reports" / "pack_leviticus.json").read_text(encoding="utf-8"))
        self.assertEqual((858, 13809, 4620, 0), (report["verses"], report["tokens"], report["scribaTokens"], report["glossStubTokens"]))


if __name__ == "__main__":
    unittest.main()
