import gzip
import json
import sys
import unittest
from collections import Counter, defaultdict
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


PIPE_DATA = ROOT / "tools" / "pipeline" / "data"


def data(name: str):
    return json.loads((PIPE_DATA / name).read_text(encoding="utf-8"))


WAVES = [data(f"scriba_exodus_wave{n}_proposals.json") for n in (1, 2, 3, 4)]
RECURRENCE = [
    (data("scriba_exodus_wave2_recurrence.json"), "exo11_20"),
    (data("scriba_exodus_wave3_recurrence.json"), "exo21_30"),
    (data("scriba_exodus_wave4_recurrence.json"), "exo31_40"),
]
FINAL_FIXES = data("genesis_auto_gloss_fixes.json")
SOFER_BASE = data("exodus_sofer_gloss_fixes.json")["rows"]
AMENDS = data("exodus_token_amends.json")["amends"]
SOFER_ADDON = data("exodus_sofer_sweep_addon.json")["rows"]
SOFER_SUPERSEDED = {r["supersedesBaseRow"] for r in SOFER_ADDON if r["supersedesBaseRow"]}
PLAIN_NOTE = "Gloss ≠ verse translation."
PROBABLE_NOTE = "Probable sense."


def _form(surface: str) -> str:
    import build_genesis_pack
    return build_genesis_pack.lemma_key(surface.split("|")[0])


SOFER_FIX_REFS = {}
for _row in SOFER_BASE:
    if _row["type"] != "FITS_NONE" and _row["rowId"] not in SOFER_SUPERSEDED:
        for _ref in _row["latinRefs"]:
            SOFER_FIX_REFS[(_form(_row["form"]), _ref)] = {**_row, "changes": _row["role"] != "keep_gloss"}
for _row in SOFER_ADDON:
    if _row["action"] in ("apply", "keep_gloss_note"):
        SOFER_FIX_REFS[(_form(_row["form"]), _row["latinRef"])] = {**_row, "latinRefs": [_row["latinRef"]], "changes": _row["action"] == "apply"}
SOFER_FIX_ROWS = {r["rowId"] for r in SOFER_FIX_REFS.values()}
CARRY_OVER_ROWS = {r["rowId"]: r for r in SOFER_ADDON if r["rowId"] in ("A054", "A060", "A062")}
CARRY_OVER_REFS = {(_form(r["form"]), r["latinRef"]) for r in CARRY_OVER_ROWS.values()}


def sofer_fixed(form: str, base: str) -> bool:
    return any(f == form and (r == base or r.startswith(base + "#")) for (f, r) in SOFER_FIX_REFS)


def words(pack):
    return [(verse["id"], word) for verse in pack["verses"] for word in verse["words"]]


def chapter(vid: str) -> int:
    return int(vid.split(".")[1])


def labelled_tokens():
    """Every Exodus token with its Scriba reference: 'c.v' or 'c.v#n' for the nth occurrence of the form in the verse."""
    for verse in EXODUS["verses"]:
        counts = Counter(w["lemmaId"] for w in verse["words"])
        seen = Counter()
        for word in verse["words"]:
            seen[word["lemmaId"]] += 1
            base = f"{verse['chapter']}.{verse['verse']}"
            yield verse["id"], base, base if counts[word["lemmaId"]] == 1 else f"{base}#{seen[word['lemmaId']]}", word


_VERSES = {v["id"]: v for v in EXODUS["verses"]}
AMENDED_WORDS = {id(_VERSES["Exo." + a["ref"].removeprefix("Exo ").replace(":", ".")]["words"][a["token"]]) for a in AMENDS}


def amended(word) -> bool:
    return id(word) in AMENDED_WORDS


FINAL_REFS: dict[tuple[str, str], str] = {}
for _row in FINAL_FIXES:
    if _row["section"] == "gen_sense_split":
        for _ref in _row["allRefs"].split():
            if _ref.startswith("Exo."):
                FINAL_REFS[(_form(_row["surface"]), _ref.removeprefix("Exo."))] = _row["glossKey"]


def final_in_verse(form: str, base: str) -> bool:
    return any(f == form and (r == base or r.startswith(base + "#")) for (f, r) in FINAL_REFS)


def final_gloss(form: str, base: str, label: str):
    return FINAL_REFS.get((form, label)) or FINAL_REFS.get((form, base))


ROW_REFS = {}
for _wave in WAVES:
    for _row in _wave:
        for _ref in _row["allRefs"].split():
            _key = (_form(_row["surface"]), _ref)
            if _key != ("cum", "34.15"):
                ROW_REFS.setdefault(_key, _row)
ROW_PRIMARY = {}
for _wave in WAVES:
    for _row in _wave:
        ROW_PRIMARY.setdefault((_form(_row["surface"]), _row["glossKey"]), _row["proposedPrimary"])
