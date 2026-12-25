import gzip
import re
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
PACK_SHA = "f28de1a9907c6b1881dcb9d42c90b0d603a4f46829161b60a7c98fcb0d158fbe"


def load(rel: str):
    return json.loads(gzip.decompress((DATA / rel).read_bytes()))


GLOSSES = load("glosses.json.gz")
EARLIER_BOOKS = ("Gen", "Exo", "Lev", "Num", "Deut", "Josh", "Judg", "Ruth", "1Sam", "2Sam", "1Kgs", "2Kgs", "1Chr", "2Chr", "Ezra", "Neh", "Tob", "Jdt")
EARLIER = [load(f"books/{osis}.json.gz") for osis in EARLIER_BOOKS]
ESTHER = load("books/Esth.json.gz")
CATALOG = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
VERSES = {(v["chapter"], v["verse"]): v for v in ESTHER["verses"]}
TOKENS = {f"{v['chapter']}.{v['verse']}#{i}": w for v in ESTHER["verses"] for i, w in enumerate(v["words"])}
DRBO = {k: t for k, t in B.load_drbo_douay().items() if k.startswith("Esth.")}
ENG = B.parse_douay(B.DOUAY_ESTHER)
SOURCES = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
PINS = (ROOT / "vendor" / "SOURCE_PINS.md").read_text(encoding="utf-8")
FP_EXEMPT_PSUBJ = {
    "4.14#23": "curated:veneris_psubj_esth",
    "9.26#21": "curated:fuerit_psubj_esth",
    "10.3#9": "curated:fuerit_esth",
    "14.17#9": "curated:placuerit_psubj_esth",
}


def words(book):
    return [w for verse in book["verses"] for w in verse["words"]]


def scriba_tokens():
    tokens = {}
    for row in B.esther_rows():
        for ref in row["tokenRefs"].split():
            tokens[ref] = row
    return tokens


def gloss_at(ref: str) -> dict:
    return GLOSSES[TOKENS[ref]["glossId"]]


def in_hebrew_part(ref: str) -> bool:
    c, rest = ref.split(".")
    v = int(rest.split("#")[0])
    return int(c) < 10 or (int(c) == 10 and v <= 3)


