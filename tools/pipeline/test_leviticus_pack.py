import gzip
import json
import re
import sys
import unittest
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "pipeline"))
import build_genesis_pack
import user_notes

DATA = ROOT / "app" / "src" / "main" / "assets" / "data"


def load(rel: str):
    return json.loads(gzip.decompress((DATA / rel).read_bytes()))


GLOSSES = load("glosses.json.gz")
GENESIS = load("books/Gen.json.gz")
EXODUS = load("books/Exo.json.gz")
LEVITICUS = load("books/Lev.json.gz")
CATALOG = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))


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

    def test_token_and_stub_counts_are_pinned(self):
        tokens = words(LEVITICUS)
        stubs = [w for w in tokens if w["glossId"].startswith("stub:")]
        self.assertEqual(13809, len(tokens))
        self.assertEqual(4288, len(stubs))
        self.assertEqual(1752, len({w["glossId"] for w in stubs}))
        self.assertEqual(3227, len({w["lemmaId"] for w in tokens}))

    def test_a_form_reuses_only_the_one_form_wide_gloss_the_earlier_books_ship(self):
        earlier = defaultdict(set)
        for w in words(GENESIS) + words(EXODUS):
            earlier[w["lemmaId"]].add(w["glossId"])
        for w in words(LEVITICUS):
            if w["glossId"].startswith("stub:"):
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

    def test_forms_with_a_per_verse_or_split_gloss_stay_pending_review(self):
        stub_forms = {w["lemmaId"] for w in words(LEVITICUS) if w["glossId"].startswith("stub:")}
        for form in ("dominus", "domini", "domino", "tabernaculi", "tabernaculo", "pro", "cum"):
            self.assertIn(form, stub_forms)

    def test_stubs_are_leviticus_only_entries_with_the_pending_note(self):
        earlier_ids = {w["glossId"] for w in words(GENESIS) + words(EXODUS)}
        for gid in {w["glossId"] for w in words(LEVITICUS) if w["glossId"].startswith("stub:")}:
            self.assertNotIn(gid, earlier_ids)
            self.assertEqual("[pending review]", GLOSSES[gid]["primary"])
            self.assertEqual("Leviticus form awaiting a reviewed gloss.", GLOSSES[gid]["note"])

    def test_catalog_lists_leviticus_and_earlier_books_keep_their_version(self):
        lev = CATALOG["books"][2]
        self.assertEqual(("Lev", "Leviticus", 2, 27, 858), (lev["osis"], lev["title"], lev["order"], lev["chapters"], lev["verses"]))
        self.assertEqual("data/books/Lev.json.gz", lev["assetGz"])
        self.assertEqual(build_genesis_pack.PACK_VERSION, CATALOG["version"])
        self.assertEqual(build_genesis_pack.PACK_VERSION, LEVITICUS["meta"]["version"])
        self.assertEqual("0.1.21-poc", GENESIS["meta"]["version"])
        self.assertEqual("0.1.21-poc", EXODUS["meta"]["version"])
        report = json.loads((ROOT / "reports" / "pack_leviticus.json").read_text(encoding="utf-8"))
        self.assertEqual((858, 13809, 4288), (report["verses"], report["tokens"], report["glossStubTokens"]))


if __name__ == "__main__":
    unittest.main()
