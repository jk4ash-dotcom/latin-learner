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
import user_notes

DATA = ROOT / "app" / "src" / "main" / "assets" / "data"


def load(rel: str):
    return json.loads(gzip.decompress((DATA / rel).read_bytes()))


GLOSSES = load("glosses.json.gz")
EARLIER = [load(f"books/{osis}.json.gz") for osis in ("Gen", "Exo", "Lev", "Num", "Deut", "Josh")]
JUDGES = load("books/Judg.json.gz")
CATALOG = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
VERSES = {(v["chapter"], v["verse"]): v for v in JUDGES["verses"]}
DRBO = {k: t for k, t in B.load_drbo_douay().items() if k.startswith("Judg.")}
ENG = B.parse_douay(B.DOUAY_JUDGES)
SOURCES = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")


def words(book):
    return [w for verse in book["verses"] for w in verse["words"]]


def scriba_tokens():
    tokens = {}
    for row in B.judges_rows():
        for ref in row["tokenRefs"].split():
            verse, index = ref.split("#")
            tokens[(f"Judg.{verse}", int(index))] = row
    return tokens


def tok(ref: str, form: str, after: str | None = None) -> dict:
    c, v = map(int, ref.split("."))
    ws = VERSES[(c, v)]["words"]
    for i, w in enumerate(ws):
        if w["la"] == form and (after is None or ws[i - 1]["la"] == after):
            return GLOSSES[w["glossId"]]
    raise KeyError((ref, form))


def gloss_of(ref: str, index: int) -> dict:
    c, v = map(int, ref.split("."))
    return GLOSSES[VERSES[(c, v)]["words"][index]["glossId"]]


