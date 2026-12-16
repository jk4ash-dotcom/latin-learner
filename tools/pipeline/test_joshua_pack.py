import gzip
import hashlib
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "pipeline"))
import build_genesis_pack as B
import user_notes

DATA = ROOT / "app" / "src" / "main" / "assets" / "data"


def load(rel: str):
    return json.loads(gzip.decompress((DATA / rel).read_bytes()))


GLOSSES = load("glosses.json.gz")
EARLIER = [load(f"books/{osis}.json.gz") for osis in ("Gen", "Exo", "Lev", "Num", "Deut")]
JOSHUA = load("books/Josh.json.gz")
CATALOG = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
VERSES = {(v["chapter"], v["verse"]): v for v in JOSHUA["verses"]}
DRBO = {k: t for k, t in B.load_drbo_douay().items() if k.startswith("Josh.")}
ENG = B.parse_douay(B.DOUAY_JOSHUA)
SOURCES = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
PINS = (ROOT / "vendor" / "SOURCE_PINS.md").read_text(encoding="utf-8")


def words(book):
    return [w for verse in book["verses"] for w in verse["words"]]


def scriba_tokens():
    tokens = {}
    for row in B.joshua_rows():
        for ref in row["tokenRefs"].split():
            verse, index = ref.split("#")
            tokens[(f"Josh.{verse}", int(index))] = row
    return tokens


def tok(ref: str, form: str) -> dict:
    c, v = map(int, ref.split("."))
    for w in VERSES[(c, v)]["words"]:
        if w["la"] == form:
            return GLOSSES[w["glossId"]]
    raise KeyError((ref, form))


