import gzip
import json
import unittest
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "app" / "src" / "main" / "assets" / "data"


def load(rel: str):
    return json.loads(gzip.decompress((DATA / rel).read_bytes()))


GLOSSES = load("glosses.json.gz")
GENESIS = load("books/Gen.json.gz")
EXODUS = load("books/Exo.json.gz")


def words(pack):
    return [(verse["id"], word) for verse in pack["verses"] for word in verse["words"]]


def genesis_senses() -> dict[str, set[str]]:
    senses = defaultdict(set)
    for _, word in words(GENESIS):
        senses[word["lemmaId"]].add(word["glossId"])
    return senses


class ExodusPackTest(unittest.TestCase):
    def test_stub_and_reuse_counts_are_pinned_until_scriba_rows_land(self):
        exodus = words(EXODUS)
        stubs = [w for _, w in exodus if w["glossId"].startswith("stub:")]
        self.assertEqual((1211, 20208), (len(EXODUS["verses"]), len(exodus)))
        self.assertEqual(5489, len(stubs))
        self.assertEqual(2908, len({w["glossId"] for w in stubs}))
        self.assertEqual(1765, len({w["lemmaId"] for _, w in exodus if not w["glossId"].startswith("stub:")}))

    def test_a_reviewed_gloss_is_used_only_where_genesis_ships_that_one_sense(self):
        senses = genesis_senses()
        wrong = [(vid, w["la"], w["glossId"]) for vid, w in words(EXODUS)
                 if not w["glossId"].startswith("stub:") and senses.get(w["lemmaId"]) != {w["glossId"]}]
        self.assertEqual([], wrong)

    def test_forms_with_several_genesis_senses_wait_for_review(self):
        exodus = {w["lemmaId"]: w["glossId"] for _, w in words(EXODUS)}
        for form in ("facies", "pro", "os", "hic", "tribus", "duxit", "recesserunt", "vis"):
            self.assertEqual(f"stub:{form}", exodus[form], form)

    def test_stub_glosses_say_pending_review_and_carry_no_sense(self):
        stubs = {gid: g for gid, g in GLOSSES.items() if gid.startswith("stub:")}
        self.assertEqual(2908, len(stubs))
        for gid, gloss in stubs.items():
            self.assertEqual(("[pending review]", [], "stub", None), (gloss["primary"], gloss["senses"], gloss["source"], gloss["definition"]), gid)

    def test_every_gloss_id_resolves(self):
        missing = {w["glossId"] for _, w in words(GENESIS) + words(EXODUS)} - set(GLOSSES)
        self.assertEqual(set(), missing)

    def test_english_follows_vulgate_numbering(self):
        verses = {v["id"]: v for v in EXODUS["verses"]}
        self.assertEqual("[English underlay missing — check versification]", verses["Exo.9.21"]["english"]["text"])
        self.assertTrue(verses["Exo.9.22"]["english"]["text"].startswith("And the Lord said to Moses: Stretch forth thy hand towards heaven"))
        self.assertTrue(verses["Exo.9.23"]["english"]["text"].startswith("And Moses stretched forth his rod towards heaven"))
        self.assertTrue(verses["Exo.28.43"]["english"]["text"].startswith("And Aaron and his sons shall use them"))
        self.assertEqual("Thou shalt not kill.", verses["Exo.20.13"]["english"]["text"])
        self.assertFalse([vid for vid, v in verses.items() if "dummy" in v["english"]["text"].lower()])


if __name__ == "__main__":
    unittest.main()
