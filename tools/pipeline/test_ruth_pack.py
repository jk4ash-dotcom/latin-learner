import gzip
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "pipeline"))
import build_genesis_pack as B
import scriba_v0119
import user_notes

DATA = ROOT / "app" / "src" / "main" / "assets" / "data"


def load(rel: str):
    return json.loads(gzip.decompress((DATA / rel).read_bytes()))


GLOSSES = load("glosses.json.gz")
EARLIER = [load(f"books/{osis}.json.gz") for osis in ("Gen", "Exo", "Lev", "Num", "Deut", "Josh", "Judg")]
DRBO = {k: t for k, t in B.load_drbo_douay().items() if k.startswith("Ruth.")}
RUTH = load("books/Ruth.json.gz")
CATALOG = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
VERSES = {(v["chapter"], v["verse"]): v for v in RUTH["verses"]}
LATIN = B.parse_vulgate(B.VULGATE_RUTH, "RUT")
ENG = B.parse_douay(B.DOUAY_RUTH)


def words(book):
    return [w for verse in book["verses"] for w in verse["words"]]


def scriba_tokens():
    tokens = {}
    for row in B.ruth_rows():
        for ref in row["tokenRefs"].split():
            verse, index = ref.split("#")
            tokens[(f"Ruth.{verse}", int(index))] = row
    return tokens


def edited_scriba_file(tmp: str, edit) -> Path:
    data = json.loads(B.RUTH_SCRIBA_FINAL.read_text(encoding="utf-8"))
    edit(data)
    path = Path(tmp) / "final.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


