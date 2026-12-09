import gzip
import json
import subprocess
import unittest
from collections import Counter
from pathlib import Path

import genesis_recheck

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "app" / "src" / "main" / "assets" / "data"
AUTO_SOURCE = "Whitaker WORDS (DICTLINE.GEN)"
BASELINE = "30aa476"
FINAL_ROWS = 945


def load(path: Path):
    with gzip.open(path) as f:
        return json.load(f)


def baseline(path: str):
    return json.loads(gzip.decompress(subprocess.run(
        ["git", "show", f"{BASELINE}:{path}"], cwd=ROOT, check=True, capture_output=True
    ).stdout))


def pairs(book, glosses, automatic_only):
    return {
        (w["lemmaId"], w["glossId"])
        for v in book["verses"]
        for w in v["words"]
        if not automatic_only or glosses[w["glossId"]]["source"] == AUTO_SOURCE
    }


class GenesisRecheckCoverageTest(unittest.TestCase):
    """Every Genesis gloss must be one Scriba checked: a fix row, a split row, or a confirmed row."""

    @classmethod
    def setUpClass(cls):
        cls.glosses = load(ASSETS / "glosses.json.gz")
        cls.book = load(ASSETS / "books" / "Gen.json.gz")
        cls.fixes = genesis_recheck.rows()
        cls.confirmed = {(r["formKey"], r["glossKey"]) for r in genesis_recheck.confirmed()}
        cls.form_fix, cls.token_fix, _ = genesis_recheck.plan(cls.fixes)
        cls.refs = genesis_recheck.occurrence_refs(cls.book["verses"])

    def confirmed_superseded_by_amends(self):
        """Confirmed automatic pairs that an amend row in the fix file later replaced."""
        amends = self.fixes[FINAL_ROWS:]
        ff, tf, _ = genesis_recheck.plan(amends)
        superseded = set()
        base_book = baseline("app/src/main/assets/data/books/Gen.json.gz")
        refs = genesis_recheck.occurrence_refs(base_book["verses"])
        for verse in base_book["verses"]:
            for i, word in enumerate(verse["words"]):
                pair = (word["lemmaId"], word["glossId"])
                if pair in self.confirmed and genesis_recheck.expected_gloss(ff, tf, word["lemmaId"], refs[(verse["id"], i)]):
                    superseded.add(pair)
        return superseded

    def baseline_automatic(self):
        return pairs(
            baseline("app/src/main/assets/data/books/Gen.json.gz"),
            baseline("app/src/main/assets/data/glosses.json.gz"),
            True,
        )

    def token_expectations(self):
        for verse in self.book["verses"]:
            for i, word in enumerate(verse["words"]):
                key = word["lemmaId"]
                yield verse, word, genesis_recheck.expected_gloss(
                    self.form_fix, self.token_fix, key, self.refs[(verse["id"], i)]
                )

    def test_every_fix_or_split_token_ships_scribas_gloss(self):
        wrong = [
            (v["id"], w["la"], w["glossId"], expected)
            for v, w, expected in self.token_expectations()
            if expected is not None and w["glossId"] != expected
        ]
        self.assertEqual([], wrong[:10])

    def test_scriba_primary_text_ships_unchanged(self):
        latest = {r["glossKey"]: r for r in self.fixes}
        wrong = [
            key for key, r in latest.items()
            if key in self.glosses and self.glosses[key]["primary"] != r["proposedPrimary"]
        ]
        self.assertEqual([], wrong)

    def test_no_unchecked_automatic_gloss_ships(self):
        shipped_auto = pairs(self.book, self.glosses, True)
        reviewed_split_ids = {r["glossKey"] for r in self.fixes if r["section"] == "gen_sense_split"}
        unchecked = {p for p in shipped_auto - self.confirmed if p[1] not in reviewed_split_ids}
        self.assertEqual(set(), unchecked, "automatic gloss that Scriba neither confirmed nor fixed")
        amended = self.confirmed_superseded_by_amends()
        self.assertEqual(set(), (self.confirmed - shipped_auto) - amended, "confirmed pair no longer ships as automatic")
        self.assertEqual(amended, self.confirmed - shipped_auto, "amended confirmed pair still ships as automatic")

    def test_baseline_automatic_glosses_are_all_accounted_for(self):
        before = self.baseline_automatic()
        fixed_or_split = set()
        base_book = baseline("app/src/main/assets/data/books/Gen.json.gz")
        base_glosses = baseline("app/src/main/assets/data/glosses.json.gz")
        refs = genesis_recheck.occurrence_refs(base_book["verses"])
        for verse in base_book["verses"]:
            for i, word in enumerate(verse["words"]):
                pair = (word["lemmaId"], word["glossId"])
                if pair not in before:
                    continue
                if genesis_recheck.expected_gloss(self.form_fix, self.token_fix, word["lemmaId"], refs[(verse["id"], i)]):
                    fixed_or_split.add(pair)
        self.assertEqual(set(), before - self.confirmed - fixed_or_split, "baseline automatic gloss with no Scriba verdict")
        standing_confirmed = self.confirmed - fixed_or_split
        self.assertEqual(self.confirmed_superseded_by_amends(), self.confirmed & fixed_or_split)
        self.assertEqual(len(before), len(standing_confirmed) + len(fixed_or_split))
        self.assertEqual((2653, 1757, 896), (len(before), len(standing_confirmed), len(fixed_or_split)))

    def test_fix_file_row_counts(self):
        final, amends = self.fixes[:FINAL_ROWS], self.fixes[FINAL_ROWS:]
        self.assertEqual({"gen_auto_fix": 858, "gen_sense_split": 71, "gen_curated_fix": 16}, dict(Counter(r["section"] for r in final)))
        self.assertEqual({"gen_auto_fix": 10, "gen_sense_split": 10}, dict(Counter(r["section"] for r in amends)))
        self.assertEqual((945, 20, 965), (len(final), len(amends), len(self.fixes)))
        self.assertEqual(9, sum(r["confidence"] == "probable" for r in self.fixes))

    def test_no_gloss_key_has_two_rows(self):
        repeated = [k for k, n in Counter(r["glossKey"] for r in self.fixes).items() if n > 1]
        self.assertEqual([], repeated)

    def test_the_eo_amend_is_the_only_eo_row_and_ships_on_all_53_tokens(self):
        eo = [r for r in self.fixes if r["glossKey"] == "curated:eo"]
        self.assertEqual(["it / him (abl.)"], [r["proposedPrimary"] for r in eo])
        self.assertEqual(53, sum(w["glossId"] == "curated:eo" for v in self.book["verses"] for w in v["words"]))

    def test_plan_rejects_a_repeated_gloss_key(self):
        row = next(r for r in self.fixes if r["glossKey"] == "curated:eo")
        with self.assertRaisesRegex(AssertionError, "two rows for curated:eo"):
            genesis_recheck.plan([row, row])

    def test_plan_rejects_two_senses_for_one_token_unless_one_refines_the_other(self):
        by_key = {r["glossKey"]: r for r in self.fixes}
        rival = dict(by_key["curated:quod_since"], glossKey="curated:quod_rival")
        with self.assertRaisesRegex(AssertionError, "two senses for"):
            genesis_recheck.plan([by_key["curated:quod_since"], rival])
        with self.assertRaisesRegex(AssertionError, "two senses for"):
            genesis_recheck.plan([by_key["curated:quod_since"], by_key["curated:quod"]])
        genesis_recheck.plan([by_key["curated:quod"], by_key["curated:quod_since"]])

    def test_probable_glosses_shipped(self):
        used = {w["glossId"] for v in self.book["verses"] for w in v["words"]}
        probable = {k for k, g in self.glosses.items() if k in used and g.get("note", "").startswith("Probable")}
        self.assertEqual(11, len(probable))
        fixed_probable = {
            r["glossKey"] for r in self.fixes
            if r["confidence"] == "probable" and r["glossKey"] in used
        } - genesis_recheck.PROBABLE_CLEARED
        self.assertEqual(6, len(fixed_probable))
        self.assertLessEqual(fixed_probable, probable)

    def test_the_six_mixed_verses_ship_per_token_senses(self):
        by_id = {v["id"]: v for v in self.book["verses"]}
        expected = {
            ("Gen.12.4", "cum"): ["curated:cum_with", "curated:cum_when"],
            ("Gen.33.7", "cum"): ["curated:cum_with", "curated:cum_when"],
            ("Gen.34.2", "cum"): ["curated:cum_when", "curated:cum_with"],
            ("Gen.37.2", "cum"): ["curated:cum_when", "curated:cum_with", "curated:cum_with"],
            ("Gen.19.9", "ut"): ["curated:ut_as", "curated:ut_that", "curated:ut_that"],
            ("Gen.42.20", "ut"): ["curated:ut_that", "curated:ut_as"],
        }
        for (vid, form), senses in expected.items():
            got = [w["glossId"] for w in by_id[vid]["words"] if w["lemmaId"] == form]
            self.assertEqual(senses, got, f"{vid} {form}")

    def test_verses_with_two_senses_of_one_form_are_split_by_token(self):
        senses = {}
        for (form, ref), gid in self.token_fix.items():
            senses.setdefault((form, ref.split("#")[0]), set()).add(gid)
        mixed = {k for k, v in senses.items() if len(v) > 1}
        by_id = {f"{v['chapter']}.{v['verse']}": v for v in self.book["verses"]}
        for form, ref in mixed:
            verse = by_id[ref]
            got = {
                w["glossId"] for i, w in enumerate(verse["words"])
                if w["lemmaId"] == form
            }
            self.assertGreater(len(got), 1, f"{ref} {form} ships one sense")


if __name__ == "__main__":
    unittest.main()
