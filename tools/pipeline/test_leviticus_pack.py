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
        self.assertEqual(4662, len(tokens))
        tokens_on_earlier_ids = 0
        for ref, row in tokens.items():
            w = by_ref[ref]
            gloss = GLOSSES[w["glossId"]]
            self.assertIn(w["la"], row["surfaceForms"], ref)
            self.assertEqual(lepra.get(row["glossKey"], row["proposedPrimary"]), gloss["primary"], ref)
            if gloss["source"] in (
                build_genesis_pack.LEVITICUS_SOURCE, build_genesis_pack.LEVITICUS_HEBREW_SOURCE, build_genesis_pack.LEVITICUS_PENDING_SOURCE,
            ):
                self.assertEqual(row["note"] or scriba_v0119.NOTE, gloss["note"], ref)
                if row["status"] == "final":
                    hebrew = row["hebrewCheck"] == "applied"
                    self.assertEqual(hebrew, gloss["source"] == build_genesis_pack.LEVITICUS_HEBREW_SOURCE, ref)
            else:
                tokens_on_earlier_ids += 1
                self.assertEqual("final", row["status"], ref)
                self.assertIn(row["note"] or None, (None, gloss["note"]), ref)
        self.assertEqual(186, tokens_on_earlier_ids)

    def test_the_plaga_note_ships_scribas_repaired_text(self):
        gloss = GLOSSES[next(w["glossId"] for v in LEVITICUS["verses"] if v["id"] == "Lev.13.26" for i, w in enumerate(v["words"]) if i == 9)]
        self.assertEqual("No Hebrew word stands behind this Latin word (Hebrew check).", gloss["note"])

    def test_rows_still_pending_james_ship_under_a_neutral_label_and_are_counted(self):
        pending = [r for r in scriba_rows() if r["status"] == "pending-james"]
        refs = {(f"Lev.{ref.split('#')[0]}", int(ref.split("#")[1])) for r in pending for ref in r["tokenRefs"].split()}
        labelled = {
            (v["id"], i) for v in LEVITICUS["verses"] for i, w in enumerate(v["words"])
            if GLOSSES[w["glossId"]]["source"] == build_genesis_pack.LEVITICUS_PENDING_SOURCE
        }
        self.assertEqual((46, 93), (len(pending), len(refs)))
        self.assertEqual(refs, labelled)
        self.assertEqual({"final", "pending-james"}, {r["status"] for r in scriba_rows()})
        self.assertEqual("curated Biblical Latin (Leviticus); awaiting final wording", build_genesis_pack.LEVITICUS_PENDING_SOURCE)
        self.assertEqual([], user_notes.agent_text_in({"source": build_genesis_pack.LEVITICUS_PENDING_SOURCE}))
        report = json.loads((ROOT / "reports" / "pack_leviticus.json").read_text(encoding="utf-8"))
        self.assertEqual(93, report["pendingJamesTokens"])

    def test_a_row_pending_james_never_takes_an_older_id(self):
        known = {"curated:x": {"primary": "p", "note": None}}
        row_id = lambda reuse: build_genesis_pack.leviticus_row_id("curated:x", None, "p", None, dict(known), set(), reuse=reuse)
        self.assertEqual("curated:x", row_id(True))
        self.assertEqual("curated:x_lev", row_id(False))

    def test_the_build_refuses_a_row_status_other_than_final_or_pending_james(self):
        data = json.loads(build_genesis_pack.LEVITICUS_SCRIBA_FINAL.read_text(encoding="utf-8"))
        data["rows"][0]["status"] = "draft"
        with tempfile.TemporaryDirectory() as tmp:
            edited = Path(tmp) / "final.json"
            edited.write_text(json.dumps(data), encoding="utf-8")
            with mock.patch.object(build_genesis_pack, "LEVITICUS_SCRIBA_FINAL", edited):
                with self.assertRaisesRegex(ValueError, "draft"):
                    build_genesis_pack.leviticus_scriba_glosses({})

    def test_the_lepra_noun_is_validated_at_build_time(self):
        swap = json.loads(build_genesis_pack.LEVITICUS_LEPRA_PEOPLE.read_text(encoding="utf-8"))
        bad = ["", None, "   ", "[~skin disease]", "{noun}", "skin <b>disease</b>", "Sofer disease", "scriba", "Andy", "flag 3 disease", "curated:lepra",
            "James", "kelly disease", "pending-james", "Pending James", "pending review",
            "see http://example.com", "HTTPS://example.com", "www.example.com",
            "skin\x00disease", "skin\tdisease", "skin\u202edisease", "skin\u2066disease", "skin\u200edisease"]
        with tempfile.TemporaryDirectory() as tmp:
            edited = Path(tmp) / "swap.json"
            with mock.patch.object(build_genesis_pack, "LEVITICUS_LEPRA_PEOPLE", edited):
                for noun in bad:
                    with self.subTest(noun=noun):
                        edited.write_text(json.dumps(swap), encoding="utf-8")
                        if noun is not None:
                            with self.assertRaises(ValueError):
                                build_genesis_pack.lepra_people_primaries(noun)
                        edited.write_text(json.dumps({**swap, "noun": noun}), encoding="utf-8")
                        with self.assertRaises(ValueError):
                            build_genesis_pack.lepra_people_primaries()
        self.assertEqual("skin disease", build_genesis_pack.lepra_people_primaries(" skin disease ")["curated:lepra_people_lepra"])
        for noun in ("www disease", "http disease", "Jamesson disease"):
            self.assertEqual(noun, build_genesis_pack.lepra_people_primaries(noun)["curated:lepra_people_lepra"])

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
        self.assertEqual((858, 13809, 4662, 0), (report["verses"], report["tokens"], report["scribaTokens"], report["glossStubTokens"]))


if __name__ == "__main__":
    unittest.main()