class EstherPackTest(unittest.TestCase):
    def test_scriba_file_is_pinned_by_hash_and_row_count(self):
        raw = B.ESTHER_SCRIBA_FINAL.read_bytes()
        self.assertEqual(PACK_SHA, hashlib.sha256(raw).hexdigest())
        self.assertEqual(B.ESTHER_SCRIBA_SHA256, hashlib.sha256(raw).hexdigest())
        self.assertEqual(2396, len(json.loads(raw)["rows"]))
        self.assertEqual(2396, B.ESTHER_SCRIBA_ROWS)
        self.assertIn(B.ESTHER_SCRIBA_SHA256, SOURCES)

    def test_a_tampered_or_unfinished_scriba_file_is_refused(self):
        data = json.loads(B.ESTHER_SCRIBA_FINAL.read_text(encoding="utf-8"))
        data["rows"][0]["proposedPrimary"] += " x"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "final.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            with mock.patch.object(B, "ESTHER_SCRIBA_FINAL", path), self.assertRaises(AssertionError):
                B.esther_rows()
            data["rows"][0]["status"] = "draft"
            path.write_text(json.dumps(data), encoding="utf-8")
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            with mock.patch.object(B, "ESTHER_SCRIBA_FINAL", path), mock.patch.object(B, "ESTHER_SCRIBA_SHA256", digest), self.assertRaises(ValueError):
                B.esther_rows()

    def test_every_token_has_exactly_one_scriba_row_and_ships_its_gloss(self):
        rows = B.esther_rows()
        refs = [ref for row in rows for ref in row["tokenRefs"].split()]
        self.assertEqual(len(refs), len(set(refs)))
        self.assertEqual(5978, len(refs))
        self.assertEqual((16, 275, 5978), (len(ESTHER["chapters"]), len(ESTHER["verses"]), len(words(ESTHER))))
        reviewed = scriba_tokens()
        self.assertEqual(set(TOKENS), set(reviewed))
        for ref, row in reviewed.items():
            w = TOKENS[ref]
            self.assertIn(w["la"], row["surfaceForms"], ref)
            primary, note = B.scriba_row_text(row)
            self.assertEqual(primary, GLOSSES[w["glossId"]]["primary"], ref)
            if note:
                self.assertEqual(note, GLOSSES[w["glossId"]].get("note"), ref)

    def test_every_new_key_carries_the_esth_suffix(self):
        ids = {w["glossId"] for w in words(ESTHER)}
        earlier = {w["glossId"] for b in EARLIER for w in words(b)}
        self.assertEqual(855, len(ids - earlier))
        for gid in ids - earlier:
            self.assertTrue(gid.endswith("_esth") or re.search(r"_esth\d+$", gid), gid)
        self.assertEqual(2396, len(ids))

    def test_every_token_has_a_reviewed_gloss_and_a_phonetic(self):
        for w in words(ESTHER):
            self.assertIn(w["glossId"], GLOSSES)
            self.assertFalse(w["glossId"].startswith("stub:"), w["glossId"])
            self.assertFalse(w["phoneticPending"], w["la"])

    def test_douay_equals_drbo_verse_for_verse(self):
        self.assertEqual({}, B.DOUAY_JOINED.get("Esth", {}))
        self.assertEqual(set(DRBO), {v["id"] for v in ESTHER["verses"]})
        self.assertEqual({}, {v["id"]: v["english"]["text"] for v in ESTHER["verses"] if v["english"]["text"] != DRBO[v["id"]]})
        self.assertEqual((19, 6), tuple(sum(len(f) for f in t.values()) for t in B.DOUAY_FIXES["Esth"]))
        self.assertEqual((19, 4), tuple(len(t) for t in B.DOUAY_FIXES["Esth"]))

    def test_drbo_esther_pages_are_in_the_single_drbo_pin(self):
        raw = B.DRBO_DOUAY.read_bytes()
        self.assertEqual(B.DRBO_DOUAY_SHA256, hashlib.sha256(raw).hexdigest())
        pages = [u for u in json.loads(raw)["pages"] if "/chapter/19" in u]
        self.assertEqual([f"https://www.drbo.org/chapter/19{c:03d}.htm" for c in range(1, 17)], pages)
        for url in pages:
            self.assertIn(f"| {url} | {json.loads(raw)['pages'][url]} |", SOURCES)
        self.assertIn(B.DRBO_DOUAY_SHA256, SOURCES)
        self.assertIn(B.DRBO_DOUAY_SHA256, PINS)
        self.assertEqual(275, len(DRBO))
        self.assertEqual([], sorted((ROOT / "vendor" / "drbo").glob("drbo_douay_*.json")))

    def test_no_remap_and_no_dummy_verses(self):
        self.assertEqual({}, B.DOUAY_SOURCES["Esth"])
        self.assertEqual(set(), set(B.DRBO_RESTORES["Esth"]))
        self.assertEqual(275, len(ENG))
        self.assertFalse([t for t in ENG.values() if "dummy" in t.lower() or "chapter start inserted" in t.lower()])
        for v in ESTHER["verses"]:
            self.assertTrue(v["english"]["text"].strip(), v["id"])
            self.assertFalse(B.DOUAY_PLACEHOLDER.search(v["english"]["text"]), v["id"])
        self.assertIn("Psalms of Solomon", SOURCES)

    def test_catalog_lists_esth_after_jdt(self):
        books = CATALOG["books"]
        self.assertEqual([*EARLIER_BOOKS, "Esth", "Job", "Ps", "Prov", "Eccl", "Song", "Wis", "Sir", "Isa", "Jer", "Lam", "Bar", "Ezek", "Dan", "Hos", "Joel", "Amos", "Obad", "Jonah", "Mic", "Nah", "Hab", "Zeph", "Hag", "Zech", "Mal", "1Macc", "2Macc", "Matt", "Mark", "Luke", "John", "Acts", "Rom", "1Cor", "2Cor", "Gal", "Eph", "Phil", "Col", "1Thess", "2Thess", "1Tim", "2Tim", "Titus", "Phlm", "Heb", "Jas", "1Pet", "2Pet", "1John", "2John", "3John", "Jude", "Rev"], [b["osis"] for b in books])
        book = next(b for b in books if b["osis"] == "Esth")
        self.assertEqual(("Esther", 18, 16, 275, "data/books/Esth.json.gz"), (book["title"], book["order"], book["chapters"], book["verses"], book["assetGz"]))
        self.assertEqual(("0.1.73-poc", "0.1.73-poc", 73, 35809, 0), (B.PACK_VERSION, CATALOG["version"], CATALOG["totals"]["books"], CATALOG["totals"]["verses"], CATALOG["totals"]["glossStubs"]))
        self.assertTrue(CATALOG["navOrder"].endswith("Tobias, Judith, Esther, Job, Psalms, Proverbs, Ecclesiastes, Canticle of Canticles, Wisdom, Ecclesiasticus, Isaias, Jeremias, Lamentations, Baruch, Ezechiel, Daniel, Osee, Joel, Amos, Abdias, Jonas, Micheas, Nahum, Habacuc, Sophonias, Aggeus, Zacharias, Malachias, 1 Machabees, 2 Machabees, Matthew, Mark, Luke, John, Acts, Romans, 1 Corinthians, 2 Corinthians, Galatians, Ephesians, Philippians, Colossians, 1 Thessalonians, 2 Thessalonians, 1 Timothy, 2 Timothy, Titus, Philemon, Hebrews, James, 1 Peter, 2 Peter, 1 John, 2 John, 3 John, Jude, Revelation)"))
        self.assertEqual("0.1.39-poc", ESTHER["meta"]["version"])
        self.assertEqual(("Esth", "Esther"), (ESTHER["meta"]["book"], ESTHER["meta"]["title"]))
        self.assertTrue(all(v["id"] == f"Esth.{v['chapter']}.{v['verse']}" for v in ESTHER["verses"]))
        gradle = (ROOT / "app" / "build.gradle.kts").read_text(encoding="utf-8")
        self.assertIn("versionCode = 74", gradle)
        self.assertIn('versionName = "0.1.73-poc"', gradle)

    def test_future_perfect_tokens_read_will_have_with_the_exact_note(self):
        checked = []
        for row in B.esther_rows():
            if not (re.search(r"fut\. ?perf", row["parse"] or "") or row["note"] == "Future perfect."):
                continue
            for ref in row["tokenRefs"].split():
                checked.append(ref)
                g = gloss_at(ref)
                self.assertIn("will have", g["primary"], ref)
                self.assertEqual("Future perfect.", g["note"], ref)
        self.assertEqual(14, len(checked))
        for ref, gid in FP_EXEMPT_PSUBJ.items():
            g = gloss_at(ref)
            self.assertEqual(gid, g["id"], ref)
            self.assertIn("perf. subj.", g["definition"], ref)
            self.assertNotIn("will have", g["primary"], ref)
        for gid in {w["glossId"] for w in words(ESTHER)}:
            text = json.dumps(GLOSSES[gid], ensure_ascii=False)
            self.assertNotIn("usually uses", text, gid)
            self.assertNotIn("often uses", text, gid)

    def test_no_lepra_tokens_and_no_skin_disease_wording(self):
        self.assertEqual([], [ref for ref, w in TOKENS.items() if "lepr" in w["la"].lower()])
        for gid in {w["glossId"] for w in words(ESTHER)}:
            self.assertNotIn("skin disease", json.dumps(GLOSSES[gid], ensure_ascii=False).lower(), gid)

    def test_hebrew_check_rows_in_the_hebrew_part(self):
        rows = B.esther_rows()
        noted = [r for r in rows if "Hebrew check" in (r["note"] or "")]
        self.assertEqual(35, len(noted))
        refs = [ref for r in noted for ref in r["tokenRefs"].split()]
        self.assertEqual(43, len(refs))
        self.assertTrue(all(in_hebrew_part(ref) for ref in refs))
        self.assertEqual(6, sum(r["hebrewCheck"] == "applied" for r in rows))
        broader = sorted(ref for ref, w in TOKENS.items() if "Latin is broader; Hebrew check:" in (gloss_at(ref).get("note") or ""))
        self.assertEqual(["3.12#22", "3.14#0", "8.13#0", "8.9#29", "9.3#5", "9.3#7"], broader)
        self.assertEqual(("governors", "copy", "and the copy", "and governors", "satraps", "governors"), tuple(gloss_at(r)["primary"] for r in broader))
        self.assertEqual(("favor", "mercy"), (gloss_at("2.9#5")["primary"], gloss_at("2.17#11")["primary"]))
        for ref in ("2.9#5", "2.17#11"):
            self.assertTrue(gloss_at(ref)["note"].startswith("Hebrew check:"), ref)
        hebrew_source = [gid for gid in {w["glossId"] for w in words(ESTHER)} if GLOSSES[gid]["source"] == B.ESTHER_HEBREW_SOURCE]
        self.assertEqual(6, len(hebrew_source))
        self.assertEqual(1773, sum(g["source"].endswith("Hebrew check") for g in GLOSSES.values()))
        self.assertEqual([], [ref for ref in TOKENS if not in_hebrew_part(ref) and "Hebrew check" in json.dumps(gloss_at(ref), ensure_ascii=False)])

    def test_greek_check_rows_in_the_greek_additions(self):
        rows = B.esther_rows()
        noted = [r for r in rows if "Greek check:" in (r["note"] or "")]
        self.assertEqual(258, len(noted))
        refs = [ref for r in noted for ref in r["tokenRefs"].split()]
        self.assertEqual(258, len(refs))
        self.assertTrue(all(not in_hebrew_part(ref) for ref in refs))
        self.assertEqual(4, sum(r["greekCheck"] == "applied" for r in rows))
        broader = sorted(ref for ref, w in TOKENS.items() if "Latin is broader; Greek check:" in (gloss_at(ref).get("note") or ""))
        self.assertEqual(["10.11#9", "13.17#15", "15.13#10", "16.22#15"], broader)
        self.assertEqual(("day of judgment", "feasting (festivity)", "ordinance (command)", "feasting (festivity)"), tuple(gloss_at(r)["primary"] for r in broader))
        greek_source = [gid for gid in {w["glossId"] for w in words(ESTHER)} if GLOSSES[gid]["source"] == B.ESTHER_GREEK_SOURCE]
        self.assertEqual(4, len(greek_source))
        self.assertEqual(2378, sum("Greek check:" in (g.get("note") or "") for g in GLOSSES.values()))
        self.assertEqual(1058, sum("Greek check" in g["source"] for g in GLOSSES.values()))
        self.assertEqual([], [ref for ref in TOKENS if in_hebrew_part(ref) and "Greek check" in json.dumps(gloss_at(ref), ensure_ascii=False)])

    def test_learner_text_has_no_agent_or_process_words(self):
        ids = {w["glossId"] for w in words(ESTHER)}
        self.assertEqual({}, {gid: user_notes.agent_text_in(GLOSSES[gid]) for gid in ids if user_notes.agent_text_in(GLOSSES[gid])})
        exempt = {
            "curated:scribae_3kgs": ("scribes", "scriba; noun m. nom. pl."),
            "curated:scribis_esth": ("scribes", "scriba; noun m. abl. pl."),
        }
        for gid in ids:
            g = GLOSSES[gid]
            text = " ".join(filter(None, [g["primary"], g.get("note"), g.get("definition"), *g.get("senses", [])]))
            if gid in exempt and (g["primary"], g.get("definition")) == exempt[gid]:
                text = " ".join(filter(None, [g["primary"], g.get("note"), *g.get("senses", [])]))
            self.assertNotRegex(text, user_notes.DRAFT_OR_AGENT_WORDS, gid)
            self.assertNotIn("MY CALL", text, gid)

    def test_the_only_esther_scribe_exemption_is_scribis(self):
        self.assertEqual(
            [("1.19#9", "scribatur"), ("3.12#2", "scribæ"), ("8.8#0", "Scribite"), ("8.9#1", "scribis")],
            sorted((ref, w["la"]) for ref, w in TOKENS.items() if "scrib" in w["la"].lower()),
        )
        self.assertEqual("curated:scribae_3kgs", TOKENS["3.12#2"]["glossId"])
        self.assertEqual("curated:scribis_esth", TOKENS["8.9#1"]["glossId"])
        self.assertEqual({("curated:scribis_esth", "definition"): "scriba; noun m. abl. pl."}, {k: v for k, v in user_notes.AGENT_EXEMPT_FIELDS.items() if "_esth" in k[0]})

    def test_reuse_context_overrides(self):
        for ref, gid, primary in (
            ("2.5#10", "curated:filii_of_the_son", "of the son"),
            ("2.5#12", "curated:filii_of_the_son", "of the son"),
            ("11.2#14", "curated:filii_of_the_son", "of the son"),
            ("11.2#16", "curated:filii_of_the_son", "of the son"),
            ("6.9#21", "curated:voluerit_ezra", "will have wished"),
            ("6.11#23", "curated:voluerit_ezra", "will have wished"),
            ("4.5#1", "curated:athach_esth", "Athach (proper name)"),
            ("1.14#11", "curated:tharsis_esth", "Tharsis (proper name)"),
        ):
            g = gloss_at(ref)
            self.assertEqual((gid, primary), (g["id"], g["primary"]), ref)
        for ref, w in TOKENS.items():
            if w["la"] == "Adar":
                self.assertEqual(("curated:adar_esth", "Adar (proper name)"), (w["glossId"], GLOSSES[w["glossId"]]["primary"]), ref)

    def test_earlier_books_keep_their_gloss_entries(self):
        for b in EARLIER:
            for w in words(b):
                self.assertNotIn("Esther", GLOSSES[w["glossId"]]["source"], w["glossId"])

    def test_proper_name_style_and_no_lowercase_proper_names(self):
        ids = {w["glossId"] for w in words(ESTHER)}
        self.assertEqual([], [gid for gid in ids if re.search(r"\([^()]*\(", GLOSSES[gid]["primary"] + " " + (GLOSSES[gid].get("note") or ""))])
        self.assertEqual([], [gid for gid in ids if "\u2014 proper name" in GLOSSES[gid]["primary"]])
        bad = [ref for ref, w in TOKENS.items() if w["la"][0].islower() and "proper name" in GLOSSES[w["glossId"]]["primary"]]
        self.assertEqual([], bad)


if __name__ == "__main__":
    unittest.main()
