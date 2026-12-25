import copy
import gzip
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "pipeline"))
import build_genesis_pack as B

DATA = ROOT / "app" / "src" / "main" / "assets" / "data"
SOURCES = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
DRBO = B.load_drbo_douay()
PACKS = {osis: json.loads(gzip.decompress((DATA / "books" / f"{osis}.json.gz").read_bytes())) for osis in ("Gen", "Exo", "Lev", "Num", "Deut", "Josh", "Judg", "Ruth", "1Sam", "2Sam", "1Kgs", "2Kgs", "1Chr", "2Chr", "Ezra", "Neh", "Tob", "Jdt", "Esth", "Job", "Ps", "Prov", "Eccl", "Song", "Wis", "Sir", "Isa", "Jer", "Lam", "Bar", "Ezek", "Dan", "Hos", "Joel", "Amos", "Obad", "Jonah", "Mic", "Nah", "Hab", "Zeph", "Hag", "Zech", "Mal", "1Macc", "2Macc", "Matt", "Mark", "Luke", "John", "Acts", "Rom", "1Cor", "2Cor", "Gal", "Eph", "Phil", "Col", "1Thess", "2Thess", "1Tim", "2Tim", "Titus", "Phlm", "Heb", "Jas", "1Pet", "2Pet", "1John", "2John", "3John", "Jude", "Rev")}
CATALOG = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
ENG = {"Gen": B.parse_douay(B.DOUAY), "Exo": B.parse_douay(B.DOUAY_EXODUS), "Lev": B.parse_douay(B.DOUAY_LEVITICUS), "Deut": B.parse_douay(B.DOUAY_DEUTERONOMY), "Josh": B.parse_douay(B.DOUAY_JOSHUA), "Judg": B.parse_douay(B.DOUAY_JUDGES), "Ruth": B.parse_douay(B.DOUAY_RUTH), "1Sam": B.parse_douay(B.DOUAY_FIRST_KINGS), "2Sam": B.parse_douay(B.DOUAY_SECOND_KINGS), "1Kgs": B.parse_douay(B.DOUAY_THIRD_KINGS), "2Kgs": B.parse_douay(B.DOUAY_FOURTH_KINGS), "1Chr": B.parse_douay(B.DOUAY_FIRST_PAR), "2Chr": B.parse_douay(B.DOUAY_SECOND_PAR), "Ezra": B.parse_douay(B.DOUAY_FIRST_ESDRAS), "Neh": B.parse_douay(B.DOUAY_SECOND_ESDRAS), "Tob": B.parse_douay(B.DOUAY_TOBIT), "Jdt": B.parse_douay(B.DOUAY_JUDITH), "Esth": B.parse_douay(B.DOUAY_ESTHER), "Job": B.parse_douay(B.DOUAY_JOB), "Ps": B.parse_douay(B.DOUAY_PSALMS), "Prov": B.parse_douay(B.DOUAY_PROVERBS), "Eccl": B.parse_douay(B.DOUAY_ECCLESIASTES), "Song": B.parse_douay(B.DOUAY_CANTICLE), "Wis": B.parse_douay(B.DOUAY_WISDOM), "Isa": B.parse_douay(B.DOUAY_ISAIAH), "Jer": B.parse_douay(B.DOUAY_JEREMIAH), "Lam": B.parse_douay(B.DOUAY_LAMENTATIONS), "Bar": B.parse_douay(B.DOUAY_BARUCH), "Ezek": B.parse_douay(B.DOUAY_EZEKIEL), "Dan": B.parse_douay(B.DOUAY_DANIEL), "Hos": B.parse_douay(B.DOUAY_HOSEA), "Joel": B.parse_douay(B.DOUAY_JOEL), "Amos": B.parse_douay(B.DOUAY_AMOS), "Obad": B.parse_douay(B.DOUAY_OBADIAH), "Jonah": B.parse_douay(B.DOUAY_JONAH), "Mic": B.parse_douay(B.DOUAY_MICAH), "Nah": B.parse_douay(B.DOUAY_NAHUM), "Hab": B.parse_douay(B.DOUAY_HABAKKUK), "Zeph": B.parse_douay(B.DOUAY_ZEPHANIAH), "Hag": B.parse_douay(B.DOUAY_HAGGAI), "Zech": B.parse_douay(B.DOUAY_ZECHARIAH), "Mal": B.parse_douay(B.DOUAY_MALACHI), "1Macc": B.parse_douay(B.DOUAY_FIRST_MACC), "2Macc": B.parse_douay(B.DOUAY_SECOND_MACC), "Matt": B.parse_douay(B.DOUAY_MATTHEW), "Mark": B.parse_douay(B.DOUAY_MARK), "Luke": B.parse_douay(B.DOUAY_LUKE), "John": B.parse_douay(B.DOUAY_JOHN), "Acts": B.parse_douay(B.DOUAY_ACTS), "Rom": B.parse_douay(B.DOUAY_ROMANS), "1Cor": B.parse_douay(B.DOUAY_FIRST_COR), "2Cor": B.parse_douay(B.DOUAY_SECOND_COR), "Gal": B.parse_douay(B.DOUAY_GALATIANS), "Eph": B.parse_douay(B.DOUAY_EPHESIANS), "Phil": B.parse_douay(B.DOUAY_PHILIPPIANS), "Col": B.parse_douay(B.DOUAY_COLOSSIANS), "1Thess": B.parse_douay(B.DOUAY_FIRST_THESS), "2Thess": B.parse_douay(B.DOUAY_SECOND_THESS), "1Tim": B.parse_douay(B.DOUAY_FIRST_TIM), "2Tim": B.parse_douay(B.DOUAY_SECOND_TIM), "Titus": B.parse_douay(B.DOUAY_TITUS), "Phlm": B.parse_douay(B.DOUAY_PHILEMON), "Heb": B.parse_douay(B.DOUAY_HEBREWS), "Jas": B.parse_douay(B.DOUAY_JAMES), "1Pet": B.parse_douay(B.DOUAY_FIRST_PET), "2Pet": B.parse_douay(B.DOUAY_SECOND_PET), "1John": B.parse_douay(B.DOUAY_FIRST_JOHN), "2John": B.parse_douay(B.DOUAY_SECOND_JOHN), "3John": B.parse_douay(B.DOUAY_THIRD_JOHN), "Jude": B.parse_douay(B.DOUAY_JUDE), "Rev": B.parse_douay(B.DOUAY_REVELATION)}
LEVITICUS_KEPT = {
    (22, 19): ("beeves", "calves"), (22, 21): ("beeves", "calves"), (9, 4): ("to day", "today"), (25, 18): ("fulfil", "fulfill"),
    (3, 14): ("parts :", "parts:"), (8, 12): ("him :", "him:"), (10, 9): ("generations :", "generations:"), (11, 11): ("detestable :", "detestable:"),
    (18, 21): ("God :", "God:"), (19, 33): ("him :", "him:"), (21, 14): ("people :", "people:"), (24, 5): ("loaf :", "loaf:"),
}