EARLIEST = {}
for _n, _wave in enumerate(WAVES):
    for _row in _wave:
        EARLIEST.setdefault(_form(_row["surface"]), (_n, set()))
        if EARLIEST[_form(_row["surface"])][0] == _n:
            EARLIEST[_form(_row["surface"])][1].add(_row["proposedPrimary"])
RECURRENCE_REFS = {}
for _file, _chapters in RECURRENCE:
    for _entry in _file:
        _form_key = _form(_entry["form"])
        for _ref, _verdict in _entry[_chapters].items():
            if _verdict["verdict"].startswith("same_sense"):
                RECURRENCE_REFS[(_form_key, _ref)] = _verdict["glossKey"]


def scriba_primary(form: str, ref: str):
    if (form, ref) in ROW_REFS:
        return ROW_REFS[(form, ref)]["proposedPrimary"]
    if (form, ref) in RECURRENCE_REFS:
        gloss_key = RECURRENCE_REFS[(form, ref)]
        if gloss_key is None:
            (only,) = EARLIEST[form][1]
            return only
        return ROW_PRIMARY.get((form, gloss_key)) or GLOSSES[gloss_key]["primary"]
    return None


def covered(form: str, ref: str) -> bool:
    return (form, ref) in ROW_REFS or (form, ref) in RECURRENCE_REFS


