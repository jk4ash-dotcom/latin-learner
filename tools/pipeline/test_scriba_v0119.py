import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import build_genesis_pack as build
import scriba_v0119 as scriba


class EcclesiasticalPhoneticsTest(unittest.TestCase):
    def check(self, cases):
        for surface, expected in cases.items():
            self.assertEqual(expected, build.ecclesiastical_phonetic(surface)[0], surface)

    def test_ae_oe_digraph_is_a_front_vowel_for_c(self):
        self.check({
            "cælum": "chelum",
            "Cælum": "chelum",
            "cæli": "cheli",
            "arcæ": "arche",
            "cæde": "chede",
            "cœpit": "chepit",
            "cœtu": "chetu",
            "cœnacula": "chenakula",
        })

    def test_ae_oe_digraph_is_a_front_vowel_for_g(self):
        self.check({"caligæ": "kalije"})

    def test_hard_c_and_g_before_back_vowels_are_unchanged(self):
        self.check({"cum": "kum", "gloria": "gloria", "cor": "kor", "gens": "jens"})

    def test_sc_before_front_vowel_is_sh(self):
        self.check({
            "Crescite": "kreshite",
            "piscibus": "pishibus",
            "ascendebat": "ashendebat",
            "vesceris": "vesheris",
            "scilicet": "shilichet",
            "scientiæ": "shientsie",
        })

    def test_sc_before_back_vowel_or_consonant_is_unchanged(self):
        self.check({"scopulus": "skopulus", "scrutatus": "skrutatus", "escam": "eskam"})

    def test_xc_before_front_vowel_is_ksh(self):
        self.check({"excelsum": "ekshelsum", "sexcentorum": "sekshentorum"})

    def test_diaeresis_still_splits_the_digraph(self):
        self.check({"Noë": "noe", "Israël": "israel"})


class ScribaOverridesTest(unittest.TestCase):
    def test_all_89_gen1_3_stub_proposals_are_applied_by_key(self):
        rows = json.loads(scriba.STUB_PROPOSALS.read_text(encoding="utf-8"))
        self.assertEqual(89, len(rows))
        for row in rows:
            key = row["glossKey"].removeprefix("stub:")
            gloss = scriba.KEY_GLOSSES[key]
            self.assertEqual(row["proposedPrimary"], gloss["primary"], key)
            self.assertEqual(f"curated:{key}", gloss["id"])

    def test_probable_is_marked_exactly_where_scriba_tags_it(self):
        rows = json.loads(scriba.STUB_PROPOSALS.read_text(encoding="utf-8"))
        tagged = {r["glossKey"].removeprefix("stub:") for r in rows if r["confidence"] == "probable"}
        self.assertEqual({"motabilem", "visu", "vesceris"}, tagged)
        marked = {k for k, g in scriba.KEY_GLOSSES.items() if "Probable" in g["note"]}
        self.assertEqual(tagged | {"sata"}, marked)

    def test_verse_overrides_win_over_key_overrides(self):
        self.assertEqual("this (one)", scriba.resolve("Gen.5.1", "hic")["primary"])
        self.assertEqual("here", scriba.resolve("Gen.16.13", "hic")["primary"])
        self.assertEqual("son-in-law", scriba.resolve("Gen.19.12", "generum")["primary"])
        self.assertIsNone(scriba.resolve("Gen.30.36", "generum"))

    def test_scriba_text_that_is_left_open_is_not_applied(self):
        for key in ("saul", "messa", "dicturus", "dicturi"):
            self.assertNotIn(key, scriba.KEY_GLOSSES)
        for ref in ("Gen.19.33", "Gen.19.34", "Gen.19.37"):
            self.assertIsNone(scriba.resolve(ref, "major"))


if __name__ == "__main__":
    unittest.main()