class JoshuaPackTest(unittest.TestCase):
    def test_scriba_file_is_pinned_by_hash_and_row_count(self):
        raw = B.JOSHUA_SCRIBA_FINAL.read_bytes()
        self.assertEqual("49aa961601058b53394fc07ca2a0a590d3882a770b2c02966ebf4693a9affc83", hashlib.sha256(raw).hexdigest())
        self.assertEqual(B.JOSHUA_SCRIBA_SHA256, hashlib.sha256(raw).hexdigest())
        self.assertEqual(3427, len(json.loads(raw)["rows"]))
        self.assertEqual(3427, B.JOSHUA_SCRIBA_ROWS)
        self.assertIn(B.JOSHUA_SCRIBA_SHA256, SOURCES)

    def test_a_tampered_or_unfinished_scriba_file_is_refused(self):
        data = json.loads(B.JOSHUA_SCRIBA_FINAL.read_text(encoding="utf-8"))
        data["rows"][0]["proposedPrimary"] += " x"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "final.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            with mock.patch.object(B, "JOSHUA_SCRIBA_FINAL", path), self.assertRaises(AssertionError):
                B.joshua_rows()
            data["rows"][0]["status"] = "draft"
            path.write_text(json.dumps(data), encoding="utf-8")
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            with mock.patch.object(B, "JOSHUA_SCRIBA_FINAL", path), mock.patch.object(B, "JOSHUA_SCRIBA_SHA256", digest), self.assertRaises(ValueError):
                B.joshua_rows()

    def test_every_token_has_exactly_one_scriba_row_and_ships_its_gloss(self):
        rows = B.joshua_rows()
        refs = [ref for row in rows for ref in row["tokenRefs"].split()]
        self.assertEqual(len(refs), len(set(refs)))
        self.assertEqual(12259, len(refs))
        self.assertEqual((658, 12259), (len(JOSHUA["verses"]), len(words(JOSHUA))))
        by_ref = {(v["id"], i): w for v in JOSHUA["verses"] for i, w in enumerate(v["words"])}
        reviewed = scriba_tokens()
        self.assertEqual(set(by_ref), set(reviewed))
        for ref, row in reviewed.items():
            w = by_ref[ref]
            self.assertIn(w["la"], row["surfaceForms"], ref)
            self.assertEqual(row["proposedPrimary"], GLOSSES[w["glossId"]]["primary"], ref)

    def test_catalog_lists_joshua_after_deuteronomy(self):
        books = CATALOG["books"]
        self.assertEqual(["Gen", "Exo", "Lev", "Num", "Deut", "Josh", "Judg"], [b["osis"] for b in books])
        josh = books[-2]
        self.assertEqual(("Joshua", 5, 24, 658, "data/books/Josh.json.gz"), (josh["title"], josh["order"], josh["chapters"], josh["verses"], josh["assetGz"]))
        self.assertEqual((7, 7122, 0), (CATALOG["totals"]["books"], CATALOG["totals"]["verses"], CATALOG["totals"]["glossStubs"]))
        self.assertEqual(("Josh", "Joshua"), (JOSHUA["meta"]["book"], JOSHUA["meta"]["title"]))
        self.assertEqual(["Josh"], sorted({v["book"] for v in JOSHUA["verses"]} | {c["book"] for c in JOSHUA["chapters"]}))
        self.assertTrue(all(v["id"] == f"Josh.{v['chapter']}.{v['verse']}" for v in JOSHUA["verses"]))

    def test_every_token_has_a_reviewed_gloss_and_a_phonetic(self):
        for w in words(JOSHUA):
            self.assertIn(w["glossId"], GLOSSES)
            self.assertFalse(w["glossId"].startswith("stub:"), w["glossId"])
            self.assertFalse(w["phoneticPending"], w["la"])

    def test_chapter_2_alignment_and_the_2_10_restore(self):
        self.assertEqual(26, max(v for c, v in ENG if c == 2))
        self.assertEqual((2, 11), B.JOSHUA_DOUAY_SOURCE[(2, 9)])
        self.assertEqual({(2, v): (2, v + 2) for v in range(11, 25)}, {k: s for k, s in B.JOSHUA_DOUAY_SOURCE.items() if k[0] == 2 and k[1] != 9})
        self.assertEqual("Douay-Rheims Challoner (eng-dra Josh.2.11)", VERSES[(2, 9)]["english"]["source"])
        self.assertEqual(DRBO["Josh.2.9"], ENG[(2, 11)])
        self.assertNotIn((2, 10), B.JOSHUA_DOUAY_SOURCE)
        self.assertIn((2, 10), B.DRBO_RESTORES["Josh"])
        self.assertEqual((DRBO["Josh.2.10"], B.DRBO_RESTORE_SOURCE), (VERSES[(2, 10)]["english"]["text"], VERSES[(2, 10)]["english"]["source"]))
        self.assertTrue(VERSES[(2, 10)]["english"]["text"].startswith("We have heard that"))
        self.assertNotIn(DRBO["Josh.2.10"], ENG.values())

    def test_2_10_is_restored_because_eng_dra_holds_it_in_two_halves(self):
        self.assertTrue(ENG[(2, 12)].startswith("We have heard that"))
        self.assertTrue(ENG[(2, 10)].startswith("the Lord dried up"))
        whole = DRBO["Josh.2.10"]
        self.assertTrue(whole.startswith(ENG[(2, 12)]))
        self.assertTrue(whole.endswith(ENG[(2, 10)]))
        self.assertNotIn(whole, ENG.values())
        self.assertNotIn((2, 10), B.JOSHUA_DOUAY_SOURCE.values())
        self.assertNotIn((2, 12), B.JOSHUA_DOUAY_SOURCE.values())
        self.assertEqual(whole, B.DRBO_RESTORES["Josh"][(2, 10)])

    def test_chapter_18_alignment_and_the_18_21_restore(self):
        self.assertNotIn((18, 3), ENG)
        self.assertEqual({(18, v): (18, v + 1) for v in [*range(3, 21), *range(22, 29)]}, {k: s for k, s in B.JOSHUA_DOUAY_SOURCE.items() if k[0] == 18})
        self.assertEqual("dummy verses inserted by amos", ENG[(18, 22)])
        self.assertNotIn((18, 21), B.JOSHUA_DOUAY_SOURCE)
        self.assertNotIn((18, 22), B.JOSHUA_DOUAY_SOURCE.values())
        self.assertIn((18, 21), B.DRBO_RESTORES["Josh"])
        self.assertEqual((DRBO["Josh.18.21"], B.DRBO_RESTORE_SOURCE), (VERSES[(18, 21)]["english"]["text"], VERSES[(18, 21)]["english"]["source"]))
        self.assertTrue(VERSES[(18, 21)]["english"]["text"].startswith("And their cities were, Jericho"))
        self.assertEqual(["Josh.2.10", "Josh.18.21"], [g["vulgate"] for g in JOSHUA["meta"]["gaps"]])
        self.assertEqual({"drbo_restore"}, {g["resolution"] for g in JOSHUA["meta"]["gaps"]})

    def test_no_dummy_verses_text_ships(self):
        for v in JOSHUA["verses"]:
            text = v["english"]["text"]
            self.assertTrue(text.strip(), v["id"])
            self.assertNotIn("dummy", text.lower(), v["id"])
            self.assertFalse(B.DOUAY_PLACEHOLDER.search(text), v["id"])
        shipped = json.dumps(JOSHUA, ensure_ascii=False).lower()
        self.assertNotIn("dummy verses", shipped)
        for g in (GLOSSES[w["glossId"]] for w in words(JOSHUA)):
            self.assertNotIn("dummy", " ".join(filter(None, [g["primary"], g.get("note")])).lower())

    def test_douay_equals_drbo_verse_for_verse(self):
        self.assertEqual(set(DRBO), {v["id"] for v in JOSHUA["verses"]})
        self.assertEqual({}, {v["id"]: v["english"]["text"] for v in JOSHUA["verses"] if v["english"]["text"] != DRBO[v["id"]]})
        self.assertEqual((39, 22), tuple(sum(len(f) for f in t.values()) for t in B.DOUAY_FIXES["Josh"]))

    def test_the_joshua_pages_are_in_the_single_drbo_pin(self):
        raw = B.DRBO_DOUAY.read_bytes()
        self.assertEqual(B.DRBO_DOUAY_SHA256, hashlib.sha256(raw).hexdigest())
        pages = [u for u in json.loads(raw)["pages"] if "/chapter/06" in u]
        self.assertEqual([f"https://www.drbo.org/chapter/06{c:03d}.htm" for c in range(1, 25)], pages)
        self.assertEqual(658, len(DRBO))
        self.assertFalse((ROOT / "vendor" / "drbo" / "drbo_douay_joshua.json").exists())

    def test_learner_text_has_no_agent_or_process_words(self):
        ids = {w["glossId"] for w in words(JOSHUA)}
        self.assertEqual({}, {gid: user_notes.agent_text_in(GLOSSES[gid]) for gid in ids if user_notes.agent_text_in(GLOSSES[gid])})
        for gid in ids:
            g = GLOSSES[gid]
            text = " ".join(filter(None, [g["primary"], g.get("note"), g.get("definition"), *g.get("senses", [])]))
            self.assertNotRegex(text, r"(?i)\b(scriba|sofer|grammateus|sleuth|draft|proposal|todo|fixme|redraft)\b", gid)

    def test_line_read_senses(self):
        self.assertEqual("you (pl.) languish", tok("18.3", "marcetis")["primary"])
        self.assertEqual("all (every one)", tok("10.19", "quosque")["primary"])
        self.assertEqual("a second time", tok("5.2", "secundo")["primary"])
        self.assertEqual("both", tok("8.22", "utraque")["primary"])
        self.assertEqual("hindmost", tok("10.19", "extremos")["primary"])
        self.assertEqual("stalks", tok("2.6", "stipula")["primary"])
        self.assertEqual("devoted to destruction", tok("11.12", "delevit")["primary"])
        self.assertEqual("devoted to destruction", tok("11.21", "delevit")["primary"])

    def test_divine_name(self):
        for w in words(JOSHUA):
            g = GLOSSES[w["glossId"]]
            text = " ".join(filter(None, [g["primary"], g.get("note")]))
            self.assertNotRegex(text, r"\b(Yahweh|Jehovah)\b", w["glossId"])
            if "YHWH" in g["primary"]:
                self.assertTrue(w["la"].lower().startswith("domin"), (w["la"], w["glossId"]))

    def test_earlier_books_keep_their_gloss_entries(self):
        for book in EARLIER:
            for w in words(book):
                self.assertNotIn("Joshua", GLOSSES[w["glossId"]]["source"], w["glossId"])


if __name__ == "__main__":
    unittest.main()