class ExodusPackTest(unittest.TestCase):
    def test_exodus_has_no_stub_anywhere(self):
        exodus = words(EXODUS)
        self.assertEqual((1211, 20208), (len(EXODUS["verses"]), len(exodus)))
        self.assertEqual([], [(vid, w["la"]) for vid, w in exodus if w["glossId"].startswith("stub:")])
        self.assertEqual(set(), {gid for gid in GLOSSES if gid.startswith("stub:")} - {w["glossId"] for _, w in words(load("books/Lev.json.gz")) + words(load("books/Num.json.gz")) + words(load("books/Deut.json.gz")) + words(load("books/Josh.json.gz"))})
        self.assertEqual(0, json.loads((ROOT / "reports" / "pack_exodus.json").read_text())["glossStubTokens"])

    def test_how_each_token_was_glossed_is_pinned(self):
        report = json.loads((ROOT / "reports" / "pack_exodus.json").read_text())
        self.assertEqual(
            (6131, 3084, 354, 80, 781, 29, 14077, 1590, 0, 0),
            tuple(report[k] for k in (
                "scribaTokens", "scribaForms", "scribaDefaultTokens", "scribaDefaultForms", "finalSplitTokens",
                "finalSplitForms", "reusedGenesisTokens", "reusedGenesisForms", "glossStubTokens", "glossStubForms")),
        )
        self.assertEqual(20208, report["scribaTokens"] + report["reusedGenesisTokens"] + report["glossStubTokens"])

    def test_wave_row_counts_and_probables(self):
        self.assertEqual([757, 803, 1023, 558], [len(w) for w in WAVES])
        self.assertEqual(3141, sum(len(w) for w in WAVES))
        self.assertEqual([6, 9, 9, 3], [sum(r["confidence"] == "probable" for r in w) for w in WAVES])

    def test_every_scriba_row_is_applied_at_its_refs(self):
        verses = {v["id"]: v for v in EXODUS["verses"]}
        checked = 0
        for (form, ref), row in ROW_REFS.items():
            for w in verses[f"Exo.{ref}"]["words"]:
                if w["lemmaId"] != form:
                    continue
                if final_in_verse(form, ref) or sofer_fixed(form, ref):
                    continue
                gloss = GLOSSES[w["glossId"]]
                self.assertEqual(row["proposedPrimary"], gloss["primary"], (form, ref))
                expect = PROBABLE_NOTE if row["confidence"] == "probable" else PLAIN_NOTE
                self.assertEqual(expect, gloss["note"], (form, ref))
                checked += 1
        self.assertEqual(4287, checked)

    def test_recurrence_extends_the_earlier_gloss_to_the_verses_scriba_lists(self):
        verses = {v["id"]: v for v in EXODUS["verses"]}
        for (form, ref) in RECURRENCE_REFS:
            expect = scriba_primary(form, ref)
            for w in verses[f"Exo.{ref}"]["words"]:
                if w["lemmaId"] == form and not final_in_verse(form, ref) and not sofer_fixed(form, ref):
                    self.assertEqual(expect, GLOSSES[w["glossId"]]["primary"], (form, ref))

    def test_scribas_final_genesis_splits_apply_to_their_exodus_verses(self):
        tokens = list(labelled_tokens())
        hits = 0
        for vid, base, label, w in tokens:
            gid = final_gloss(w["lemmaId"], base, label)
            if gid and not sofer_fixed(w["lemmaId"], base):
                self.assertEqual(gid, w["glossId"], (vid, label, w["la"]))
                hits += 1
        self.assertEqual(778, hits)
        self.assertEqual(29, len({w["lemmaId"] for _, base, label, w in tokens if final_gloss(w["lemmaId"], base, label)}))
        glosses = {w["glossId"] for _, base, label, w in tokens if w["lemmaId"] == "cum"}
        self.assertEqual({"curated:cum_with", "curated:cum_when"}, glosses)
        self.assertEqual(115, sum(1 for _, _, _, w in tokens if w["lemmaId"] == "cum"))

    def test_final_wins_over_a_wave_row_at_the_same_token_and_there_are_forty_such_tokens(self):
        differing = [
            (vid, w["la"]) for vid, base, label, w in labelled_tokens()
            if final_gloss(w["lemmaId"], base, label) and covered(w["lemmaId"], base)
            and GLOSSES[w["glossId"]]["primary"] != scriba_primary(w["lemmaId"], base)
        ]
        self.assertEqual(40, len(differing))

    def test_a_form_without_a_row_for_its_verse_takes_its_earliest_row(self):
        defaults = 0
        for vid, base, label, w in labelled_tokens():
            form = w["lemmaId"]
            if covered(form, base) or final_gloss(form, base, label) or form not in EARLIEST or sofer_fixed(form, base):
                continue
            primaries = EARLIEST[form][1]
            if len(primaries) != 1:
                continue
            self.assertEqual(next(iter(primaries)), GLOSSES[w["glossId"]]["primary"], (vid, w["la"]))
            defaults += 1
        self.assertEqual(286, defaults)

    def test_the_only_multi_sense_form_that_falls_back_to_a_default_is_tectum(self):
        multi = set()
        for vid, base, label, w in labelled_tokens():
            form = w["lemmaId"]
            if covered(form, base) or final_gloss(form, base, label) or form not in EARLIEST or sofer_fixed(form, base):
                continue
            every = {r["proposedPrimary"] for wave in WAVES for r in wave if _form(r["surface"]) == form}
            if len(EARLIEST[form][1]) == 1 and len(every) > 1:
                multi.add((form, vid))
        self.assertEqual({"tectum"}, {f for f, _ in multi})
        self.assertEqual(5, len(multi))

    def test_later_splits_win_per_verse_over_the_earlier_default(self):
        verses = {v["id"]: v for v in EXODUS["verses"]}
        gloss = lambda ref, form: GLOSSES[next(w for w in verses[f"Exo.{ref}"]["words"] if w["lemmaId"] == form)["glossId"]]["primary"]
        self.assertEqual("observance / worship", gloss("12.14", "cultu"))
        self.assertIn("dress", gloss("33.4", "cultu"))
        self.assertIn("poured", gloss("24.6", "fudit"))
        self.assertIn("cast", gloss("36.13", "fudit"))
        expect = {
            ("exposuit", "19.7"): "set forth / laid out (to them)", ("judicem", "18.16"): "(that) I may judge",
            ("petram", "17.6"): "rock", ("usquequo", "16.35"): "until", ("vicina", "13.17"): "near / neighboring",
            ("visitans", "20.5"): "visiting (with punishment)",
        }
        for (form, ref), primary in expect.items():
            self.assertEqual(primary, gloss(ref, form), (form, ref))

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

    def test_wave_two_traps(self):
        verses = {v["id"]: v for v in EXODUS["verses"]}
        gloss = lambda ref, form: GLOSSES[next(w for w in verses[f"Exo.{ref}"]["words"] if w["lemmaId"] == form)["glossId"]]["primary"]
        self.assertTrue(gloss("15.20", "maria").startswith("Miriam"))
        self.assertEqual("dew", gloss("16.13", "ros"))
        self.assertEqual("manna", gloss("16.31", "man"))
        self.assertEqual("you sit", gloss("18.14", "sedes"))
        self.assertEqual("Ros (proper name: Rosh)", GLOSSES["curated:ros"]["primary"])

    def test_arcum_at_30_6_keeps_the_base_text_and_its_scriba_gloss(self):
        verses = {v["id"]: v for v in EXODUS["verses"]}
        self.assertIn("arcum", verses["Exo.30.6"]["latin"])
        token = next(w for w in verses["Exo.30.6"]["words"] if w["lemmaId"] == "arcum")
        self.assertEqual(ROW_REFS[("arcum", "30.6")]["proposedPrimary"], GLOSSES[token["glossId"]]["primary"])
        self.assertEqual("ark", GLOSSES[token["glossId"]]["primary"].split(" ")[0])

    def test_sofer_fix_rows_are_applied_per_verse_with_his_exact_text(self):
        self.assertEqual((54, 526, {"R03", "R08"}), (len(SOFER_BASE), len(SOFER_ADDON), SOFER_SUPERSEDED))
        self.assertEqual(
            {"FITS_NONE": 5, "SWEEP_NO_CHANGE": 4, "DECISION_EVIDENCE_ONLY": 1},
            dict(Counter(r["type"] for r in SOFER_BASE + SOFER_ADDON if r["type"] in ("FITS_NONE", "SWEEP_NO_CHANGE", "DECISION_EVIDENCE_ONLY"))),
        )
        applied = Counter()
        for vid, base, label, w in labelled_tokens():
            row = SOFER_FIX_REFS.get((w["lemmaId"], label)) or SOFER_FIX_REFS.get((w["lemmaId"], base))
            if row is None:
                continue
            applied[row["rowId"]] += 1
            if amended(w):
                continue
            gloss = GLOSSES[w["glossId"]]
            if row["changes"]:
                self.assertEqual(row["newGloss"], gloss["primary"], (vid, w["la"]))
            if row["note"]:
                self.assertEqual(user_notes.learner_note(row["note"]), gloss["note"], (vid, w["la"]))
        self.assertEqual(SOFER_FIX_ROWS, set(applied))
        self.assertEqual((568, 568, 604), (len(SOFER_FIX_ROWS), len(applied), sum(applied.values())))

    def test_every_dominus_vectis_tabernaculum_consecr_malefic_and_initia_token_is_covered_by_a_row(self):
        import re
        pattern = re.compile(r"^(dominus|domini|domino|dominum|domine|vectes|vectibus|vectem|vecte|tabernacul\w*|consecr\w*|malefic\w*|initia\w*)$")
        no_change = {(_form(r["form"]), r["latinRef"]) for r in SOFER_ADDON if r["action"] == "no_change"}
        no_change |= {(_form(r["form"]), ref) for r in SOFER_BASE if r["type"] == "FITS_NONE" for ref in r["latinRefs"]}
        uncovered = []
        total = 0
        for vid, base, label, w in labelled_tokens():
            form = w["lemmaId"]
            if not pattern.match(form):
                continue
            total += 1
            if not any(k in SOFER_FIX_REFS or k in no_change for k in ((form, label), (form, base))):
                uncovered.append((vid, w["la"]))
        self.assertEqual((544, []), (total, uncovered))

    def test_sofer_fix_glosses_are_exodus_only_and_never_a_genesis_id(self):
        genesis_ids = {w["glossId"] for _, w in words(GENESIS)}
        sofer_ids = {gid for gid, g in GLOSSES.items() if g["source"] == user_notes.HEBREW_CHECK_SOURCE}
        self.assertEqual(len(SOFER_FIX_ROWS) + len(CARRY_OVER_ROWS), len(sofer_ids))
        self.assertEqual(set(), sofer_ids & genesis_ids)

    def test_sofers_per_verse_senses(self):
        verses = {v["id"]: v for v in EXODUS["verses"]}

        def gloss(vid, form, nth=0):
            return GLOSSES[[w for w in verses[vid]["words"] if w["lemmaId"] == form][nth]["glossId"]]

        self.assertEqual("you shall (not) murder", gloss("Exo.20.13", "occides")["primary"])
        self.assertEqual("you shall (not) kill", gloss("Exo.23.7", "occides")["primary"])
        self.assertEqual("not, by no means, no", gloss("Exo.20.13", "non")["primary"])
        self.assertEqual("lifting-up, exaltation", gloss("Exo.17.15", "exaltatio")["primary"])
        self.assertTrue(gloss("Exo.17.15", "exaltatio")["note"].startswith("In Hebrew this altar name is YHWH-nissi"))
        self.assertEqual("the LORD (YHWH)", gloss("Exo.3.15", "dominus")["primary"])
        self.assertEqual("his master", gloss("Exo.21.6", "dominus")["primary"])
        poles = [f"Exo.{r}" for r in ("25.13", "25.27", "25.28", "27.6", "30.4", "30.5", "39.34", "39.39")]
        self.assertEqual({"carrying poles"}, {gloss(v, "vectes")["primary"] for v in poles})
        self.assertEqual({"(frame) bars"}, {gloss(v, "vectes")["primary"] for v in ("Exo.26.26", "Exo.26.29")})
        self.assertEqual({"dwelling (the tabernacle)"}, {gloss(v, "tabernaculum")["primary"] for v in ("Exo.26.1", "Exo.26.6", "Exo.26.30")})
        self.assertEqual("sorcerers", gloss("Exo.7.11", "maleficos")["primary"])
        self.assertEqual("sorcerers (Heb. a sorceress)", gloss("Exo.22.18", "maleficos")["primary"])
        self.assertEqual({"magicians"}, {w and GLOSSES[w["glossId"]]["primary"] for _, w in words(EXODUS) if w["lemmaId"] == "malefici"})
        self.assertEqual({"you shall install / ordain (lit. fill the hand)"}, {gloss(v, "consecrabis")["primary"] for v in ("Exo.28.41", "Exo.29.35")})
        self.assertEqual("you shall consecrate", gloss("Exo.40.11", "consecrabis")["primary"])
        self.assertEqual("pillars / standing stones", gloss("Exo.23.24", "statuas")["primary"])
        self.assertEqual("of the sanctuary (holy place)", gloss("Exo.30.13", "templi")["primary"])
        self.assertEqual("obols (= Hebrew gerah, a small weight, 1/20 shekel)", gloss("Exo.30.13", "obolos")["primary"])
        self.assertEqual("jealous (zealous) one", gloss("Exo.34.14", "aemulator")["primary"])
        self.assertEqual("and Asherah-poles (sacred wooden posts; Latin: groves)", gloss("Exo.34.13", "lucosque")["primary"])
        self.assertNotEqual(gloss("Exo.33.9", "foederis")["note"], gloss("Exo.33.7", "foederis")["note"])
        self.assertNotEqual(gloss("Exo.40.21", "propositionis")["note"], gloss("Exo.35.13", "propositionis")["note"])

    def test_domino_at_23_17_ships_the_lord_with_scribas_note(self):
        row = next(r for r in SOFER_ADDON if r["rowId"] == "A379")
        verses = {v["id"]: v for v in EXODUS["verses"]}
        words = verses["Exo.23.17"]["words"]
        index = next(i for i, w in enumerate(words) if w["lemmaId"] == "domino")
        self.assertEqual("coram", words[index - 1]["lemmaId"])
        gloss = GLOSSES[words[index]["glossId"]]
        self.assertEqual(("A379", "23.17", "the Lord"), (row["rowId"], row["latinRef"], row["newGloss"]))
        self.assertEqual(row["newGloss"], gloss["primary"])
        self.assertEqual(
            'Hebrew reads ha-adon YHWH, "the Lord YHWH". By position Domino = ha-adon and Deo = YHWH, but that is inferred (uncertain). '
            'No case word, because the preceding coram already gives "before".',
            gloss["note"],
        )
        gen = {w["glossId"] for v in GENESIS["verses"] for w in v["words"] if w["lemmaId"] == "domino"}
        self.assertNotIn(words[index]["glossId"], gen)

    def test_consecratis_at_29_34_ships_its_data_row_with_scribas_note(self):
        row = next(r for r in SOFER_ADDON if r["rowId"] == "A514")
        verses = {v["id"]: v for v in EXODUS["verses"]}

        def gloss(vid, form):
            return GLOSSES[next(w for w in verses[vid]["words"] if w["lemmaId"] == form)["glossId"]]

        shipped = gloss("Exo.29.34", "consecratis")
        self.assertEqual(("consecrated (installation offering)", "Hebrew millu'im, the installation offering; Latin uses a participle, 'consecrated'."), (row["newGloss"], row["note"]))
        self.assertEqual((row["newGloss"], row["note"]), (shipped["primary"], shipped["note"]))
        self.assertEqual(user_notes.HEBREW_CHECK_SOURCE, shipped["source"])
        self.assertEqual({"of installation (ordination)"}, {gloss(v, "consecrationis")["primary"] for v in ("Exo.29.22", "Exo.29.31")})
        self.assertEqual("you install (lit. fill the hand)", gloss("Exo.29.9", "initiaveris")["primary"])

    def test_scribas_token_amends_ship_exodus_only_and_leave_genesis_alone(self):
        self.assertEqual(39, len(AMENDS))
        genesis_ids = {w["glossId"] for _, w in words(GENESIS)}
        for amend in AMENDS:
            verse = _VERSES["Exo." + amend["ref"].removeprefix("Exo ").replace(":", ".")]
            word = verse["words"][amend["token"]]
            gloss = GLOSSES[word["glossId"]]
            self.assertEqual(_form(amend["form"]), word["lemmaId"], amend["id"])
            self.assertNotIn(word["glossId"], genesis_ids, amend["id"])
            if amend["proposed"].startswith("note: drop the sentence"):
                self.assertEqual("the Lord", gloss["primary"])
                self.assertNotIn("Replaces the Genesis", gloss["note"])
                continue
            self.assertEqual(amend["proposed"], gloss["primary"], amend["id"])
            if amend.get("note"):
                broader = " Latin initiare is broader (begin / initiate / install) than this Hebrew word." if amend["id"] == "M02" else ""
                self.assertEqual(amend["note"] + broader, gloss["note"], amend["id"])
        for key, primary in {
            "curated:moriatur": "(before he) dies", "curated:aquae": "of water / waters", "curated:illi": "to that / those (m.)",
            "curated:anni": "of the year / years", "curated:nomine": "by name / named", "curated:quo": "in/from which",
            "curated:animae": "of the soul / living beings", "curated:impleverunt": "completed", "curated:varios": "speckled / spotted",
            "curated:ornatus": "adornment / array", "curated:jussa": "commands", "curated:servi": "of the servant / servants",
            "curated:deo": "to/for God",
        }.items():
            self.assertEqual(primary, GLOSSES[key]["primary"], key)

    def test_no_shipped_gloss_names_an_agent_or_carries_process_wording(self):
        offenders = {gid: user_notes.agent_text_in(g) for gid, g in GLOSSES.items() if user_notes.agent_text_in(g)}
        self.assertEqual({}, offenders)
        self.assertEqual(
            {user_notes.HEBREW_CHECK_SOURCE, build_genesis_pack.LEVITICUS_HEBREW_SOURCE, build_genesis_pack.NUMBERS_HEBREW_SOURCE, build_genesis_pack.DEUTERONOMY_HEBREW_SOURCE, build_genesis_pack.JOSHUA_HEBREW_SOURCE, build_genesis_pack.JUDGES_HEBREW_SOURCE, build_genesis_pack.RUTH_HEBREW_SOURCE, build_genesis_pack.FIRST_KINGS_HEBREW_SOURCE, build_genesis_pack.SECOND_KINGS_HEBREW_SOURCE, build_genesis_pack.THIRD_KINGS_HEBREW_SOURCE, build_genesis_pack.FOURTH_KINGS_HEBREW_SOURCE, build_genesis_pack.FIRST_PAR_HEBREW_SOURCE, build_genesis_pack.SECOND_PAR_HEBREW_SOURCE, build_genesis_pack.FIRST_ESDRAS_HEBREW_SOURCE, build_genesis_pack.SECOND_ESDRAS_HEBREW_SOURCE, build_genesis_pack.ESTHER_HEBREW_SOURCE, build_genesis_pack.JOB_HEBREW_SOURCE, build_genesis_pack.PSALMS_HEBREW_SOURCE, build_genesis_pack.PROVERBS_HEBREW_SOURCE, build_genesis_pack.ECCLESIASTES_HEBREW_SOURCE, build_genesis_pack.CANTICLE_HEBREW_SOURCE, build_genesis_pack.ISAIAH_HEBREW_SOURCE, build_genesis_pack.JEREMIAH_HEBREW_SOURCE, build_genesis_pack.LAMENTATIONS_HEBREW_SOURCE, build_genesis_pack.EZEKIEL_HEBREW_SOURCE, build_genesis_pack.DANIEL_HEBREW_SOURCE, "curated Biblical Latin (Osee); Hebrew check", "curated Biblical Latin (Joel); Hebrew check", "curated Biblical Latin (Amos); Hebrew check", "curated Biblical Latin (Abdias); Hebrew check", "curated Biblical Latin (Jonas); Hebrew check", "curated Biblical Latin (Micheas); Hebrew check", "curated Biblical Latin (Nahum); Hebrew check", "curated Biblical Latin (Habacuc); Hebrew check", "curated Biblical Latin (Sophonias); Hebrew check", "curated Biblical Latin (Aggeus); Hebrew check", "curated Biblical Latin (Zacharias); Hebrew check", "curated Biblical Latin (Malachias); Hebrew check"},
            {g["source"] for g in GLOSSES.values() if "Hebrew check" in g["source"]},
        )

    def test_learner_wording_removes_only_names_and_process_text(self):
        note = user_notes.learner_note
        self.assertEqual('Latin Dominus here stands for the divine name; no vocalization is given or implied.',
                         note('Latin Dominus here stands for the divine name (Sofer flag 31); no vocalization is given or implied.'))
        self.assertEqual('the Hebrew is not the divine name. human owner.',
                         note('the Hebrew is not the divine name (Sofer flag 31 and sweep). human owner.'))
        self.assertEqual('The Hebrew line is uncertain. Hebrew side: (uncertain) - Hebrew: x.',
                         note('Latin gloss kept: Sofer marked the line uncertain. Hebrew side: (uncertain) - Hebrew: x. Do not force.'))
        self.assertEqual('proclamation (by position); next', note('proclamation ( by position); next'))
        self.assertEqual('The Hebrew here is tahareg, harag, generic "kill".',
                         note('No note suggested by Sofer. Companion row so that 23:7 does not inherit the 20:13 change (the Hebrew there is tahareg, harag, generic "kill").'))
        self.assertEqual('Hebrew word.', note('Hebrew word. flag 7.'))
        self.assertEqual('Hebrew millu\'im, the installation offering.', note('Hebrew millu\'im, the installation offering.'))

    def test_arcum_at_30_6_is_untouched_by_the_sofer_fixes(self):
        verses = {v["id"]: v for v in EXODUS["verses"]}
        token = next(w for w in verses["Exo.30.6"]["words"] if w["lemmaId"] == "arcum")
        self.assertEqual(("curated:exo_arcum_ark", "ark (the ark of the Testimony)"), (token["glossId"], GLOSSES[token["glossId"]]["primary"]))
        self.assertNotIn(("arcum", "30.6"), SOFER_FIX_REFS)

    def test_an_uncovered_form_reuses_the_gloss_genesis_ships(self):
        import build_genesis_pack
        split_ids = {r["glossKey"] for r in FINAL_FIXES if r["section"] == "gen_sense_split"}
        shipped = defaultdict(set)
        for _, w in words(GENESIS):
            shipped[w["lemmaId"]].add(w["glossId"])
        reused = 0
        for vid, base, label, w in labelled_tokens():
            form = w["lemmaId"]
            if covered(form, base) or final_gloss(form, base, label) or form in EARLIEST or sofer_fixed(form, base) or amended(w) or (form, base) in CARRY_OVER_REFS:
                continue
            self.assertEqual({w["glossId"]}, shipped[form] - split_ids, (vid, w["la"]))
            reused += 1
        self.assertGreater(reused, 10000)

    def test_reuse_takes_only_an_unambiguous_genesis_gloss_and_otherwise_stubs(self):
        import build_genesis_pack as b
        import scriba_v0119
        rows = scriba_v0119.ExodusRows({}, {}, {})
        final = ({}, {"curated:fixed": {}}, frozenset({"curated:fixed"}), frozenset({"curated:split"}))
        gloss = lambda genesis, form="zzz": b.exodus_gloss("Exo.1.1", "1.1", form, {}, genesis, rows, final, {})
        self.assertEqual(("stub:zzz", "stub"), gloss({"zzz": {"curated:a", "curated:b"}}))
        self.assertEqual(("stub:zzz", "stub"), gloss({"zzz": {"curated:a"}}))
        self.assertEqual(("curated:fixed", "reused"), gloss({"zzz": {"curated:fixed"}}))
        self.assertEqual(("curated:base", "reused"), gloss({"zzz": {"curated:base", "curated:split"}}))
        self.assertEqual(("stub:zzz", "stub"), gloss({"zzz": {"curated:base", "curated:other", "curated:split"}}))

    def test_a_form_with_two_earliest_rows_has_no_default(self):
        import build_genesis_pack as b
        import scriba_v0119
        defaults = scriba_v0119.exodus_rows(b.lemma_key).defaults
        for form in ("hic", "pro", "sephora", "tabulas", "cum"):
            self.assertNotIn(form, defaults)
        self.assertIn("signum", defaults)

    def test_exodus_only_ids_never_take_a_genesis_id(self):
        genesis_ids = {w["glossId"] for _, w in words(GENESIS)}
        for gid in GLOSSES:
            if gid.startswith("curated:exo_"):
                self.assertNotIn(gid, genesis_ids)

    def test_every_gloss_id_resolves_and_none_is_unused(self):
        used = {w["glossId"] for _, w in words(GENESIS) + words(EXODUS) + words(load("books/Lev.json.gz")) + words(load("books/Num.json.gz")) + words(load("books/Deut.json.gz")) + words(load("books/Josh.json.gz")) + words(load("books/Judg.json.gz")) + words(load("books/Ruth.json.gz")) + words(load("books/1Sam.json.gz")) + words(load("books/2Sam.json.gz")) + words(load("books/1Kgs.json.gz")) + words(load("books/2Kgs.json.gz")) + words(load("books/1Chr.json.gz")) + words(load("books/2Chr.json.gz")) + words(load("books/Ezra.json.gz")) + words(load("books/Neh.json.gz")) + words(load("books/Tob.json.gz")) + words(load("books/Jdt.json.gz")) + words(load("books/Esth.json.gz")) + words(load("books/Job.json.gz")) + words(load("books/Ps.json.gz")) + words(load("books/Prov.json.gz")) + words(load("books/Eccl.json.gz")) + words(load("books/Song.json.gz")) + words(load("books/Wis.json.gz")) + words(load("books/Sir.json.gz")) + words(load("books/Isa.json.gz")) + words(load("books/Jer.json.gz")) + words(load("books/Lam.json.gz")) + words(load("books/Bar.json.gz")) + words(load("books/Ezek.json.gz")) + words(load("books/Dan.json.gz")) + words(load("books/Hos.json.gz")) + words(load("books/Joel.json.gz")) + words(load("books/Amos.json.gz")) + words(load("books/Obad.json.gz")) + words(load("books/Jonah.json.gz")) + words(load("books/Mic.json.gz")) + words(load("books/Nah.json.gz")) + words(load("books/Hab.json.gz")) + words(load("books/Zeph.json.gz")) + words(load("books/Hag.json.gz")) + words(load("books/Zech.json.gz")) + words(load("books/Mal.json.gz")) + words(load("books/1Macc.json.gz")) + words(load("books/2Macc.json.gz")) + words(load("books/Matt.json.gz")) + words(load("books/Mark.json.gz")) + words(load("books/Luke.json.gz")) + words(load("books/John.json.gz")) + words(load("books/Acts.json.gz")) + words(load("books/Rom.json.gz")) + words(load("books/1Cor.json.gz")) + words(load("books/2Cor.json.gz")) + words(load("books/Gal.json.gz")) + words(load("books/Eph.json.gz")) + words(load("books/Phil.json.gz")) + words(load("books/Col.json.gz")) + words(load("books/1Thess.json.gz")) + words(load("books/2Thess.json.gz")) + words(load("books/1Tim.json.gz")) + words(load("books/2Tim.json.gz")) + words(load("books/Titus.json.gz")) + words(load("books/Phlm.json.gz")) + words(load("books/Heb.json.gz")) + words(load("books/Jas.json.gz")) + words(load("books/1Pet.json.gz")) + words(load("books/2Pet.json.gz")) + words(load("books/1John.json.gz")) + words(load("books/2John.json.gz")) + words(load("books/3John.json.gz")) + words(load("books/Jude.json.gz")) + words(load("books/Rev.json.gz"))}
        self.assertEqual(set(), used - set(GLOSSES))
        self.assertEqual(set(), set(GLOSSES) - used)

    def test_english_follows_vulgate_numbering(self):
        verses = {v["id"]: v for v in EXODUS["verses"]}
        self.assertEqual(build_genesis_pack.load_drbo_douay()["Exo.9.21"], verses["Exo.9.21"]["english"]["text"])
        self.assertEqual(build_genesis_pack.DRBO_RESTORE_SOURCE, verses["Exo.9.21"]["english"]["source"])
        self.assertTrue(verses["Exo.9.22"]["english"]["text"].startswith("And the Lord said to Moses: Stretch forth thy hand towards heaven"))
        self.assertTrue(verses["Exo.9.23"]["english"]["text"].startswith("And Moses stretched forth his rod towards heaven"))
        self.assertTrue(verses["Exo.28.43"]["english"]["text"].startswith("And Aaron and his sons shall use them"))
        self.assertEqual("Thou shalt not kill.", verses["Exo.20.13"]["english"]["text"])
        self.assertFalse([vid for vid, v in verses.items() if "dummy" in v["english"]["text"].lower()])


