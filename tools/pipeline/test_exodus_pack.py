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


PIPE_DATA = ROOT / "tools" / "pipeline" / "data"
WAVE1 = json.loads((PIPE_DATA / "scriba_exodus_wave1_proposals.json").read_text(encoding="utf-8"))
WAVE2 = json.loads((PIPE_DATA / "scriba_exodus_wave2_proposals.json").read_text(encoding="utf-8"))
SOFER = json.loads((PIPE_DATA / "scriba_exodus_sofer_rows.json").read_text(encoding="utf-8"))
RECURRENCE = json.loads((PIPE_DATA / "scriba_exodus_wave2_w1_recurrence.json").read_text(encoding="utf-8"))
GENESIS_ERRORS = json.loads((PIPE_DATA / "scriba_exodus_wave2_genesis_errors.json").read_text(encoding="utf-8"))["items"]
SOFER_NOTES = {
    "occides": (
        "The Hebrew verb here (ratsach) means unlawful killing of a person, usually murder; Latin occido is broader "
        "(\"kill, slay\"). Numbers 35 also uses ratsach for accidental killing, so it means wrongful taking of human "
        "life, not every kind of killing."
    ),
    "exaltatio": (
        "The Hebrew name is YHWH Nissi, \"YHWH is my banner\": nes is a standard raised as a rallying point. "
        "The Latin \"exaltatio mea\" (my lifting-up) carries the \"raised up\" idea but not the sense of a banner."
    ),
}


def _form(surface: str) -> str:
    import build_genesis_pack
    return build_genesis_pack.lemma_key(surface.split("|")[0])


SOFER_REFS = {(_form(r["surface"]), ref) for r in SOFER for ref in r["allRefs"].split()}
WAVE1_REFS = {(_form(r["surface"]), ref): r for r in WAVE1 for ref in r["allRefs"].split()}
ROW_REFS = {
    (_form(r["surface"]), ref): r
    for r in WAVE1 + WAVE2 + SOFER
    for ref in r["allRefs"].split()
    if r["section"] == "exo_w2_sofer" or (_form(r["surface"]), ref) not in SOFER_REFS
}
FORM_FIXES = {_form(r["surface"]): r for r in WAVE1 if "Genesis gloss also wrong" in r["note"]}
RECURRENCE_REFS = {
    (_form(e["form"]), ref)
    for e in RECURRENCE for ref, v in e["exo11_20"].items() if v["verdict"] == "same_sense_as_wave1"
}
WRONG_FORMS = set(FORM_FIXES) | {_form(i["form"]) for i in GENESIS_ERRORS}


def chapter(vid: str) -> int:
    return int(vid.split(".")[1])


