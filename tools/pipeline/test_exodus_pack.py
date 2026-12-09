import gzip
import json
import sys
import unittest
from collections import Counter, defaultdict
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


def data(name: str):
    return json.loads((PIPE_DATA / name).read_text(encoding="utf-8"))


WAVES = [data(f"scriba_exodus_wave{n}_proposals.json") for n in (1, 2, 3, 4)]
SOFER = data("scriba_exodus_sofer_rows.json")
RECURRENCE = [
    (data("scriba_exodus_wave2_recurrence.json"), "exo11_20"),
    (data("scriba_exodus_wave3_recurrence.json"), "exo21_30"),
    (data("scriba_exodus_wave4_recurrence.json"), "exo31_40"),
]
FINAL_FIXES = data("genesis_auto_gloss_fixes.json")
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
PLAIN_NOTE = "Gloss ≠ verse translation."
PROBABLE_NOTE = "Probable sense."


def _form(surface: str) -> str:
    import build_genesis_pack
    return build_genesis_pack.lemma_key(surface.split("|")[0])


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


SOFER_REFS = {(_form(r["surface"]), ref) for r in SOFER for ref in r["allRefs"].split()}
ROW_REFS = {}
for _wave in WAVES + [SOFER]:
    for _row in _wave:
        for _ref in _row["allRefs"].split():
            _key = (_form(_row["surface"]), _ref)
            if _row["section"] == "exo_w2_sofer" or _key not in SOFER_REFS:
                ROW_REFS.setdefault(_key, _row) if _key != ("cum", "34.15") else None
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
        self.assertEqual([], [gid for gid in GLOSSES if gid.startswith("stub:")])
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
        self.assertEqual({"sure"}, {r["confidence"] for r in SOFER})

    def test_every_scriba_row_is_applied_at_its_refs(self):
        verses = {v["id"]: v for v in EXODUS["verses"]}
        checked = 0
        for (form, ref), row in ROW_REFS.items():
            for w in verses[f"Exo.{ref}"]["words"]:
                if w["lemmaId"] != form:
                    continue
                if final_in_verse(form, ref):
                    continue
                gloss = GLOSSES[w["glossId"]]
                self.assertEqual(row["proposedPrimary"], gloss["primary"], (form, ref))
                if row["section"] == "exo_w2_sofer":
                    expect = SOFER_NOTES[form]
                else:
                    expect = PROBABLE_NOTE if row["confidence"] == "probable" else PLAIN_NOTE
                self.assertEqual(expect, gloss["note"], (form, ref))
                checked += 1
        self.assertEqual(4367, checked)

    def test_recurrence_extends_the_earlier_gloss_to_the_verses_scriba_lists(self):
        verses = {v["id"]: v for v in EXODUS["verses"]}
        for (form, ref) in RECURRENCE_REFS:
            expect = scriba_primary(form, ref)
            for w in verses[f"Exo.{ref}"]["words"]:
                if w["lemmaId"] == form and not final_in_verse(form, ref):
                    self.assertEqual(expect, GLOSSES[w["glossId"]]["primary"], (form, ref))

    def test_scribas_final_genesis_splits_apply_to_their_exodus_verses(self):
        tokens = list(labelled_tokens())
        hits = 0
        for vid, base, label, w in tokens:
            gid = final_gloss(w["lemmaId"], base, label)
            if gid:
                self.assertEqual(gid, w["glossId"], (vid, label, w["la"]))
                hits += 1
        self.assertEqual(781, hits)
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
            if covered(form, base) or final_gloss(form, base, label) or form not in EARLIEST:
                continue
            primaries = EARLIEST[form][1]
            if len(primaries) != 1:
                continue
            self.assertEqual(next(iter(primaries)), GLOSSES[w["glossId"]]["primary"], (vid, w["la"]))
            defaults += 1
        self.assertGreaterEqual(defaults, 354)

    def test_the_only_multi_sense_form_that_falls_back_to_a_default_is_tectum(self):
        multi = set()
        for vid, base, label, w in labelled_tokens():
            form = w["lemmaId"]
            if covered(form, base) or final_gloss(form, base, label) or form not in EARLIEST:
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

    def test_an_uncovered_form_reuses_the_gloss_genesis_ships(self):
        import build_genesis_pack
        split_ids = {r["glossKey"] for r in FINAL_FIXES if r["section"] == "gen_sense_split"}
        shipped = defaultdict(set)
        for _, w in words(GENESIS):
            shipped[w["lemmaId"]].add(w["glossId"])
        reused = 0
        for vid, base, label, w in labelled_tokens():
            form = w["lemmaId"]
            if covered(form, base) or final_gloss(form, base, label) or form in EARLIEST:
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
