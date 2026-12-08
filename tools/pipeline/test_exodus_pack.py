import gzip
import json
import sys
import unittest
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "pipeline"))
DATA = ROOT / "app" / "src" / "main" / "assets" / "data"


def load(rel: str):
    return json.loads(gzip.decompress((DATA / rel).read_bytes()))


GLOSSES = load("glosses.json.gz")
GENESIS = load("books/Gen.json.gz")
EXODUS = load("books/Exo.json.gz")


WAVE1 = json.loads((ROOT / "tools" / "pipeline" / "data" / "scriba_exodus_wave1_proposals.json").read_text(encoding="utf-8"))


def _form(surface: str) -> str:
    import build_genesis_pack
    return build_genesis_pack.lemma_key(surface.split("|")[0])


WAVE1_REFS = {(_form(r["surface"]), ref): r for r in WAVE1 for ref in r["allRefs"].split()}


def words(pack):
    return [(verse["id"], word) for verse in pack["verses"] for word in verse["words"]]


def genesis_senses() -> dict[str, set[str]]:
    senses = defaultdict(set)
    for _, word in words(GENESIS):
        senses[word["lemmaId"]].add(word["glossId"])
    return senses


class ExodusPackTest(unittest.TestCase):
    def test_stub_reuse_and_scriba_counts_are_pinned_until_more_rows_land(self):
        exodus = words(EXODUS)
        stubs = [w for _, w in exodus if w["glossId"].startswith("stub:")]
        self.assertEqual((1211, 20208), (len(EXODUS["verses"]), len(exodus)))
        self.assertEqual(4576, len(stubs))
        self.assertEqual(2392, len({w["glossId"] for w in stubs}))
        self.assertEqual(1142, sum(1 for vid, w in exodus if (w["lemmaId"], vid.removeprefix("Exo.")) in WAVE1_REFS))
        self.assertEqual(753, len({w["lemmaId"] for vid, w in exodus if (w["lemmaId"], vid.removeprefix("Exo.")) in WAVE1_REFS}))

    def test_no_stub_is_left_in_the_chapters_wave_one_covers(self):
        left = [(vid, w["la"]) for vid, w in words(EXODUS) if int(vid.split(".")[1]) <= 10 and w["glossId"].startswith("stub:")]
        self.assertEqual([], left)

    def test_every_wave_one_row_is_applied_at_its_refs(self):
        for row in WAVE1:
            first = {w["la"].lower() for vid, w in words(EXODUS) if vid == row["firstRef"]}
            surface = row["surface"].split("|")[0].lower()
            self.assertIn(surface, first, row["glossKey"])
        verses = {v["id"]: v for v in EXODUS["verses"]}
        for (form, ref), row in WAVE1_REFS.items():
            hit = [w for w in verses[f"Exo.{ref}"]["words"] if w["lemmaId"] == form]
            self.assertTrue(hit, (form, ref))
            for w in hit:
                self.assertEqual(row["proposedPrimary"], GLOSSES[w["glossId"]]["primary"], (form, ref))
                expect = "Probable sense." if row["confidence"] == "probable" else "Gloss ≠ verse translation."
                self.assertEqual(expect, GLOSSES[w["glossId"]]["note"], (form, ref))

    def test_wave_one_has_six_probable_rows(self):
        self.assertEqual(757, len(WAVE1))
        self.assertEqual(6, sum(r["confidence"] == "probable" for r in WAVE1))

    def test_vis_means_you_want_in_chapters_one_to_ten(self):
        verses = {v["id"]: v for v in EXODUS["verses"]}
        for ref in ("2.7", "2.14", "9.17", "10.3", "10.4"):
            vis = [w for w in verses[f"Exo.{ref}"]["words"] if w["lemmaId"] == "vis"]
            self.assertTrue(vis and all(GLOSSES[w["glossId"]]["senses"][0] == "you want" for w in vis), ref)

    def test_sephora_is_two_people(self):
        verses = {v["id"]: v for v in EXODUS["verses"]}
        gloss = lambda ref, form: GLOSSES[next(w for w in verses[f"Exo.{ref}"]["words"] if w["lemmaId"] == form)["glossId"]]["primary"]
        self.assertIn("midwife", gloss("1.15", "sephora"))
        self.assertIn("wife of Moses", gloss("4.25", "sephora"))
        self.assertIn("wife of Moses", gloss("2.21", "sephoram"))

    def test_a_reviewed_gloss_outside_wave_one_is_used_only_where_genesis_ships_that_one_sense(self):
        senses = genesis_senses()
        wrong = [(vid, w["la"], w["glossId"]) for vid, w in words(EXODUS)
                 if not w["glossId"].startswith("stub:") and (w["lemmaId"], vid.removeprefix("Exo.")) not in WAVE1_REFS
                 and senses.get(w["lemmaId"]) != {w["glossId"]}]
        self.assertEqual([], wrong)

    def test_forms_whose_genesis_gloss_is_wrong_are_stubs_outside_wave_one(self):
        wrong_forms = {r["surface"].split("|")[0].lower() for r in WAVE1 if "Genesis gloss also wrong" in r["note"]}
        self.assertEqual(61, len(wrong_forms))
        leaked = [(vid, w["la"]) for vid, w in words(EXODUS)
                  if w["lemmaId"] in wrong_forms and not w["glossId"].startswith("stub:") and (w["lemmaId"], vid.removeprefix("Exo.")) not in WAVE1_REFS]
        self.assertEqual([], leaked)

    def test_forms_with_several_genesis_senses_outside_wave_one_wait_for_review(self):
        for vid, w in words(EXODUS):
            if w["lemmaId"] in ("facies", "pro", "os", "hic", "tribus", "duxit", "recesserunt", "vis") and (w["lemmaId"], vid.removeprefix("Exo.")) not in WAVE1_REFS:
                self.assertTrue(w["glossId"].startswith("stub:"), (vid, w["la"]))

    def test_exodus_only_ids_never_take_a_genesis_id(self):
        genesis_ids = {w["glossId"] for _, w in words(GENESIS)}
        for gid in GLOSSES:
            if gid.startswith("curated:exo_"):
                self.assertNotIn(gid, genesis_ids)
        for gid, gloss in GLOSSES.items():
            if gid in genesis_ids:
                self.assertFalse(gloss["note"] and "Probable" in gloss["note"] and gid.startswith("curated:exo_"), gid)

    def test_stub_glosses_say_pending_review_and_carry_no_sense(self):
        stubs = {gid: g for gid, g in GLOSSES.items() if gid.startswith("stub:")}
        self.assertEqual(2392, len(stubs))
        for gid, gloss in stubs.items():
            self.assertEqual(("[pending review]", [], "stub", None), (gloss["primary"], gloss["senses"], gloss["source"], gloss["definition"]), gid)

    def test_every_gloss_id_resolves_and_none_is_unused(self):
        used = {w["glossId"] for _, w in words(GENESIS) + words(EXODUS)}
        self.assertEqual(set(), used - set(GLOSSES))
        self.assertEqual(set(), set(GLOSSES) - used)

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