def covered_by_scriba(vid: str, form: str) -> bool:
    ref = vid.removeprefix("Exo.")
    return (form, ref) in ROW_REFS or (form, ref) in RECURRENCE_REFS or (form in FORM_FIXES and 11 <= chapter(vid) <= 20)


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
        stubs = [(vid, w) for vid, w in exodus if w["glossId"].startswith("stub:")]
        self.assertEqual((1211, 20208), (len(EXODUS["verses"]), len(exodus)))
        self.assertEqual(3506, len(stubs))
        self.assertEqual(1730, len({w["glossId"] for _, w in stubs}))
        self.assertEqual(44, sum(chapter(vid) <= 20 for vid, _ in stubs))
        self.assertEqual(2477, sum(covered_by_scriba(vid, w["lemmaId"]) for vid, w in exodus))
        self.assertEqual(1549, len({w["lemmaId"] for vid, w in exodus if covered_by_scriba(vid, w["lemmaId"])}))

    def test_chapters_one_to_twenty_hold_only_the_three_forms_wave_two_found_wrong_in_genesis(self):
        left = [(vid, w["la"].lower()) for vid, w in words(EXODUS) if chapter(vid) <= 20 and w["glossId"].startswith("stub:")]
        self.assertEqual({"ægypti", "omne", "turmas"}, {la for _, la in left})
        self.assertEqual([], [x for x in left if chapter(x[0]) > 10])
        self.assertEqual({"aegypti", "omne", "turmas"}, WRONG_FORMS & {_form(la) for _, la in left})

    def test_every_scriba_row_is_applied_at_its_refs(self):
        self.assertEqual((757, 803, 2), (len(WAVE1), len(WAVE2), len(SOFER)))
        verses = {v["id"]: v for v in EXODUS["verses"]}
        for (form, ref), row in ROW_REFS.items():
            hit = [w for w in verses[f"Exo.{ref}"]["words"] if w["lemmaId"] == form]
            self.assertTrue(hit, (form, ref))
            for w in hit:
                gloss = GLOSSES[w["glossId"]]
                self.assertEqual(row["proposedPrimary"], gloss["primary"], (form, ref))
                if row["section"] == "exo_w2_sofer":
                    expect = SOFER_NOTES[form]
                else:
                    expect = "Probable sense." if row["confidence"] == "probable" else "Gloss ≠ verse translation."
                self.assertEqual(expect, gloss["note"], (form, ref))

    def test_probable_rows_are_six_in_wave_one_and_nine_in_wave_two(self):
        self.assertEqual(6, sum(r["confidence"] == "probable" for r in WAVE1))
        self.assertEqual(9, sum(r["confidence"] == "probable" for r in WAVE2))
        self.assertEqual({"sure"}, {r["confidence"] for r in SOFER})

    def test_wave_one_forms_recur_with_their_wave_one_gloss_where_wave_two_says_so(self):
        verses = {v["id"]: v for v in EXODUS["verses"]}
        wave1_primary = {_form(r["surface"]): r["proposedPrimary"] for r in WAVE1 if r["glossKey"] in ("curated:signum", "curated:solitudinem")}
        for form, primary in wave1_primary.items():
            for vid, w in words(EXODUS):
                if w["lemmaId"] == form and 11 <= chapter(vid) <= 20:
                    self.assertEqual(primary, GLOSSES[w["glossId"]]["primary"], (vid, form))
        self.assertEqual("this (one)", GLOSSES[next(w for w in verses["Exo.16.16"]["words"] if w["lemmaId"] == "hic")["glossId"]]["primary"])
        self.assertEqual("bone", GLOSSES[next(w for w in verses["Exo.12.46"]["words"] if w["lemmaId"] == "os")["glossId"]]["primary"])
        self.assertEqual(7, sum(
            1 for e in RECURRENCE for v in e["exo11_20"].values() if v["verdict"] == "sense_split"))

    def test_the_seven_wave_one_forms_that_change_sense_are_split_per_verse(self):
        verses = {v["id"]: v for v in EXODUS["verses"]}
        expect = {
            ("exposuit", "19.7"): "set forth / laid out (to them)", ("judicem", "18.16"): "(that) I may judge",
            ("petram", "17.6"): "rock", ("pro", "14.29"): "as / like (for)", ("usquequo", "16.35"): "until",
            ("vicina", "13.17"): "near / neighboring", ("visitans", "20.5"): "visiting (with punishment)",
        }
        for (form, ref), primary in expect.items():
            ids = {w["glossId"] for w in verses[f"Exo.{ref}"]["words"] if w["lemmaId"] == form}
            self.assertEqual({primary}, {GLOSSES[i]["primary"] for i in ids}, (form, ref))
        wave_one_sense = {"exposuit": "put out / laid (him)", "judicem": "judge", "petram": "stone / flint", "usquequo": "how long?"}
        for form, primary in wave_one_sense.items():
            ids = {w["glossId"] for vid, w in words(EXODUS) if w["lemmaId"] == form and chapter(vid) <= 10}
            self.assertTrue(all(primary in GLOSSES[i]["primary"] for i in ids), form)

    def test_wave_two_traps(self):
        verses = {v["id"]: v for v in EXODUS["verses"]}
        gloss = lambda ref, form: GLOSSES[next(w for w in verses[f"Exo.{ref}"]["words"] if w["lemmaId"] == form)["glossId"]]["primary"]
        self.assertTrue(gloss("15.20", "maria").startswith("Miriam"))
        self.assertEqual("dew", gloss("16.13", "ros"))
        self.assertEqual("manna", gloss("16.31", "man"))
        self.assertEqual("manna", gloss("16.33", "man"))
        self.assertEqual("you sit", gloss("18.14", "sedes"))
        self.assertEqual("Ros (proper name: Rosh)", GLOSSES["curated:ros"]["primary"])
        self.assertEqual("seas", GLOSSES[next(w for _, w in words(GENESIS) if w["lemmaId"] == "maria")["glossId"]]["primary"].split(",")[0].split(" /")[0].lower().rstrip("."))

    def test_sofer_glosses_for_the_two_held_words(self):
        verses = {v["id"]: v for v in EXODUS["verses"]}
        token = lambda vid, form: next(w for w in verses[vid]["words"] if w["lemmaId"] == form)
        occides = GLOSSES[token("Exo.20.13", "occides")["glossId"]]
        self.assertEqual(("you shall murder", SOFER_NOTES["occides"]), (occides["primary"], occides["note"]))
        self.assertEqual("not, by no means, no", GLOSSES[token("Exo.20.13", "non")["glossId"]]["primary"])
        exaltatio = GLOSSES[token("Exo.17.15", "exaltatio")["glossId"]]
        self.assertEqual(("lifting-up, exaltation", SOFER_NOTES["exaltatio"]), (exaltatio["primary"], exaltatio["note"]))
        for gid in ("curated:exo_occides", "curated:exo_exaltatio"):
            self.assertFalse(any(w["glossId"] == gid for _, w in words(GENESIS)))
        self.assertEqual([], [vid for vid, w in words(EXODUS) if w["glossId"].startswith("stub:") and (w["lemmaId"], vid.removeprefix("Exo.")) in SOFER_REFS])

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
                 if not w["glossId"].startswith("stub:") and not covered_by_scriba(vid, w["lemmaId"])
                 and senses.get(w["lemmaId"]) != {w["glossId"]}]
        self.assertEqual([], wrong)

    def test_forms_whose_genesis_gloss_is_wrong_are_stubs_outside_scribas_rows(self):
        self.assertEqual(61, len(FORM_FIXES))
        self.assertEqual(53, len({_form(i["form"]) for i in GENESIS_ERRORS}))
        leaked = [(vid, w["la"]) for vid, w in words(EXODUS)
                  if w["lemmaId"] in WRONG_FORMS and not w["glossId"].startswith("stub:") and not covered_by_scriba(vid, w["lemmaId"])]
        self.assertEqual([], leaked)

    def test_forms_with_several_genesis_senses_outside_wave_one_wait_for_review(self):
        for vid, w in words(EXODUS):
            if w["lemmaId"] in ("facies", "pro", "os", "hic", "tribus", "duxit", "recesserunt", "vis") and not covered_by_scriba(vid, w["lemmaId"]):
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
        self.assertEqual(1730, len(stubs))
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