class JudgesPackTest(unittest.TestCase):
    def test_scriba_file_is_pinned_by_hash_and_row_count(self):
        raw = B.JUDGES_SCRIBA_FINAL.read_bytes()
        self.assertEqual("be6c14c3579e8d6d64cdb1c0450c67af25c554b10888a2ee7a2562b0d16f18ef", hashlib.sha256(raw).hexdigest())
        self.assertEqual(B.JUDGES_SCRIBA_SHA256, hashlib.sha256(raw).hexdigest())
        self.assertEqual(3890, len(json.loads(raw)["rows"]))
        self.assertEqual(3890, B.JUDGES_SCRIBA_ROWS)
        self.assertIn(B.JUDGES_SCRIBA_SHA256, SOURCES)

    def test_a_tampered_or_unfinished_scriba_file_is_refused(self):
        data = json.loads(B.JUDGES_SCRIBA_FINAL.read_text(encoding="utf-8"))
        data["rows"][0]["proposedPrimary"] += " x"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "final.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            with mock.patch.object(B, "JUDGES_SCRIBA_FINAL", path), self.assertRaises(AssertionError):
                B.judges_rows()
            data["rows"][0]["status"] = "draft"
            path.write_text(json.dumps(data), encoding="utf-8")
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            with mock.patch.object(B, "JUDGES_SCRIBA_FINAL", path), mock.patch.object(B, "JUDGES_SCRIBA_SHA256", digest), self.assertRaises(ValueError):
                B.judges_rows()

    def test_every_token_has_exactly_one_scriba_row_and_ships_its_gloss(self):
        rows = B.judges_rows()
        refs = [ref for row in rows for ref in row["tokenRefs"].split()]
        self.assertEqual(len(refs), len(set(refs)))
        self.assertEqual(12696, len(refs))
        self.assertEqual((618, 12696), (len(JUDGES["verses"]), len(words(JUDGES))))
        by_ref = {(v["id"], i): w for v in JUDGES["verses"] for i, w in enumerate(v["words"])}
        reviewed = scriba_tokens()
        self.assertEqual(set(by_ref), set(reviewed))
        for ref, row in reviewed.items():
            w = by_ref[ref]
            self.assertIn(w["la"], row["surfaceForms"], ref)
            self.assertEqual(row["proposedPrimary"], GLOSSES[w["glossId"]]["primary"], ref)

    def test_catalog_lists_judges_after_joshua(self):
        books = CATALOG["books"]
        self.assertEqual(["Gen", "Exo", "Lev", "Num", "Deut", "Josh", "Judg"], [b["osis"] for b in books][:7])
        judg = books[6]
        self.assertEqual(("Judges", 6, 21, 618, "data/books/Judg.json.gz"), (judg["title"], judg["order"], judg["chapters"], judg["verses"], judg["assetGz"]))
        self.assertEqual((50, 31635, 0), (CATALOG["totals"]["books"], CATALOG["totals"]["verses"], CATALOG["totals"]["glossStubs"]))
        self.assertEqual(("0.1.27-poc", "0.1.68-poc", "0.1.26-poc"), (JUDGES["meta"]["version"], CATALOG["version"], EARLIER[-1]["meta"]["version"]))
        self.assertEqual(("Judg", "Judges"), (JUDGES["meta"]["book"], JUDGES["meta"]["title"]))
        self.assertEqual(["Judg"], sorted({v["book"] for v in JUDGES["verses"]} | {c["book"] for c in JUDGES["chapters"]}))
        self.assertTrue(all(v["id"] == f"Judg.{v['chapter']}.{v['verse']}" for v in JUDGES["verses"]))

    def test_every_token_has_a_reviewed_gloss_and_a_phonetic(self):
        for w in words(JUDGES):
            self.assertIn(w["glossId"], GLOSSES)
            self.assertFalse(w["glossId"].startswith("stub:"), w["glossId"])
            self.assertFalse(w["phoneticPending"], w["la"])

    def test_chapters_2_and_6_alignment_and_the_6_10_restore(self):
        self.assertEqual({(2, 23): (2, 29)}, {k: s for k, s in B.JUDGES_DOUAY_SOURCE.items() if k[0] == 2})
        self.assertEqual({(6, v): (6, v + 1) for v in [*range(2, 10), *range(11, 41)]}, {k: s for k, s in B.JUDGES_DOUAY_SOURCE.items() if k[0] == 6})
        self.assertEqual(39, len(B.JUDGES_DOUAY_SOURCE))
        self.assertEqual([(2, 23), (2, 24), (2, 25), (2, 26), (2, 27), (2, 28), (6, 11)], [k for k, t in sorted(ENG.items()) if "dummy" in t.lower()])
        self.assertFalse(set(B.JUDGES_DOUAY_SOURCE.values()) & {(2, 23), (2, 24), (2, 25), (2, 26), (2, 27), (2, 28), (6, 11)})
        self.assertNotIn((6, 2), ENG)
        self.assertEqual("Douay-Rheims Challoner (eng-dra Judg.2.29)", VERSES[(2, 23)]["english"]["source"])
        self.assertEqual("Douay-Rheims Challoner (eng-dra Judg.6.3)", VERSES[(6, 2)]["english"]["source"])
        self.assertEqual("Douay-Rheims Challoner (eng-dra Judg.6.41)", VERSES[(6, 40)]["english"]["source"])
        self.assertNotIn((6, 10), B.JUDGES_DOUAY_SOURCE)
        self.assertEqual({(6, 10)}, set(B.DRBO_RESTORES["Judg"]))
        self.assertEqual((DRBO["Judg.6.10"], B.DRBO_RESTORE_SOURCE), (VERSES[(6, 10)]["english"]["text"], VERSES[(6, 10)]["english"]["source"]))
        self.assertEqual("And I said: I am the Lord your God, fear not the gods of the Amorrhites, in whose land you dwell. And you would not hear my voice.", DRBO["Judg.6.10"])
        self.assertEqual(["Judg.6.10"], [g["vulgate"] for g in JUDGES["meta"]["gaps"]])
        self.assertEqual({"drbo_restore"}, {g["resolution"] for g in JUDGES["meta"]["gaps"]})

    def test_no_dummy_verses_text_ships(self):
        for v in JUDGES["verses"]:
            text = v["english"]["text"]
            self.assertTrue(text.strip(), v["id"])
            self.assertNotIn("dummy", text.lower(), v["id"])
            self.assertFalse(B.DOUAY_PLACEHOLDER.search(text), v["id"])
        self.assertNotIn("dummy verses", json.dumps(JUDGES, ensure_ascii=False).lower())
        for g in (GLOSSES[w["glossId"]] for w in words(JUDGES)):
            self.assertNotIn("dummy", " ".join(filter(None, [g["primary"], g.get("note")])).lower())

    def test_douay_equals_drbo_verse_for_verse(self):
        self.assertEqual(set(DRBO), {v["id"] for v in JUDGES["verses"]})
        self.assertEqual({}, {v["id"]: v["english"]["text"] for v in JUDGES["verses"] if v["english"]["text"] != DRBO[v["id"]]})
        self.assertEqual((19, 6), tuple(sum(len(f) for f in t.values()) for t in B.DOUAY_FIXES["Judg"]))
        self.assertEqual((19, 5), tuple(len(t) for t in B.DOUAY_FIXES["Judg"]))

    def test_the_judges_pages_are_in_the_single_drbo_pin(self):
        raw = B.DRBO_DOUAY.read_bytes()
        self.assertEqual(B.DRBO_DOUAY_SHA256, hashlib.sha256(raw).hexdigest())
        pages = [u for u in json.loads(raw)["pages"] if "/chapter/07" in u]
        self.assertEqual([f"https://www.drbo.org/chapter/07{c:03d}.htm" for c in range(1, 22)], pages)
        self.assertEqual(618, len(DRBO))
        self.assertFalse((ROOT / "vendor" / "drbo" / "drbo_douay_judges.json").exists())

    def test_learner_text_has_no_agent_or_process_words(self):
        ids = {w["glossId"] for w in words(JUDGES)}
        self.assertEqual({}, {gid: user_notes.agent_text_in(GLOSSES[gid]) for gid in ids if user_notes.agent_text_in(GLOSSES[gid])})
        for gid in ids:
            g = GLOSSES[gid]
            text = " ".join(filter(None, [g["primary"], g.get("note"), g.get("definition"), *g.get("senses", [])]))
            self.assertNotRegex(text, r"(?i)\b(scriba|sofer|grammateus|sleuth|draft|proposal|todo|fixme|redraft)\b", gid)

    def test_hebrew_check_rows_carry_the_source_and_a_note(self):
        applied = [r for r in B.judges_rows() if r["hebrewCheck"] == "applied"]
        self.assertTrue(applied)
        for row in applied:
            self.assertIn("Hebrew check", row["note"], row["glossKey"])
        self.assertEqual("devoted to destruction", gloss_of("1.17", next(i for i, w in enumerate(VERSES[(1, 17)]["words"]) if w["la"] == "interfecerunt"))["primary"])
        self.assertTrue(gloss_of("2.6", next(i for i, w in enumerate(VERSES[(2, 6)]["words"]) if w["la"] == "possessionem"))["primary"].startswith("inheritance"))

    def test_line_read_senses(self):
        self.assertEqual("husband", tok("1.14", "vir")["primary"])
        self.assertEqual("husband", tok("19.3", "vir")["primary"])
        self.assertEqual("man", tok("19.22", "virum")["primary"])
        self.assertEqual("to her", tok("19.3", "ei", "reconciliari")["primary"])
        self.assertEqual("ground", tok("6.37", "terra")["primary"])
        self.assertEqual("O Lord", tok("6.15", "domine")["primary"])
        self.assertIn("adonai", tok("6.15", "domine")["note"])
        self.assertEqual("god", tok("11.24", "deus")["primary"])
        for w in words(JUDGES):
            primary = GLOSSES[w["glossId"]]["primary"]
            self.assertNotIn("/", primary, w["glossId"])
            self.assertNotIn(";", primary, w["glossId"])

    def test_divine_name_and_human_lord(self):
        divine = [GLOSSES[w["glossId"]] for w in words(JUDGES) if w["la"] in ("Dominus", "Domini", "Domino", "Dominum", "Domine")]
        dominus = {g["primary"] for g in divine if "adonai" not in (g.get("note") or "")}
        self.assertEqual({"O Lord"}, {g["primary"] for g in divine if "adonai" in (g.get("note") or "")})
        self.assertTrue(dominus)
        self.assertTrue(all("LORD (YHWH)" in g for g in dominus), dominus)
        for w in words(JUDGES):
            g = GLOSSES[w["glossId"]]
            text = " ".join(filter(None, [g["primary"], g.get("note")]))
            self.assertNotRegex(text, r"\b(Yahweh|Jehovah)\b", w["glossId"])
            if "YHWH" in g["primary"]:
                self.assertTrue(w["la"].lower().startswith("domin"), (w["la"], w["glossId"]))

    def test_earlier_books_keep_their_gloss_entries(self):
        for book in EARLIER:
            for w in words(book):
                self.assertNotIn("Judges", GLOSSES[w["glossId"]]["source"], w["glossId"])


if __name__ == "__main__":
    unittest.main()
