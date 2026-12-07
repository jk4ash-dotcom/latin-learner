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
        rows = (
            scriba._rows(scriba.STUB_PROPOSALS) + scriba._rows(scriba.NEXT_BATCH)
            + scriba._rows(scriba.WAVE_C) + scriba._rows(scriba.FINAL_STUBS)
        )
        tagged = {r["glossKey"].removeprefix("stub:") for r in rows if r["confidence"] == "probable"}
        self.assertEqual({"motabilem", "visu", "vesceris", "quaeque", "dissimulante", "accingetur"}, tagged)
        marked = {k for k, g in scriba.KEY_GLOSSES.items() if "Probable" in g["note"]}
        self.assertEqual(tagged, marked)

    def test_verse_overrides_win_over_key_overrides(self):
        self.assertEqual("this (one)", scriba.resolve("Gen.5.1", "hic")["primary"])
        self.assertEqual("here", scriba.resolve("Gen.16.13", "hic")["primary"])
        self.assertEqual("son-in-law", scriba.resolve("Gen.19.12", "generum")["primary"])
        self.assertEqual("son-in-law", scriba.resolve("Gen.30.36", "generum")["primary"])
        self.assertIsNone(scriba.resolve("Gen.30.35", "generum"))
        self.assertEqual("greater", scriba.resolve("Gen.4.13", "major")["primary"])

    def test_a2_every_major_form_is_greater_elder_except_the_verse_pinned_one(self):
        for key in ("major", "majore", "majorem", "majoris", "majores"):
            self.assertEqual("greater / elder", scriba.resolve("Gen.19.33", key)["primary"], key)

    def test_a3_a4_a5_a6_a8_use_scribas_text(self):
        self.assertEqual("about to say (will say)", scriba.KEY_GLOSSES["dicturi"]["primary"])
        self.assertEqual("about to say (would say)", scriba.KEY_GLOSSES["dicturus"]["primary"])
        self.assertEqual("Duma (proper name: Dumah)", scriba.KEY_GLOSSES["duma"]["primary"])
        self.assertEqual("(lest) he think", scriba.KEY_GLOSSES["putet"]["primary"])
        self.assertEqual("I will keep to", scriba.KEY_GLOSSES["tenebo"]["primary"])
        self.assertEqual("will be able", scriba.KEY_GLOSSES["poterit"]["primary"])
        self.assertEqual("we will be able / can we", scriba.KEY_GLOSSES["poterimus"]["primary"])
        self.assertEqual("measures", scriba.KEY_GLOSSES["sata"]["primary"])
        self.assertTrue(scriba.KEY_GLOSSES["sata"]["note"].startswith("(satum = seah)"))

    def test_every_round2_row_is_applied_by_key(self):
        rows = [r for r in scriba._rows(scriba.NEXT_BATCH) if r["section"] == "waveB_queue"] + scriba._rows(scriba.WAVE_C)
        self.assertEqual(554 + 366, len(rows))
        for row in rows:
            key = row["glossKey"].removeprefix("stub:")
            if key in scriba.PER_VERSE_KEYS:
                continue
            self.assertEqual(row["proposedPrimary"], scriba.KEY_GLOSSES[key]["primary"], key)

    def test_per_verse_notes_are_honoured(self):
        expected = {
            ("Gen.23.15", "valet"): "is worth", ("Gen.29.6", "valet"): "is well",
            ("Gen.31.29", "valet"): "is able (has power)", ("Gen.29.13", "duxit"): "led (him into his house)",
            ("Gen.25.1", "duxit"): "took (a wife)", ("Gen.26.34", "duxit"): "took (as wives)", ("Gen.14.8", "direxerunt"): "drew up (battle line)",
            ("Gen.18.16", "direxerunt"): "directed (eyes)", ("Gen.14.4", "recesserunt"): "withdrew (revolted)",
            ("Gen.37.17", "recesserunt"): "departed",
        }
        for (vid, key), primary in expected.items():
            self.assertEqual(primary, scriba.resolve(vid, key)["primary"], (vid, key))
        rows = {r["glossKey"].removeprefix("stub:"): r for r in scriba._rows(scriba.NEXT_BATCH)}
        for key in scriba.PER_VERSE_KEYS:
            for ref in rows[key]["allRefs"].split():
                self.assertIsNotNone(scriba.resolve(f"Gen.{ref}", key), (key, ref))

    def test_every_final_stub_row_is_applied_by_key(self):
        rows = scriba._rows(scriba.FINAL_STUBS)
        self.assertEqual(1232, len(rows))
        for row in rows:
            key = row["glossKey"].removeprefix("stub:")
            self.assertEqual(row["proposedPrimary"], scriba.KEY_GLOSSES[key]["primary"], key)

    def test_notes_do_not_cite_a_review_version(self):
        for gloss in scriba.KEY_GLOSSES.values():
            self.assertNotRegex(gloss["note"] + gloss["source"], r"v0\.1\.\d+")

    def test_display_overrides_are_exactly_the_decided_ones(self):
        self.assertEqual(
            {"scit": "sheet", "scito": "shee-to", "scitis": "shee-tis", "pascit": "pa-sheet"},
            scriba.PHONETIC_DISPLAY_OVERRIDES,
        )
        self.assertEqual("sheet", scriba.phonetic_override("Scit"))
        self.assertIsNone(scriba.phonetic_override("crescite"))

    def test_user_visible_text_does_not_name_the_reviewer(self):
        for gloss in [*scriba.KEY_GLOSSES.values(), *scriba.SENSE_GLOSSES.values()]:
            for field in ("source", "note", "primary", "definition"):
                self.assertNotIn("Scriba", gloss[field], gloss["id"])


if __name__ == "__main__":
    unittest.main()
