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
            text = eng[key]
            for fixes in build_genesis_pack.DOUAY_FIXES["Lev"]:
                text = build_genesis_pack.douay_fixed(*key, text, fixes)
            self.assertEqual(text, verse["english"]["text"])
            self.assertEqual(eng[key] == text, not any(key in fixes for fixes in build_genesis_pack.DOUAY_FIXES["Lev"]), key)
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
        by_ref = {(v["id"], i): w for v in LEVITICUS["verses"] for i, w in enumerate(v["words"])}
        tokens = scriba_tokens()
        self.assertEqual(4662, len(tokens))
        tokens_on_earlier_ids = 0
        for ref, row in tokens.items():
            w = by_ref[ref]
            gloss = GLOSSES[w["glossId"]]
            self.assertIn(w["la"], row["surfaceForms"], ref)
            self.assertEqual(row["proposedPrimary"], gloss["primary"], ref)
            if gloss["source"] in (
                build_genesis_pack.LEVITICUS_SOURCE, build_genesis_pack.LEVITICUS_HEBREW_SOURCE,
            ):
                self.assertEqual(row["note"] or scriba_v0119.NOTE, gloss["note"], ref)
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

    def test_no_leviticus_gloss_awaits_a_ruling(self):
        rows = scriba_rows()
        self.assertEqual(2133, len(rows))
        self.assertEqual({"final"}, {r["status"] for r in rows})
        self.assertEqual([], [gid for gid, g in GLOSSES.items() if "awaiting" in g["source"]])
        self.assertEqual(frozenset({"final"}), build_genesis_pack.LEVITICUS_ROW_STATUSES)
        shipped = {(v["id"], i): w["glossId"] for v in LEVITICUS["verses"] for i, w in enumerate(v["words"])}
        self.assertEqual("they should profane", GLOSSES[shipped[("Lev.22.2", 18)]]["primary"])
        self.assertEqual("you (pl.) should serve", GLOSSES[shipped[("Lev.26.13", 11)]]["primary"])
        for key in ("ne_purpose_lev", "ne_command_lev", "ne_jussive_lev", "ne_indirect_lev", "ne_caution_lev"):
            self.assertIn(f"curated:{key}", {r["glossKey"] for r in rows})
        report = json.loads((ROOT / "reports" / "pack_leviticus.json").read_text(encoding="utf-8"))
        self.assertEqual(2133, report["scribaRows"])
        self.assertNotIn("pendingJamesTokens", report)

    def test_the_build_refuses_any_row_status_but_final(self):
        for status in ("draft", "pending-james"):
            data = json.loads(build_genesis_pack.LEVITICUS_SCRIBA_FINAL.read_text(encoding="utf-8"))
            data["rows"][0]["status"] = status
            with tempfile.TemporaryDirectory() as tmp:
                edited = Path(tmp) / "final.json"
                edited.write_text(json.dumps(data), encoding="utf-8")
                with mock.patch.object(build_genesis_pack, "LEVITICUS_SCRIBA_FINAL", edited):
                    with self.subTest(status=status), self.assertRaisesRegex(ValueError, status):
                        build_genesis_pack.leviticus_scriba_glosses({})

    def test_lepra_people_text_is_validated_at_build_time(self):
        bad = ["", None, "   ", " leprosy", "leprosy ", "[~leprosy]", "{leprosy}", "leprosy <b>x</b>", "Sofer leprosy", "scriba", "Andy", "flag 3 leprosy", "curated:lepra",
            "James", "kelly leprosy", "pending-james", "Pending James", "pending review", "pending-review", "pending_review", "pending\treview", "pending  review",
            "pending\u00a0review", "see http://example.com", "HTTPS://example.com", "www.example.com",
            "leprosy (tsara'at)", "of leprosy (Tsara'at)", "person with leprosy", "Person With Leprosy",
            "lepro\x00sy", "lepro\tsy", "lepro\nsy", "lepro\x85sy", "lepro\u202esy", "lepro\u2066sy", "lepro\u200esy", "lepro\u061csy",
            "lepro\u200bsy", "lepro\ufeffsy", "lepro\u00adsy", "lepro\u2060sy", "lepro\u00a0sy", "lepro\u2028sy", "lepro\u2029sy",
            "lepro\u2003sy", "lepro\u202fsy", "lepro\u3000sy", "lepro\u2009sy", "lepro\ue000sy", "lepro\ud7a4sy", "lepro\uffffsy", "lepro\ud800sy",
            "person  with leprosy", "person with  leprosy", "person with the leprosy", "Person With The Leprosy", "person\u00a0with leprosy",
            "leprosy (tsara\u2019at)", "leprosy (tsara\u2018at)", "leprosy (tsara\u02bcat)", "leprosy (tsara\u00b4at)", "leprosy (tsara`at)",
            "leprosy (tsara'at )", "leprosy ( tsara'at)", "leprosy (tsaraat)",
            "skin disease", "of skin disease", "Skin  Disease", "skin\u00a0disease",
            "skin-disease", "Skin/Disease", "skin_disease", "\uff33\uff2b\uff29\uff2e disease", "SKIN DISEASE",
            "person-with-leprosy", "person w/ leprosy", "person w/leprosy", "Person_With_The_Leprosy", "person/with/leprosy",
            "leprosy (Tzaraat)", "leprosy (tsaraat)", "leprosy (tsaraath)", "leprosy (tsa-ra'at)", "leprosy (TSARA'AT)",
            "leprosy (tza\u2019ra\u2019at)", "leprosy (\uff54\uff53\uff41\uff52\uff41\uff41\uff54)",
            "skin dis'ease", "skin dis\u2019ease", "skin dis\u2018ease", "skin dis\u02bcease", "skin dis\u00b4ease", "skin dis\x60ease", "skin dis\u2032ease", "skin dis\uff07ease",
            "person with lep'rosy", "person with lep\u2019rosy", "per\u2019son with leprosy", "per'son w/ lep'rosy",
            "skin dis\u02b9ease", "skin dis\u2035ease", "skin dis\u02bfease", "skin dis\u0301ease", "skin dis\u2033ease", "skin dis\uff40ease",
            "skin dis\u2034ease", "skin dis\u2036ease", "skin dis\u2037ease", "skin dis\u00abease", "skin dis\u2039ease",
            "person with lep\u02b9rosy", "person with lep\u0301rosy", "per\u2035son with leprosy", "leprosy (tsara\u02b9at)", "leprosy (tsara\u0301at)"]
        for text in bad:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    build_genesis_pack.lepra_gloss(text)
        with self.assertRaises(ValueError) as raised:
            build_genesis_pack.lepra_gloss("person with leprosy")
        sources = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
        for fact in ("James Kelly", "Dec 14, 2026", "9:28", "9:35", "Mahomes"):
            self.assertIn(fact, build_genesis_pack.LEPRA_RULING)
            self.assertIn(fact, str(raised.exception))
            self.assertIn(fact, sources)
        for text in ("leprosy", "of leprosy", "leprous", "of the leprous person", "afflicted", "www disease", "http leprosy", "Jamesson", "pendingreview", "pending leprosy",
                     "Hebrew check: no tsara'at word stands behind this Latin word", "skin", "with leprosy", "(leprosy)"):
            self.assertEqual(text, build_genesis_pack.lepra_gloss(text))

    def test_any_mark_that_is_not_a_letter_digit_or_space_cannot_hide_a_ruled_out_wording(self):
        marks = ["\u05f3", "\u05f4", "\u055a", "\u201a", "\u201e", "\ua78b", "\ua78c", "\u02f4", "\u1fbd"]
        for mark in marks:
            for text in (f"skin dis{mark}ease", f"person with lep{mark}rosy", f"per{mark}son w/ leprosy", f"leprosy (tsara{mark}at)"):
                with self.subTest(text=text), self.assertRaises(ValueError):
                    build_genesis_pack.lepra_gloss(text)
        for text in ("PERSON WITH LEPROSY", "Person With The Leprosy", "SKIN DIS\u05f3EASE", "Skin Dis\u05f3ease", "Skin Disease", "Person With Leprosy"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                build_genesis_pack.lepra_gloss(text)
        for text in ("LEPROUS", "Leprous", "OF LEPROSY"):
            self.assertEqual(text, build_genesis_pack.lepra_gloss(text))
        old_list = "'\u2018\u2019\u02bc\u02bb\u00b4`\u2032\u2033\u2035\uff07\uff40"
        self.assertFalse(set(marks) & set(old_list))

    def test_the_build_refuses_a_lepra_people_row_with_ruled_out_wording(self):
        for field, text in (("proposedPrimary", "leprosy (tsara'at)"), ("proposedPrimary", "person with leprosy"), ("proposedPrimary", "skin disease"), ("note", "Hebrew check: leprosy (tsara'at)")):
            data = json.loads(build_genesis_pack.LEVITICUS_SCRIBA_FINAL.read_text(encoding="utf-8"))
            row = next(r for r in data["rows"] if r["glossKey"] == "curated:lepra_people_lepra")
            row[field] = text
            with tempfile.TemporaryDirectory() as tmp:
                edited = Path(tmp) / "final.json"
                edited.write_text(json.dumps(data), encoding="utf-8")
                with mock.patch.object(build_genesis_pack, "LEVITICUS_SCRIBA_FINAL", edited):
                    with self.subTest(field=field, text=text), self.assertRaises(ValueError):
                        build_genesis_pack.leviticus_scriba_glosses({})

    def test_earlier_books_keep_their_gloss_entries(self):
        for w in words(GENESIS) + words(EXODUS):
            self.assertNotIn("Leviticus", GLOSSES[w["glossId"]]["source"], w["glossId"])

    def test_lepra_on_people_ships_scribas_leprosy_wording(self):
        expected = {
            "curated:lepra_people_lepra": "leprosy",
            "curated:lepra_people_lepra_tsaraat": "leprosy",
            "curated:lepra_people_lepram": "leprosy",
            "curated:lepra_people_lepram_tsaraat": "leprosy",
            "curated:lepra_people_leprae": "of leprosy",
            "curated:lepra_people_leprae_tsaraat": "of leprosy",
            "curated:lepra_people_leprosus": "leprous",
            "curated:lepra_people_leprosus_tsaraat": "leprous",
            "curated:lepra_people_leprosi_tsaraat": "of the leprous person",
            "curated:lepra_people_related_maculatus_tsaraat": "afflicted",
        }
        rows = [r for r in scriba_rows() if r["swapGroup"].startswith("lepra_people")]
        refs = {(f"Lev.{ref.split('#')[0]}", int(ref.split("#")[1])) for r in rows for ref in r["tokenRefs"].split()}
        shipped = {(v["id"], i): w["glossId"] for v in LEVITICUS["verses"] for i, w in enumerate(v["words"])}
        self.assertEqual(expected, {r["glossKey"]: r["proposedPrimary"] for r in rows})
        self.assertEqual(expected, {gid: GLOSSES[gid]["primary"] for gid in expected})
        self.assertEqual(30, len(refs))
        self.assertEqual(set(expected), {shipped[ref] for ref in refs})
        self.assertEqual(set(), {ref for ref, gid in shipped.items() if gid in expected} - refs)
        self.assertEqual({"final"}, {r["status"] for r in rows})
        for gid in expected:
            text = " ".join(filter(None, [GLOSSES[gid]["primary"], GLOSSES[gid].get("note"), *GLOSSES[gid]["senses"], GLOSSES[gid].get("definition")]))
            self.assertIsNone(re.search(r"(?i)\(tsara'at\)|person with leprosy|skin disease", text), gid)

    def test_every_book_declares_its_pack_version(self):
        self.assertEqual(list(build_genesis_pack.BOOK_VERSIONS), [b["osis"] for b in CATALOG["books"]])
        self.assertEqual(
            {"Gen": "0.1.24-poc", "Exo": "0.1.24-poc", "Lev": "0.1.24-poc", "Num": "0.1.24-poc", "Deut": "0.1.25-poc", "Josh": "0.1.26-poc", "Judg": "0.1.27-poc", "Ruth": "0.1.28-poc", "1Sam": "0.1.29-poc", "2Sam": "0.1.30-poc", "1Kgs": "0.1.31-poc", "2Kgs": "0.1.32-poc", "1Chr": "0.1.33-poc", "2Chr": "0.1.34-poc", "Ezra": "0.1.35-poc", "Neh": "0.1.36-poc", "Tob": "0.1.37-poc", "Jdt": "0.1.38-poc", "Esth": "0.1.39-poc", "Job": "0.1.40-poc", "Ps": "0.1.41-poc", "Prov": "0.1.42-poc", "Eccl": "0.1.43-poc", "Song": "0.1.44-poc", "Wis": "0.1.45-poc", "Sir": "0.1.46-poc", "Isa": "0.1.47-poc", "Jer": "0.1.48-poc", "Lam": "0.1.49-poc", "Bar": "0.1.50-poc", "Ezek": "0.1.51-poc", "Dan": "0.1.52-poc", "Hos": "0.1.53-poc", "Joel": "0.1.54-poc", "Amos": "0.1.55-poc", "Obad": "0.1.56-poc", "Jonah": "0.1.57-poc", "Mic": "0.1.58-poc", "Nah": "0.1.59-poc", "Hab": "0.1.60-poc", "Zeph": "0.1.61-poc", "Hag": "0.1.62-poc", "Zech": "0.1.63-poc", "Mal": "0.1.64-poc", "1Macc": "0.1.65-poc", "2Macc": "0.1.66-poc", "Matt": "0.1.67-poc", "Mark": "0.1.67-poc", "Luke": "0.1.68-poc", "John": "0.1.68-poc", "Acts": "0.1.69-poc", "Rom": "0.1.69-poc", "1Cor": "0.1.70-poc", "2Cor": "0.1.70-poc", "Gal": "0.1.70-poc", "Eph": "0.1.71-poc", "Phil": "0.1.71-poc", "Col": "0.1.71-poc", "1Thess": "0.1.71-poc", "2Thess": "0.1.71-poc", "1Tim": "0.1.71-poc", "2Tim": "0.1.71-poc", "Titus": "0.1.71-poc", "Phlm": "0.1.71-poc", "Heb": "0.1.72-poc", "Jas": "0.1.72-poc", "1Pet": "0.1.72-poc", "2Pet": "0.1.72-poc", "1John": "0.1.72-poc", "2John": "0.1.72-poc", "3John": "0.1.72-poc", "Jude": "0.1.72-poc", "Rev": "0.1.73-poc"},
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