if __name__ == "__main__":
    unittest.main()


class ReclearFd486fbTest(unittest.TestCase):
    def token(self, ref: str, index: int) -> dict:
        verse = next(v for v in EXODUS["verses"] if (v["chapter"], v["verse"]) == tuple(map(int, ref.split(":"))))
        return GLOSSES[verse["words"][index]["glossId"]]

    def test_amended_tokens_show_no_definition_or_note_that_contradicts_the_new_gloss(self):
        for ref, index in (("23:17", 9), ("5:23", 11), ("33:19", 9), ("39:24", 7), ("1:6", 0), ("34:6", 0), ("19:20", 15), ("32:34", 7)):
            self.assertIsNone(self.token(ref, index).get("definition"), (ref, index))
        import build_genesis_pack
        notes = build_genesis_pack.AMEND_SCREEN_NOTES
        for amend_id, ref, index in (("M07", "23:17", 9), ("M13a", "5:23", 11), ("M13b", "33:19", 9), ("M18", "39:24", 7),
                                     ("M14a", "1:6", 0), ("M14b", "34:6", 0), ("M14c", "19:20", 15), ("M14d", "32:34", 7)):
            self.assertEqual(notes[amend_id], self.token(ref, index)["note"], (ref, index))

    def test_the_notes_that_lost_the_kept_prefix_start_with_a_capital(self):
        ids = ["consecrabis_a506", "consecratum_a511", "domini_a315", "domini_a356", "domini_a465", "dominus_a430", "dominus_a449",
               "dominus_a457", "initiatus_a523", "tabernaculi_m05", "tabernaculo_a024", "vecte_a013", "vecte_a014", "vecte_a015"]
        for name in ids:
            note = GLOSSES["curated:exo_" + name]["note"]
            self.assertTrue(note[0].isupper(), (name, note))

    def test_carry_over_notes_ship_on_their_tokens(self):
        for row_id, ref, index in (("A054", "31:7", 14), ("A060", "33:10", 8), ("A062", "33:11", 29)):
            gloss = self.token(ref, index)
            self.assertEqual(CARRY_OVER_ROWS[row_id]["note"], gloss["note"], row_id)
            self.assertEqual(user_notes.HEBREW_CHECK_SOURCE, gloss["source"], row_id)
        self.assertEqual("of the tent", self.token("31:7", 14)["primary"])

    def test_no_shipped_note_is_empty_and_hebrew_check_notes_are_present(self):
        hebrew = [g for g in GLOSSES.values() if g["source"] == user_notes.HEBREW_CHECK_SOURCE]
        self.assertEqual(571, len(hebrew))
        self.assertEqual([], [g["id"] for g in GLOSSES.values() if "note" in g and not (g["note"] or "").strip()])
        self.assertEqual([], [g["id"] for g in hebrew if not (g.get("note") or "").strip()])