class RuthPackTest(unittest.TestCase):
    def test_the_book_code_is_ruth_and_it_follows_judges(self):
        self.assertEqual(["Gen", "Exo", "Lev", "Num", "Deut", "Josh", "Judg", "Ruth"], [b["osis"] for b in CATALOG["books"]][:8])
        ruth = CATALOG["books"][7]
        self.assertEqual(("Ruth", "Ruth", 7, 4, 85), (ruth["osis"], ruth["title"], ruth["order"], ruth["chapters"], ruth["verses"]))
        self.assertEqual(("data/books/Ruth.json", "data/books/Ruth.json.gz"), (ruth["asset"], ruth["assetGz"]))
        self.assertEqual(("Ruth", "Ruth"), (RUTH["meta"]["book"], RUTH["meta"]["title"]))
        self.assertEqual(["Ruth"], sorted({v["book"] for v in RUTH["verses"]} | {c["book"] for c in RUTH["chapters"]}))
        self.assertTrue(all(v["id"] == f"Ruth.{v['chapter']}.{v['verse']}" for v in RUTH["verses"]))

    def test_scale(self):
        tokens = words(RUTH)
        self.assertEqual((4, 85, 1792), (len(RUTH["chapters"]), len(VERSES), len(tokens)))
        self.assertEqual([22, 23, 18, 22], [sum(c == ch for c, _ in VERSES) for ch in (1, 2, 3, 4)])
        self.assertEqual(823, len({w["lemmaId"] for w in tokens}))
        self.assertEqual(0, sum(w["phoneticPending"] for w in tokens))
        self.assertEqual([], [w["la"] for w in tokens if w["glossId"].startswith("stub:")])

    def test_every_verse_carries_the_pinned_latin(self):
        self.assertEqual(sorted(LATIN), sorted(VERSES))
        for key, verse in VERSES.items():
            self.assertEqual(LATIN[key], verse["latin"], key)
            self.assertEqual(B.tokenize_latin(LATIN[key]), [w["la"] for w in verse["words"]], key)

    def test_ruth_2_19_reads_today_as_drbo(self):
        self.assertEqual({(2, 19): (("to day", "today", 1),)}, B.RUTH_DOUAY_FIXES)
        self.assertEqual((B.RUTH_DOUAY_FIXES,), B.DOUAY_FIXES["Ruth"])
        self.assertIn("gleaned to day,", ENG[(2, 19)])
        self.assertIn("gleaned today,", VERSES[(2, 19)]["english"]["text"])
        self.assertNotIn("to day", VERSES[(2, 19)]["english"]["text"])
        for key, verse in VERSES.items():
            if key != (2, 19):
                self.assertEqual(ENG[key], verse["english"]["text"], key)
        self.assertEqual([], RUTH["meta"]["gaps"])

    def test_ruth_english_equals_the_drbo_pin_verse_for_verse(self):
        raw = B.DRBO_DOUAY.read_bytes()
        self.assertEqual(B.DRBO_DOUAY_SHA256, hashlib.sha256(raw).hexdigest())
        pages = [u for u in json.loads(raw)["pages"] if "/chapter/08" in u]
        self.assertEqual([f"https://www.drbo.org/chapter/0800{c}.htm" for c in range(1, 5)], pages)
        self.assertEqual(set(DRBO), {v["id"] for v in RUTH["verses"]})
        self.assertEqual(85, len(DRBO))
        self.assertEqual({}, {v["id"]: v["english"]["text"] for v in RUTH["verses"] if v["english"]["text"] != DRBO[v["id"]]})
        self.assertEqual(DRBO["Ruth.2.19"], VERSES[(2, 19)]["english"]["text"])
        for v in RUTH["verses"]:
            self.assertNotIn("dummy", v["english"]["text"].lower(), v["id"])

    def test_scriba_file_is_pinned_by_hash_and_row_count(self):
        raw = B.RUTH_SCRIBA_FINAL.read_bytes()
        self.assertEqual("1205dbd9b3ac48fc986e3a2bbe9f97579a35401743aa7eb7ffaef7066510d53f", hashlib.sha256(raw).hexdigest())
        self.assertEqual(B.RUTH_SCRIBA_SHA256, hashlib.sha256(raw).hexdigest())
        self.assertEqual(950, B.RUTH_SCRIBA_ROWS)
        self.assertEqual(950, len(json.loads(raw)["rows"]))
        refs = [ref for row in json.loads(raw)["rows"] for ref in row["tokenRefs"].split()]
        self.assertEqual((1792, 1792), (len(refs), len(set(refs))))
        with tempfile.TemporaryDirectory() as tmp:
            edited = edited_scriba_file(tmp, lambda d: d["rows"][0].__setitem__("proposedPrimary", "these"))
            with mock.patch.object(B, "RUTH_SCRIBA_FINAL", edited), self.assertRaises(AssertionError):
                B.ruth_rows()

    def test_the_build_refuses_any_row_status_but_final(self):
        for status in ("draft", "pending"):
            with tempfile.TemporaryDirectory() as tmp:
                edited = edited_scriba_file(tmp, lambda d: d["rows"][0].__setitem__("status", status))
                digest = hashlib.sha256(edited.read_bytes()).hexdigest()
                with mock.patch.object(B, "RUTH_SCRIBA_FINAL", edited), mock.patch.object(B, "RUTH_SCRIBA_SHA256", digest):
                    with self.subTest(status=status), self.assertRaisesRegex(ValueError, status):
                        B.ruth_rows()

    def test_every_token_ships_its_final_gloss(self):
        by_ref = {(v["id"], i): w for v in RUTH["verses"] for i, w in enumerate(v["words"])}
        reviewed = scriba_tokens()
        self.assertEqual(set(by_ref), set(reviewed))
        for ref, row in reviewed.items():
            w = by_ref[ref]
            gloss = GLOSSES[w["glossId"]]
            self.assertIn(w["la"], row["surfaceForms"], ref)
            self.assertEqual(row["proposedPrimary"], gloss["primary"], ref)
            if w["glossId"] == "curated:reliqueris_rut":
                self.assertEqual(("Ruth.2.11", 17), ref)
                self.assertEqual("Future perfect.", gloss["note"], ref)
            elif gloss["source"] in (B.RUTH_SOURCE, B.RUTH_HEBREW_SOURCE):
                self.assertEqual(row["note"] or scriba_v0119.NOTE, gloss["note"], ref)
                self.assertEqual(row["hebrewCheck"] == "applied", gloss["source"] == B.RUTH_HEBREW_SOURCE, ref)
            else:
                self.assertIn(row["note"] or None, (None, gloss["note"]), ref)

    def test_one_row_per_form_per_id_and_the_parse_fixes_have_their_own_ids(self):
        forms = {}
        for row in B.ruth_rows():
            forms.setdefault(row["glossKey"], set()).add(row["surface"])
        self.assertEqual({}, {k: v for k, v in forms.items() if len(v) > 1})
        by_ref = {(v["id"], i): w for v in RUTH["verses"] for i, w in enumerate(v["words"])}
        expect = {
            ("Ruth.1.5", 14): ("curated:marito_rut", "of husband", "noun m. abl. sg."),
            ("Ruth.1.13", 28): ("curated:manus_hand_rut", "hand", "noun f. nom. sg."),
            ("Ruth.2.2", 16): ("curated:manus_hands_rut", "hands", "noun f. acc. pl."),
            ("Ruth.2.11", 13): ("curated:viri_ofhusband_rut", "of husband", "noun m. gen. sg."),
            ("Ruth.2.13", 18): ("curated:ancillae_rut", "of handmaid", "noun f. gen. sg."),
            ("Ruth.4.6", 8): ("curated:familiae_rut", "of family", "noun f. gen. sg."),
            ("Ruth.4.14", 13): ("curated:familiae_rut", "of family", "noun f. gen. sg."),
            ("Ruth.4.17", 2): ("curated:mulieris_women_rut", "women", "noun f. nom. pl. (older spelling -is for -es)"),
        }
        earlier = {w["glossId"] for b in EARLIER for w in words(b)}
        for ref, (gid, primary, parse) in expect.items():
            w = by_ref[ref]
            self.assertEqual(gid, w["glossId"], ref)
            self.assertNotIn(gid, earlier, gid)
            g = GLOSSES[gid]
            self.assertEqual((primary, parse), (g["primary"], g["definition"].split("; ", 1)[1]), ref)
        self.assertEqual("of night", GLOSSES[by_ref[("Ruth.3.14", 7)]["glossId"]]["primary"])
        self.assertEqual("kinsmen (near relatives)", GLOSSES[by_ref[("Ruth.4.7", 8)]["glossId"]]["primary"])

    def test_no_ruth_token_reuses_a_verse_bound_hebrew_check_gloss(self):
        self.assertEqual([], [w["glossId"] for w in words(RUTH) if GLOSSES[w["glossId"]]["source"] in B.VERSE_BOUND_SOURCES])

    def test_earlier_books_keep_their_gloss_entries(self):
        for book in EARLIER:
            for w in words(book):
                self.assertNotIn("Ruth", GLOSSES[w["glossId"]]["source"], w["glossId"])

    def test_no_shipped_gloss_names_an_agent_or_carries_process_wording(self):
        ruth_ids = {w["glossId"] for w in words(RUTH)}
        self.assertEqual({}, {gid: user_notes.agent_text_in(GLOSSES[gid]) for gid in ruth_ids if user_notes.agent_text_in(GLOSSES[gid])})
        self.assertEqual({}, {gid: user_notes.agent_text_in(g) for gid, g in GLOSSES.items() if user_notes.agent_text_in(g)})
        self.assertLessEqual({g["source"] for g in GLOSSES.values() if "Ruth" in g["source"]}, {B.RUTH_SOURCE, B.RUTH_HEBREW_SOURCE})

    def test_versions(self):
        self.assertEqual("0.1.28-poc", RUTH["meta"]["version"])
        self.assertEqual("0.1.69-poc", B.PACK_VERSION)
        self.assertEqual(("0.1.69-poc", 52, 33072, 0), (CATALOG["version"], CATALOG["totals"]["books"], CATALOG["totals"]["verses"], CATALOG["totals"]["glossStubs"]))
        report = json.loads((ROOT / "reports" / "pack_ruth.json").read_text(encoding="utf-8"))
        self.assertEqual((4, 85, 1792, 950, 0), (report["chapters"], report["verses"], report["tokens"], report["scribaRows"], report["glossStubTokens"]))


if __name__ == "__main__":
    unittest.main()