RESTORED_OVER_ENG_DRA_TEXT = {("Deut", 1, 43), ("Deut", 26, 7), ("Josh", 2, 10), ("Job", 39, 34), ("Isa", 5, 3), ("Isa", 5, 10), ("Isa", 22, 25), ("Isa", 25, 1), ("Isa", 25, 4), ("Isa", 25, 5), ("Isa", 25, 6), ("Isa", 25, 7), ("Isa", 25, 8), ("Isa", 25, 9), ("Isa", 25, 10), ("Isa", 45, 23), ("Matt", 12, 42), ("John", 15, 1), ("John", 15, 4), ("John", 15, 5), ("John", 15, 7), ("1Thess", 2, 6), ("1Thess", 2, 7), ("1Thess", 5, 5), ("1Thess", 5, 6)}


def verses(osis: str) -> dict[tuple[int, int], dict]:
    return {(v["chapter"], v["verse"]): v for v in PACKS[osis]["verses"]}


def section(title: str) -> str:
    start = SOURCES.index(title)
    return SOURCES[start:SOURCES.index("\n###", start + 1)]


def whole_word(wrong: str, text: str) -> int:
    return len(re.findall(rf"(?<!\w){re.escape(wrong)}(?!\w)", text))


class DouayRestoreTest(unittest.TestCase):
    def test_source_tables_are_the_ones_sources_md_lists(self):
        for title, table, size in (("### Source table, Genesis", B.GENESIS_DOUAY_SOURCE, 148), ("### Source table, 2 Kings", B.SECOND_KINGS_DOUAY_SOURCE, 23), ("### Source table, Exodus", B.EXODUS_DOUAY_SOURCE, 3), ("### Source table, Deuteronomy", B.DEUTERONOMY_DOUAY_SOURCE, 78)):
            rows = re.findall(r"^\| (\d+)\.(\d+) \| (\d+)\.(\d+) \|$", section(title), re.M)
            self.assertEqual(table, {(int(a), int(b)): (int(c), int(d)) for a, b, c, d in rows})
            self.assertEqual(size, len(table))
            self.assertTrue(all(src[0] == key[0] and src != key for key, src in table.items()))
        self.assertEqual({}, B.DOUAY_SOURCES["Lev"])

    def test_each_verse_takes_the_eng_dra_verse_closest_to_drbo_and_restores_have_none(self):
        for osis, eng in ENG.items():
            if osis == "Ps":
                # eng-dra numbers Psalms 10-147 by the Hebrew numbering, so the same-chapter comparison does not apply;
                # test_psalms_pack checks every Psalms verse against drbo.org through the Psalms source tables.
                continue
            chapters = {}
            for (c, k), text in eng.items():
                if text and not text.lower().startswith("dummy"):
                    chapters.setdefault(c, {})[k] = B.douay_tokens(text)
            for (c, v) in verses(osis):
                if (c, v) in B.DOUAY_JOINED.get(osis, {}):
                    continue
                dc, dv = B.DOUAY_DRBO_SOURCES.get(osis, {}).get((c, v), (c, v))
                pinned = B.douay_tokens(DRBO[f"{osis}.{dc}.{dv}"])
                scores = {k: B.douay_overlap(tokens, pinned) for k, tokens in chapters[B.DOUAY_SOURCES[osis].get((c, v), (c, v))[0]].items()}
                if (osis, c, v) in RESTORED_OVER_ENG_DRA_TEXT or (osis, c, v) in (("2Macc", 7, 11), ("2Macc", 13, 18), ("Mark", 9, 43), ("Mark", 9, 47), ("Heb", 11, 14), ("Heb", 11, 15)):
                    continue
                if (c, v) in B.DRBO_RESTORES[osis]:
                    best = max(scores, key=scores.get)
                    owner = next(key for key in verses(osis) if key[0] == c and B.DOUAY_SOURCES[osis].get(key, key) == (c, best))
                    owned = B.douay_overlap(chapters[c][best], B.douay_tokens(DRBO[f"{osis}.{owner[0]}.{owner[1]}"]))
                    self.assertGreater(owned, scores[best], (osis, c, v, owner))
                    continue
                src = B.DOUAY_SOURCES[osis].get((c, v), (c, v))
                self.assertEqual(max(scores.values()), scores[src[1]], (osis, c, v, src))

    def test_restores_are_drbo_verbatim_and_the_only_gaps(self):
        self.assertEqual({"Gen": {(20, 16), (27, 23), (38, 16), (38, 26), (40, 9)}, "Exo": {(9, 21)}, "Lev": set(), "Deut": {(1, 43), (11, 32), (26, 7)}, "Josh": {(2, 10), (18, 21)}, "Judg": {(6, 10)}, "Ruth": set(), "1Sam": set(), "2Sam": {(5, 10)}, "1Kgs": set(), "2Kgs": set(), "1Chr": set(), "2Chr": set(), "Ezra": set(), "Neh": set(), "Tob": set(), "Jdt": set(), "Esth": set(), "Job": {(32, 18), (39, 34)}, "Ps": {(15, 10), (42, 5), (72, 5), (72, 6), (125, 6), (127, 3), (135, 26), (141, 4), (144, 13)}, "Prov": set(), "Eccl": set(), "Song": set(), "Wis": set(), "Sir": set(), "Isa": {(5, 1), (5, 2), (5, 3), (5, 4), (5, 5), (5, 6), (5, 7), (5, 8), (5, 9), (5, 10), (22, 25), (25, 1), (25, 2), (25, 3), (25, 4), (25, 5), (25, 6), (25, 7), (25, 8), (25, 9), (25, 10), (45, 23)}, "Jer": set(), "Lam": set(), "Bar": set(), "Ezek": set(), "Dan": set(), "Hos": set(), "Joel": set(), "Amos": set(), "Obad": set(), "Jonah": set(), "Mic": set(), "Nah": set(), "Hab": set(), "Zeph": set(), "Hag": set(), "Zech": set(), "Mal": set(), "1Macc": set(), "2Macc": set(), "Matt": {(12, 42), (12, 43)}, "Mark": set(), "Luke": set(), "John": {(15, 1), (15, 2), (15, 3), (15, 4), (15, 5), (15, 6), (15, 7), (15, 8), (15, 9)}, "Acts": set(), "1Cor": set(), "2Cor": set(), "Gal": set(), "Eph": set(), "Phil": set(), "Col": set(), "1Thess": {(2, 6), (2, 7), (5, 5), (5, 6)}, "2Thess": set(), "1Tim": set(), "2Tim": set(), "Titus": set(), "Phlm": set(), "Heb": {(11, 14), (11, 15)}, "Jas": set(), "1Pet": set(), "2Pet": set(), "1John": set(), "2John": set(), "3John": set(), "Jude": set(), "Rev": set(), "Rom": {(9, 1), (9, 2), (9, 3), (9, 4), (9, 5), (9, 6), (9, 7), (9, 8), (9, 9), (11, 1), (11, 2), (11, 3), (11, 4), (11, 5), (11, 6), (11, 7), (11, 8), (11, 9)}},
                         {osis: set(table) for osis, table in B.DRBO_RESTORES.items()})
        for osis in ("Gen", "Exo", "Lev", "Deut", "Josh", "Judg", "Ruth", "1Sam", "2Sam", "1Kgs", "2Kgs", "1Chr", "2Chr", "Ezra"):
            joined = B.DOUAY_JOINED.get(osis, {})
            gaps = [g for g in PACKS[osis]["meta"]["gaps"] if g["resolution"] != "joined_with_previous"]
            self.assertEqual([f"{osis}.{c}.{v}" for c, v in sorted(B.DRBO_RESTORES[osis])], [g["vulgate"] for g in gaps])
            self.assertEqual({"drbo_restore"}, {g["resolution"] for g in gaps} or {"drbo_restore"})
            self.assertEqual(sorted(f"{osis}.{c}.{v}" for c, v in joined), sorted(g["vulgate"] for g in PACKS[osis]["meta"]["gaps"] if g["resolution"] == "joined_with_previous"))
            for key, text in B.DRBO_RESTORES[osis].items():
                self.assertEqual(DRBO[f"{osis}.{key[0]}.{key[1]}"], text)
                self.assertEqual((text, B.DRBO_RESTORE_SOURCE), tuple(verses(osis)[key]["english"][f] for f in ("text", "source")))
                self.assertIn(f"| {osis} {key[0]}.{key[1]} | https://www.drbo.org/chapter/", SOURCES)
        self.assertEqual(177, CATALOG["totals"]["englishGaps"])
        self.assertEqual(86, len(PACKS["Num"]["meta"]["gaps"]))

    def test_deut_1_43_and_26_7_are_restored_from_drbo_where_eng_dra_holds_a_dummy_and_a_cut_off_verse(self):
        eng = ENG["Deut"]
        self.assertEqual("dummy verses inserted by amos", eng[(1, 43)])
        self.assertEqual(DRBO["Deut.1.43"], eng[(1, 45)])
        self.assertNotIn((1, 43), B.DEUTERONOMY_DOUAY_SOURCE)
        self.assertNotIn((1, 45), B.DEUTERONOMY_DOUAY_SOURCE.values())
        self.assertTrue(eng[(26, 7)].endswith("looked down upon our af"))
        self.assertTrue(DRBO["Deut.26.7"].startswith(eng[(26, 7)]))
        self.assertNotIn((26, 7), B.DEUTERONOMY_DOUAY_SOURCE.values())
        self.assertNotIn(DRBO["Deut.11.32"], eng.values())

    def test_the_formerly_curated_genesis_verses_come_from_the_source_table(self):
        shipped = verses("Gen")
        for key, src in (((39, 9), (39, 11)), ((39, 19), (39, 23)), ((49, 29), (49, 33))):
            self.assertEqual(src, B.GENESIS_DOUAY_SOURCE[key])
            self.assertEqual(f"Douay-Rheims Challoner (eng-dra Gen.{src[0]}.{src[1]})", shipped[key]["english"]["source"])
            self.assertEqual(DRBO[f"Gen.{key[0]}.{key[1]}"], shipped[key]["english"]["text"])

    def test_every_fix_is_counted_logged_and_rebuilds_the_shipped_verse(self):
        for osis, tables in B.DOUAY_FIXES.items():
            if osis not in PACKS:
                continue
            shipped = verses(osis)
            for key in set().union(*tables):
                text = (ENG["2Macc"][(8, 11)] + " " + ENG["2Macc"][(8, 1)]) if (osis, key) == ("2Macc", (7, 11)) else ((ENG["2Macc"][(14, 20)] + " " + ENG["2Macc"][(14, 10)]) if (osis, key) == ("2Macc", (13, 18)) else ENG[osis][B.DOUAY_SOURCES[osis].get(key, key)])
                for table in tables:
                    for wrong, right, count in table.get(key, ()):
                        self.assertEqual(count, whole_word(wrong, text), (osis, key, wrong))
                        text = re.sub(rf"(?<!\w){re.escape(wrong)}(?!\w)", lambda _: right, text)
                        self.assertIn(f"| {key[0]}.{key[1]} | {wrong} | {right} | {count} |", SOURCES)
                self.assertEqual(text, shipped[key]["english"]["text"], (osis, key))
        counts = {osis: [(len(t), sum(len(f) for f in t.values())) for t in tables] for osis, tables in B.DOUAY_FIXES.items()}
        self.assertEqual({"Gen": [(239, 261), (69, 76)], "Exo": [(28, 30), (25, 27)], "Lev": [(43, 45), (2, 2)], "Deut": [(58, 59), (24, 25)], "Josh": [(37, 39), (21, 22)], "Judg": [(19, 19), (5, 6)], "Ruth": [(1, 1)], "1Sam": [(21, 23), (19, 20)], "2Sam": [(24, 25), (3, 4)], "1Kgs": [(78, 81), (4, 4)], "2Kgs": [(70, 75), (4, 5)], "1Chr": [(54, 58), (3, 3)], "2Chr": [(68, 72), (9, 9)], "Ezra": [(21, 21), (1, 1)], "Neh": [(46, 53), (1, 1)], "Tob": [(1, 1), (2, 3)], "Jdt": [(18, 18), (2, 2)], "Esth": [(19, 19), (4, 6)], "Job": [(145, 163), (1, 1)], "Ps": [(104, 123), (285, 302)], "Prov": [(33, 34), (21, 21)], "Eccl": [(7, 7), (1, 1)], "Song": [(3, 3), (3, 3)], "Wis": [(7, 7), (4, 4)], "Sir": [], "Isa": [(128, 146)], "Jer": [(196, 230)], "Lam": [(3, 3)], "Bar": [(10, 10)], "Ezek": [(132, 143)], "Dan": [(33, 34)], "Hos": [(27, 27)], "Joel": [(1, 1)], "Amos": [(7, 7)], "Obad": [(4, 4)], "Jonah": [(2, 2)], "Mic": [(5, 5)], "Nah": [(1, 1)], "Hab": [(0, 0)], "Zeph": [(0, 0)], "Hag": [(0, 0)], "Zech": [(25, 26)], "Mal": [(1, 1)], "1Macc": [(20, 22)], "2Macc": [(120, 146)], "Matt": [(31, 32)], "Mark": [(18, 18)], "Luke": [(28, 31)], "John": [(11, 11)], "Acts": [(18, 18)], "Rom": [(1, 1)], "1Cor": [(53, 65)], "2Cor": [(8, 8)], "Gal": [(3, 3)], "Eph": [(7, 7)], "Phil": [(5, 5)], "Col": [(4, 4)], "1Thess": [(1, 1)], "2Thess": [(1, 1)], "1Tim": [(1, 1)], "2Tim": [(2, 2)], "Titus": [(7, 7)], "Phlm": [(0, 0)], "Heb": [(8, 8)], "Jas": [(3, 3)], "1Pet": [(1, 1)], "2Pet": [(0, 0)], "1John": [(3, 3)], "2John": [(0, 0)], "3John": [(0, 0)], "Jude": [(1, 1)], "Rev": [(5, 5)]}, counts)
        self.assertEqual({(14, 36): (("after- wards", "afterwards", 1),), (25, 30): (("can- not", "cannot", 1),)}, B.LEVITICUS_DOUAY_LINE_BREAK_FIXES)
        self.assertIn("### Douay line-break fixes, Leviticus", SOURCES)

    def test_douay_reads_as_drbo_apart_from_the_ruled_exceptions(self):
        for osis in ("Gen", "Exo", "Deut", "Josh", "Judg", "Ruth", "1Sam", "2Sam", "1Kgs", "2Kgs", "1Chr", "2Chr", "Ezra"):
            left = {key for key, v in verses(osis).items() if key not in B.DOUAY_JOINED.get(osis, {}) and v["english"]["text"] != DRBO[v["id"]]}
            self.assertEqual(set(), left, osis)
        shipped = verses("Lev")
        self.assertEqual(set(LEVITICUS_KEPT), {key for key, v in shipped.items() if v["english"]["text"] != DRBO[v["id"]]})
        for key, (kept, drbo) in LEVITICUS_KEPT.items():
            text = shipped[key]["english"]["text"]
            self.assertEqual(DRBO[f"Lev.{key[0]}.{key[1]}"], text.replace(kept, drbo, 1), key)
            self.assertEqual(B.douay_fixed(*key, ENG["Lev"][key], B.LEVITICUS_DOUAY_FIXES), text, key)
            self.assertNotIn(key, B.LEVITICUS_DOUAY_LINE_BREAK_FIXES)
        for osis in ("Gen", "Exo", "Lev", "Num", "Deut", "Josh", "Judg", "Ruth", "1Sam", "2Sam", "1Kgs", "2Kgs", "1Chr", "2Chr", "Ezra"):
            self.assertFalse([v["id"] for v in PACKS[osis]["verses"] if B.DOUAY_PLACEHOLDER.search(v["english"]["text"]) or (not v["english"]["text"] and "joinedWith" not in v["english"])])

    def test_the_guard_refuses_placeholder_dummy_empty_missing_and_neighbour_text(self):
        self.assertEqual(0.9, B.DOUAY_SAME_VERSE_OVERLAP)
        B.douay_guard(PACKS)

        def refused(edit) -> None:
            pack = copy.deepcopy(PACKS["Gen"])
            edit(pack)
            with self.assertRaises(AssertionError):
                B.douay_guard({"Gen": pack})

        def text(index: int, value: str):
            return lambda pack: pack["verses"][index]["english"].__setitem__("text", value)

        longest = max(range(len(PACKS["Gen"]["verses"])), key=lambda i: len(PACKS["Gen"]["verses"][i]["english"]["text"].split()))
        long_text = PACKS["Gen"]["verses"][longest]["english"]["text"]
        refused(text(0, "[English underlay missing — check versification]"))
        refused(text(0, "Dummy verses inserted by amos"))
        refused(text(longest, long_text + " dummy"))
        refused(text(longest, long_text + " Dummy"))
        refused(text(longest, "[English underlay missing — check versification] " + long_text))
        refused(text(0, " "))
        refused(text(1, PACKS["Gen"]["verses"][2]["english"]["text"]))
        refused(lambda pack: pack["meta"]["gaps"].append({"vulgate": "Gen.1.1", "resolution": "missing"}))
        refused(lambda pack: pack["verses"].pop())

    def test_the_guard_refuses_a_near_identical_neighbour_that_clears_the_threshold(self):
        self.assertGreaterEqual(B.douay_overlap(B.douay_tokens(DRBO["Num.1.42"]), B.douay_tokens(DRBO["Num.1.40"])), B.DOUAY_SAME_VERSE_OVERLAP)
        pack = copy.deepcopy(PACKS["Num"])
        next(v for v in pack["verses"] if v["id"] == "Num.1.40")["english"]["text"] = DRBO["Num.1.42"]
        with self.assertRaises(AssertionError):
            B.douay_guard({"Num": pack})

    def test_a_missing_or_dummy_eng_dra_verse_stops_the_build(self):
        with self.assertRaises(ValueError):
            B.resolve_english("Num", 1, 1, {(1, 1): "dummy verses inserted by amos"}, {}, {})
        with self.assertRaises(ValueError):
            B.douay_english("Lev", 1, 1, {})
        with self.assertRaises(ValueError):
            B.douay_english("Gen", 1, 1, {(1, 1): "Dummy verses inserted by amos"})

    def test_the_catalog_version_is_the_highest_book_version(self):
        self.assertEqual(CATALOG["version"], max((p["meta"]["version"] for p in PACKS.values()), key=B.pack_version_key))
        self.assertEqual(B.PACK_VERSION, CATALOG["version"])


if __name__ == "__main__":
    unittest.main()
