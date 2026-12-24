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

DATA = ROOT / "app" / "src" / "main" / "assets" / "data"


def load(rel: str):
    return json.loads(gzip.decompress((DATA / rel).read_bytes()))


GLOSSES = load("glosses.json.gz")
EARLIER = [load(f"books/{osis}.json.gz") for osis in ("Gen", "Exo", "Lev", "Num")]
DEUTERONOMY = load("books/Deut.json.gz")
CATALOG = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
VERSES = {(v["chapter"], v["verse"]): v for v in DEUTERONOMY["verses"]}
DOUAY = B.parse_douay(B.DOUAY_DEUTERONOMY)
DRBO = B.load_drbo_douay()
SOURCES = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")


def words(book):
    return [w for verse in book["verses"] for w in verse["words"]]


def scriba_tokens():
    tokens = {}
    for row in B.deuteronomy_rows():
        for ref in row["tokenRefs"].split():
            verse, index = ref.split("#")
            tokens[(f"Deut.{verse}", int(index))] = row
    return tokens


def edited_scriba_file(tmp: str, edit) -> Path:
    data = json.loads(B.DEUTERONOMY_SCRIBA_FINAL.read_text(encoding="utf-8"))
    edit(data)
    path = Path(tmp) / "final.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


class DeuteronomyPackTest(unittest.TestCase):
    def test_the_book_code_is_deut(self):
        deut = CATALOG["books"][4]
        self.assertEqual(("Deut", "Deuteronomy", 4, 34, 959), (deut["osis"], deut["title"], deut["order"], deut["chapters"], deut["verses"]))
        self.assertEqual(("data/books/Deut.json", "data/books/Deut.json.gz"), (deut["asset"], deut["assetGz"]))
        self.assertEqual(("Deut", "Deuteronomy"), (DEUTERONOMY["meta"]["book"], DEUTERONOMY["meta"]["title"]))
        self.assertEqual(["Deut"], sorted({v["book"] for v in DEUTERONOMY["verses"]} | {c["book"] for c in DEUTERONOMY["chapters"]}))
        self.assertTrue(all(v["id"] == f"Deut.{v['chapter']}.{v['verse']}" for v in DEUTERONOMY["verses"]))
        self.assertEqual(959, len([k for k in DRBO if k.startswith("Deut.")]))
        self.assertFalse([k for k in DRBO if k.startswith("Deu.")])

    def test_scale(self):
        tokens = words(DEUTERONOMY)
        self.assertEqual((34, 959, 18560), (len(DEUTERONOMY["chapters"]), len(VERSES), len(tokens)))
        self.assertEqual(4466, len({w["lemmaId"] for w in tokens}))
        self.assertEqual(0, sum(w["phoneticPending"] for w in tokens))

    def test_every_verse_carries_the_pinned_latin_and_reads_as_drbo_word_for_word(self):
        latin = B.parse_vulgate(B.VULGATE_DEUTERONOMY, "DEU")
        self.assertEqual(sorted(latin), sorted(VERSES))
        for key, verse in VERSES.items():
            self.assertEqual(latin[key], verse["latin"], key)
            self.assertEqual(DRBO[verse["id"]], verse["english"]["text"], key)

    def test_chapters_1_11_and_26_take_their_text_from_the_eng_dra_verse_that_holds_it(self):
        table = B.DEUTERONOMY_DOUAY_SOURCE
        self.assertEqual(78, len(table))
        self.assertEqual({1: 41, 11: 25, 26: 12}, {c: sum(k[0] == c for k in table) for c in (1, 11, 26)})
        for key, src in {(1, 5): (1, 7), (1, 6): (1, 8), (1, 40): (1, 42), (1, 41): (1, 6), (1, 42): (1, 44), (1, 46): (1, 48),
                         (11, 7): (11, 8), (11, 31): (11, 32), (26, 8): (26, 9), (26, 19): (26, 20)}.items():
            self.assertEqual(src, table[key], key)
            self.assertEqual(f"Douay-Rheims Challoner (eng-dra Deut.{src[0]}.{src[1]})", VERSES[key]["english"]["source"], key)
        self.assertTrue(DOUAY[(1, 6)].startswith("l And you answered me"))
        self.assertTrue(VERSES[(1, 41)]["english"]["text"].startswith("And you answered me"))
        for key in ((1, 4), (11, 6), (26, 6), (2, 1), (34, 12)):
            self.assertEqual("Douay-Rheims Challoner (eng-dra)", VERSES[key]["english"]["source"], key)

    def test_curated_restores_are_drbo_verbatim_and_the_only_gaps(self):
        restores = {(1, 43), (11, 32), (26, 7)}
        self.assertEqual(restores, set(B.DRBO_RESTORES["Deut"]))
        self.assertEqual(["Deut.1.43", "Deut.11.32", "Deut.26.7"], [g["vulgate"] for g in DEUTERONOMY["meta"]["gaps"]])
        for key in restores:
            self.assertEqual((DRBO[f"Deut.{key[0]}.{key[1]}"], B.DRBO_RESTORE_SOURCE), (VERSES[key]["english"]["text"], VERSES[key]["english"]["source"]))
        self.assertEqual(3, json.loads((ROOT / "reports" / "pack_deuteronomy.json").read_text(encoding="utf-8"))["metaGaps"])

    def test_douay_fixes_by_category(self):
        fixes = [f for t in B.DOUAY_FIXES["Deut"] for fs in t.values() for f in fs]
        self.assertEqual(84, len(fixes))
        self.assertEqual(82, len(set(B.DEUTERONOMY_DOUAY_FIXES) | set(B.DEUTERONOMY_DOUAY_STYLE_FIXES)))
        style = [f for fs in B.DEUTERONOMY_DOUAY_STYLE_FIXES.values() for f in fs]
        self.assertEqual(10, sum(f[:2] == ("fulfil", "fulfill") for f in style))
        self.assertEqual(13, sum(f[0].endswith(" :") and f[1] == f[0][:-2] + ":" for f in style))
        self.assertEqual({("to morrow", "tomorrow", 1), ("porphirion", "porphyrion", 1)}, {f for f in style if f[1] != "fulfill" and not f[1].endswith(":")})
        self.assertIn(("no,", "nor", 1), B.DEUTERONOMY_DOUAY_FIXES[(14, 1)])
        self.assertEqual("Douay-Rheims Challoner (eng-dra Deut.11.8)", VERSES[(11, 7)]["english"]["source"])
        self.assertIn("the great works of the Lord", VERSES[(11, 7)]["english"]["text"])

    def test_scriba_file_is_pinned_by_hash_and_row_count(self):
        raw = B.DEUTERONOMY_SCRIBA_FINAL.read_bytes()
        self.assertEqual("862731a840dee604bc2f0a05f6292ddf244378c52227961e50f1efb18bd4357a", hashlib.sha256(raw).hexdigest())
        self.assertEqual(B.DEUTERONOMY_SCRIBA_SHA256, hashlib.sha256(raw).hexdigest())
        self.assertEqual(4789, len(json.loads(raw)["rows"]))
        self.assertIn(B.DEUTERONOMY_SCRIBA_SHA256, SOURCES)
        with tempfile.TemporaryDirectory() as tmp:
            edited = edited_scriba_file(tmp, lambda d: d["rows"][0].__setitem__("proposedPrimary", "these"))
            with mock.patch.object(B, "DEUTERONOMY_SCRIBA_FINAL", edited), self.assertRaises(AssertionError):
                B.deuteronomy_rows()

    def test_the_build_refuses_any_row_status_but_final(self):
        for status in ("draft", "pending-james"):
            with tempfile.TemporaryDirectory() as tmp:
                edited = edited_scriba_file(tmp, lambda d: d["rows"][0].__setitem__("status", status))
                digest = hashlib.sha256(edited.read_bytes()).hexdigest()
                with mock.patch.object(B, "DEUTERONOMY_SCRIBA_FINAL", edited), mock.patch.object(B, "DEUTERONOMY_SCRIBA_SHA256", digest):
                    with self.subTest(status=status), self.assertRaisesRegex(ValueError, status):
                        B.deuteronomy_rows()

    def test_every_token_ships_scribas_final_text(self):
        by_ref = {(v["id"], i): w for v in DEUTERONOMY["verses"] for i, w in enumerate(v["words"])}
        reviewed = scriba_tokens()
        self.assertEqual(set(by_ref), set(reviewed))
        self.assertEqual([], [w["la"] for w in by_ref.values() if w["glossId"].startswith("stub:")])
        for ref, row in reviewed.items():
            w = by_ref[ref]
            gloss = GLOSSES[w["glossId"]]
            self.assertIn(w["la"], row["surfaceForms"], ref)
            fixed = B.DEUTERONOMY_GLOSS_FIXES.get(row["glossKey"])
            self.assertEqual(fixed[1] if fixed and row["proposedPrimary"] == fixed[0] else row["proposedPrimary"], gloss["primary"], ref)
            if gloss["source"] in (B.DEUTERONOMY_SOURCE, B.DEUTERONOMY_HEBREW_SOURCE):
                self.assertEqual(row["note"] or scriba_v0119.NOTE, gloss["note"], ref)
                self.assertEqual(row["hebrewCheck"] == "applied", gloss["source"] == B.DEUTERONOMY_HEBREW_SOURCE, ref)
            else:
                self.assertIn(row["note"] or None, (None, gloss["note"]), ref)
        self.assertEqual(87, sum(g["source"] == B.DEUTERONOMY_HEBREW_SOURCE for g in GLOSSES.values()))

    def test_no_deuteronomy_token_reuses_a_verse_bound_hebrew_check_gloss(self):
        self.assertIn(B.NUMBERS_HEBREW_SOURCE, B.VERSE_BOUND_SOURCES)
        earlier_bound = B.VERSE_BOUND_SOURCES - {B.DEUTERONOMY_HEBREW_SOURCE}
        self.assertEqual([], [w["glossId"] for w in words(DEUTERONOMY) if GLOSSES[w["glossId"]]["source"] in earlier_bound])
        hebrew = {"source": B.NUMBERS_HEBREW_SOURCE, "primary": "plains", "note": None}
        self.assertEqual("curated:new", B.scriba_row_id("curated:new", "curated:old", "plains", None, {"curated:old": hebrew}, set(), "_deut"))
        self.assertEqual("curated:old_deut", B.scriba_row_id("curated:old", None, "plains", None, {"curated:old": hebrew}, set(), "_deut"))

    def test_a_deuteronomy_key_that_names_an_earlier_id_ships_under_the_deut_suffix(self):
        suffixed = sorted(gid for gid in GLOSSES if gid.endswith("_deut"))
        self.assertEqual(["curated:animis_deut", "curated:caelorum_deut", "curated:eras_deut", "curated:illae_deut",
                          "curated:possidendam_deut", "curated:stellae_deut", "curated:tenebrarum_deut", "curated:terrarum_deut"], suffixed)
        used = {w["glossId"] for w in words(DEUTERONOMY)}
        self.assertTrue(set(suffixed) <= used)
        self.assertEqual([], [gid for gid in used - {w["glossId"] for b in EARLIER for w in words(b)} if gid.endswith("_num")])

    def test_every_possidendam_in_deuteronomy_reads_to_possess_to_be_possessed(self):
        found = {(v["id"], i): w["glossId"] for v in DEUTERONOMY["verses"] for i, w in enumerate(v["words"]) if w["la"].lower() == "possidendam"}
        self.assertEqual(13, len(found))
        self.assertEqual({("Deut.19.10", 14), ("Deut.24.4", 28), ("Deut.29.8", 6)}, {k for k, gid in found.items() if gid == "curated:possidendam_to_possess_as_hc"})
        self.assertEqual({("Deut.6.1", 23), ("Deut.11.10", 5), ("Deut.19.14", 23), ("Deut.23.20", 26), ("Deut.26.1", 10),
                          ("Deut.28.21", 12), ("Deut.28.63", 26), ("Deut.30.16", 30), ("Deut.30.18", 16), ("Deut.32.47", 24)},
                         {k for k, gid in found.items() if gid == "curated:possidendam_deut"})
        self.assertEqual({"to possess (to be possessed)"}, {GLOSSES[gid]["primary"] for gid in found.values()})
        self.assertEqual("to possess (as a possession)", GLOSSES["curated:possidendam"]["primary"])
        self.assertNotIn("curated:possidendam", {w["glossId"] for w in words(DEUTERONOMY)})

    def test_lepra_reads_leprosy_on_people(self):
        found = {(v["id"], i): GLOSSES[w["glossId"]]["primary"] for v in DEUTERONOMY["verses"] for i, w in enumerate(v["words"]) if "lepr" in w["la"].lower()}
        self.assertEqual({("Deut.17.8", 16): "leprosy", ("Deut.17.8", 18): "leprosy", ("Deut.24.8", 5): "of leprosy"}, found)
        for gid in {w["glossId"] for w in words(DEUTERONOMY)}:
            g = GLOSSES[gid]
            text = " ".join(filter(None, [g["primary"], g.get("note"), *g["senses"], g.get("definition")]))
            self.assertFalse(B.lepra_ruled_out(text), gid)
        for banned in ("skin disease", "Person With Leprosy", "SKIN DISEASE (tsara'at)"):
            with tempfile.TemporaryDirectory() as tmp:
                edited = edited_scriba_file(tmp, lambda d: [r.__setitem__("proposedPrimary", banned) for r in d["rows"] if r["glossKey"] == "curated:leprae"])
                digest = hashlib.sha256(edited.read_bytes()).hexdigest()
                with mock.patch.object(B, "DEUTERONOMY_SCRIBA_FINAL", edited), mock.patch.object(B, "DEUTERONOMY_SCRIBA_SHA256", digest):
                    with self.subTest(banned=banned), self.assertRaises(ValueError):
                        B.deuteronomy_scriba_glosses({})

    def test_earlier_books_keep_their_gloss_entries(self):
        for book in EARLIER:
            for w in words(book):
                self.assertNotIn("Deuteronomy", GLOSSES[w["glossId"]]["source"], w["glossId"])

    def test_versions(self):
        self.assertEqual("0.1.25-poc", DEUTERONOMY["meta"]["version"])
        self.assertEqual("0.1.50-poc", B.PACK_VERSION)
        self.assertEqual(["0.1.24-poc"] * 4, [book["meta"]["version"] for book in EARLIER])
        self.assertEqual(("0.1.50-poc", 30, 23517, 0), (CATALOG["version"], CATALOG["totals"]["books"], CATALOG["totals"]["verses"], CATALOG["totals"]["glossStubs"]))
        gradle = (ROOT / "app" / "build.gradle.kts").read_text(encoding="utf-8")
        self.assertIn("versionCode = 51", gradle)
        self.assertIn('versionName = "0.1.50-poc"', gradle)


if __name__ == "__main__":
    unittest.main()
