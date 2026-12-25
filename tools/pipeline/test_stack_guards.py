import gzip
import json
import re
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "pipeline"))
import build_genesis_pack as B
import scriba_v0119

DATA = ROOT / "app" / "src" / "main" / "assets" / "data"
BOOKS = (("Josh", "joshua"), ("Judg", "judges"), ("Ruth", "ruth"), ("1Sam", "1kings"), ("2Sam", "2kings"), ("1Kgs", "3kings"), ("2Kgs", "4kings"), ("1Chr", "1paralipomenon"), ("2Chr", "2paralipomenon"), ("Ezra", "1esdras"), ("Neh", "2esdras"), ("Tob", "tobit"), ("Jdt", "judith"), ("Esth", "esther"), ("Job", "job"), ("Ps", "psalms"), ("Prov", "proverbs"), ("Eccl", "ecclesiastes"), ("Song", "canticle"), ("Wis", "wisdom"), ("Sir", "sirach"), ("Isa", "isaiah"), ("Jer", "jeremiah"), ("Lam", "lamentations"), ("Bar", "baruch"))
STACKED_SOURCES = ("(Joshua)", "(Judges)", "(Ruth)", "(1 Kings)", "(2 Kings)", "(3 Kings)", "(4 Kings)", "(1 Paralipomenon)", "(2 Paralipomenon)", "(1 Esdras)", "(2 Esdras)", "(Tobias)", "(Judith)", "(Esther)", "(Job)", "(Psalms)", "(Proverbs)", "(Ecclesiastes)", "(Canticle of Canticles)", "(Wisdom)", "(Ecclesiasticus)", "(Isaias)", "(Jeremias)", "(Lamentations)", "(Baruch)")
OWN_BOOK_NOTES = {"curated:calcaverit_josh", "curated:confugerit_josh", "curated:reliqueris_rut"}


def load(rel):
    return json.loads(gzip.decompress((DATA / rel).read_bytes()))


GLOSSES = load("glosses.json.gz")


def tokens(osis):
    pack = load(f"books/{osis}.json.gz")
    return {f"{v['chapter']}.{v['verse']}#{i}": w for v in pack["verses"] for i, w in enumerate(v["words"])}


def rows(name):
    return json.loads((ROOT / "tools" / "pipeline" / "data" / f"{name}_scriba_final.json").read_text(encoding="utf-8"))["rows"]


def future_perfect_parse(parse: str | None) -> bool:
    return bool(re.search(r"fut\. ?perf", parse or ""))


class StackingGuardTest(unittest.TestCase):
    def test_no_token_ships_another_stacked_books_entry_with_different_content(self):
        wrong = []
        for osis, name in BOOKS:
            tok = tokens(osis)
            for row in rows(name):
                definition = "; ".join(p for p in (row["lemma"], row["parse"]) if p) or None
                for ref in row["tokenRefs"].split():
                    gid = tok[ref]["glossId"]
                    g = GLOSSES[gid]
                    if not any(b in g.get("source", "") for b in STACKED_SOURCES):
                        continue
                    if gid in OWN_BOOK_NOTES:
                        if g["note"] != "Future perfect.":
                            wrong.append((osis, ref, gid, "note", g["note"]))
                        continue
                    if g["primary"] != row["proposedPrimary"]:
                        wrong.append((osis, ref, gid, "primary", g["primary"], row["proposedPrimary"]))
                    if g.get("note") != (row["note"] or scriba_v0119.NOTE):
                        wrong.append((osis, ref, gid, "note", g.get("note"), row["note"]))
                    if definition is not None and g.get("definition") != definition:
                        wrong.append((osis, ref, gid, "definition", g.get("definition"), definition))
                    if definition is None and g.get("definition") != g["primary"]:
                        wrong.append((osis, ref, gid, "definition", g.get("definition"), g["primary"]))
        self.assertEqual([], wrong[:20])


class FuturePerfectGuardTest(unittest.TestCase):
    def test_no_shipped_joshua_to_2kings_note_says_english_often_uses_the_present(self):
        used = set()
        for osis, _ in BOOKS:
            used |= {w["glossId"] for w in tokens(osis).values()}
        bad = sorted(g for g in used if "English often uses the present" in (GLOSSES[g].get("note") or ""))
        self.assertEqual([], bad)

    def test_every_token_marked_future_perfect_reads_will_have(self):
        bad = []
        marked = 0
        for osis, name in BOOKS:
            tok = tokens(osis)
            for row in rows(name):
                note = row["note"] or ""
                refs = row["tokenRefs"].split()
                marked_row = (
                    future_perfect_parse(row["parse"])
                    or "future perfect" in note.lower()
                    or any(tok[r]["glossId"] in OWN_BOOK_NOTES for r in refs)
                )
                if not marked_row or "not a future perfect" in note or note.endswith("past.") or "part." in (row["parse"] or "") or "conj." in (row["parse"] or ""):
                    continue
                for ref in refs:
                    marked += 1
                    primary = GLOSSES[tok[ref]["glossId"]]["primary"]
                    if "will have" not in primary:
                        bad.append((osis, ref, primary))
        self.assertEqual([], bad)
        self.assertGreater(marked, 200)

    def test_the_three_own_book_entries_are_scribas_text(self):
        expected = {
            "curated:calcaverit_josh": ("will have trodden", "calco; fut. perf. 3 sg.", "curated Biblical Latin (Joshua); reviewed"),
            "curated:confugerit_josh": ("will have fled (for refuge)", "confugio; fut. perf. 3 sg.", "curated Biblical Latin (Joshua); reviewed"),
            "curated:reliqueris_rut": ("you will have left", "relinquo; fut. perf. 2 sg.", "curated Biblical Latin (Ruth); reviewed"),
        }
        for gid, (primary, definition, source) in expected.items():
            g = GLOSSES[gid]
            self.assertEqual((primary, definition, source, "Future perfect."), (g["primary"], g["definition"], g["source"], g["note"]), gid)
        josh = tokens("Josh")
        ruth = tokens("Ruth")
        self.assertEqual("curated:calcaverit_josh", josh["1.3#3"]["glossId"])
        self.assertEqual("curated:confugerit_josh", josh["20.4#4"]["glossId"])
        self.assertEqual("curated:reliqueris_rut", ruth["2.11#17"]["glossId"])
        for gid in ("curated:calcaverit", "curated:confugerit", "curated:reliqueris"):
            self.assertEqual("Future perfect; English often uses the present or present perfect in if/when clauses.", GLOSSES[gid]["note"])


LATER_BOOKS = BOOKS[[osis for osis, _ in BOOKS].index("2Sam") + 1:]


class LaterBooksFuturePerfectNoteTest(unittest.TestCase):
    def test_later_book_glosses_never_say_usually_uses(self):
        used = set()
        for osis, _ in LATER_BOOKS:
            used |= {w["glossId"] for w in tokens(osis).values()}
        self.assertEqual([], sorted(g for g in used if "usually uses" in (GLOSSES[g].get("note") or "")))

    def test_later_book_future_perfect_glosses_carry_exactly_the_future_perfect_note(self):
        checked = 0
        bad = []
        for osis, name in LATER_BOOKS:
            tok = tokens(osis)
            for row in rows(name):
                note = row["note"] or ""
                parse = row["parse"] or ""
                if not (future_perfect_parse(parse) or "future perfect" in note.lower()):
                    continue
                if "not a future perfect" in note or note.endswith("past.") or "part." in parse or "conj." in parse:
                    continue
                for ref in row["tokenRefs"].split():
                    checked += 1
                    gid = tok[ref]["glossId"]
                    if GLOSSES[gid].get("note") != "Future perfect.":
                        bad.append((osis, ref, gid, GLOSSES[gid].get("note")))
        self.assertEqual([], bad)
        self.assertGreater(checked, 50)

    def test_4kgs_7_4_voluerint_ships_its_own_entry_and_the_shared_entry_is_unchanged(self):
        tok = tokens("2Kgs")
        self.assertEqual("curated:voluerint_4kgs", tok["7.4#26"]["glossId"])
        self.assertEqual("Future perfect.", GLOSSES["curated:voluerint_4kgs"]["note"])
        self.assertEqual(
            "Future perfect. In if, when and whoever clauses English usually uses the present or the present perfect.",
            GLOSSES["curated:voluerint_b1"]["note"],
        )
        for osis, ref in (("Num", "6.2#18"), ("Josh", "22.28#2")):
            self.assertEqual("curated:voluerint_b1", tokens(osis)[ref]["glossId"], (osis, ref))


class FuturePerfectParseTest(unittest.TestCase):
    def test_a_future_perfect_parse_is_found_wherever_it_sits_in_the_parse(self):
        for parse in ("fut. perf. 3 sg.", "3 sg. fut. perf.", "3 pl. fut. perf.", "3 pl. fut.perf."):
            with self.subTest(parse=parse):
                self.assertTrue(future_perfect_parse(parse))
        for parse in ("perf. 3 sg.", "fut. 3 pl.", "", None):
            with self.subTest(parse=parse):
                self.assertFalse(future_perfect_parse(parse))

    def test_the_guard_checks_a_synthetic_reversed_order_future_perfect_row(self):
        glosses = {**GLOSSES, "curated:synthetic_fp": {**GLOSSES["curated:voluerint_4kgs"], "id": "curated:synthetic_fp", "primary": "they wish"}}
        row = {"parse": "3 pl. fut. perf.", "note": "", "tokenRefs": "7.4#26"}
        module = sys.modules[__name__]
        with (
            mock.patch.object(module, "BOOKS", (("2Kgs", "4kings"),)),
            mock.patch.object(module, "rows", lambda name: [row]),
            mock.patch.object(module, "tokens", lambda osis: {"7.4#26": {"glossId": "curated:synthetic_fp"}}),
            mock.patch.object(module, "GLOSSES", glosses),
        ):
            with self.assertRaises(AssertionError) as caught:
                FuturePerfectGuardTest("test_every_token_marked_future_perfect_reads_will_have").test_every_token_marked_future_perfect_reads_will_have()
        self.assertIn("they wish", str(caught.exception))


LOADERS = (
    ("leviticus", None, "leviticus_scriba_glosses"),
    ("numbers", "numbers_rows", "numbers_scriba_glosses"),
    ("deuteronomy", "deuteronomy_rows", "deuteronomy_scriba_glosses"),
    ("joshua", "joshua_rows", "joshua_scriba_glosses"),
    ("judges", "judges_rows", "judges_scriba_glosses"),
    ("ruth", "ruth_rows", "ruth_scriba_glosses"),
    ("1kings", "first_kings_rows", "first_kings_scriba_glosses"),
    ("2kings", "second_kings_rows", "second_kings_scriba_glosses"),
    ("3kings", "third_kings_rows", "third_kings_scriba_glosses"),
    ("4kings", "fourth_kings_rows", "fourth_kings_scriba_glosses"),
    ("1paralipomenon", "first_par_rows", "first_par_scriba_glosses"),
    ("2paralipomenon", "second_par_rows", "second_par_scriba_glosses"),
    ("1esdras", "first_esdras_rows", "first_esdras_scriba_glosses"),
    ("2esdras", "second_esdras_rows", "second_esdras_scriba_glosses"),
    ("tobit", "tobit_rows", "tobit_scriba_glosses"),
    ("judith", "judith_rows", "judith_scriba_glosses"),
    ("esther", "esther_rows", "esther_scriba_glosses"),
    ("job", "job_rows", "job_scriba_glosses"),
    ("psalms", "psalms_rows", "psalms_scriba_glosses"),
    ("proverbs", "proverbs_rows", "proverbs_scriba_glosses"),
    ("ecclesiastes", "ecclesiastes_rows", "ecclesiastes_scriba_glosses"),
    ("canticle", "canticle_rows", "canticle_scriba_glosses"),
    ("wisdom", "wisdom_rows", "wisdom_scriba_glosses"),
    ("sirach", "sirach_rows", "sirach_scriba_glosses"),
    ("isaiah", "isaiah_rows", "isaiah_scriba_glosses"),
    ("jeremiah", "jeremiah_rows", "jeremiah_scriba_glosses"),
    ("lamentations", "lamentations_rows", "lamentations_scriba_glosses"),
    ("baruch", "baruch_rows", "baruch_scriba_glosses"),
    ("ezekiel", "ezekiel_rows", "ezekiel_scriba_glosses"),
    ("daniel", "daniel_rows", "daniel_scriba_glosses"),
    ("hosea", "hosea_rows", "hosea_scriba_glosses"),
    ("joel", "joel_rows", "joel_scriba_glosses"),
    ("amos", "amos_rows", "amos_scriba_glosses"),
    ("obadiah", "obadiah_rows", "obadiah_scriba_glosses"),
    ("jonah", "jonah_rows", "jonah_scriba_glosses"),
    ("micah", "micah_rows", "micah_scriba_glosses"),
    ("nahum", "nahum_rows", "nahum_scriba_glosses"),
    ("habakkuk", "habakkuk_rows", "habakkuk_scriba_glosses"),
    ("zephaniah", "zephaniah_rows", "zephaniah_scriba_glosses"),
    ("haggai", "haggai_rows", "haggai_scriba_glosses"),
    ("zechariah", "zechariah_rows", "zechariah_scriba_glosses"),
    ("malachi", "malachi_rows", "malachi_scriba_glosses"),
    ("1maccabees", "first_macc_rows", "first_macc_scriba_glosses"),
    ("2maccabees", "second_macc_rows", "second_macc_scriba_glosses"),
    ("matthew", "matt_rows", "matt_scriba_glosses"),
    ("mark", "mark_rows", "mark_scriba_glosses"),
    ("luke", "luke_rows", "luke_scriba_glosses"),
    ("john", "john_rows", "john_scriba_glosses"),
    ("acts", "acts_rows", "acts_scriba_glosses"),
    ("romans", "romans_rows", "romans_scriba_glosses"),
    ("1corinthians", "first_cor_rows", "first_cor_scriba_glosses"),
    ("2corinthians", "second_cor_rows", "second_cor_scriba_glosses"),
    ("galatians", "galatians_rows", "galatians_scriba_glosses"),
    ("ephesians", "ephesians_rows", "ephesians_scriba_glosses"),
    ("philippians", "philippians_rows", "philippians_scriba_glosses"),
    ("colossians", "colossians_rows", "colossians_scriba_glosses"),
    ("1thessalonians", "first_thess_rows", "first_thess_scriba_glosses"),
    ("2thessalonians", "second_thess_rows", "second_thess_scriba_glosses"),
    ("1timothy", "first_tim_rows", "first_tim_scriba_glosses"),
    ("2timothy", "second_tim_rows", "second_tim_scriba_glosses"),
    ("titus", "titus_rows", "titus_scriba_glosses"),
    ("philemon", "philemon_rows", "philemon_scriba_glosses"),
    ("hebrews", "hebrews_rows", "hebrews_scriba_glosses"),
    ("james", "james_rows", "james_scriba_glosses"),
    ("1peter", "first_pet_rows", "first_pet_scriba_glosses"),
    ("2peter", "second_pet_rows", "second_pet_scriba_glosses"),
    ("1john", "first_john_rows", "first_john_scriba_glosses"),
    ("2john", "second_john_rows", "second_john_scriba_glosses"),
    ("3john", "third_john_rows", "third_john_scriba_glosses"),
    ("jude", "jude_rows", "jude_scriba_glosses"),
    ("revelation", "revelation_rows", "revelation_scriba_glosses"),
)


class LepraCheckTest(unittest.TestCase):
    def run_with(self, rows_fn, loader, mutate):
        if rows_fn is None:
            data = json.loads(B.LEVITICUS_SCRIBA_FINAL.read_text(encoding="utf-8"))
            mutate(data["rows"])
            import tempfile
            with tempfile.TemporaryDirectory() as tmp:
                p = Path(tmp) / "leviticus_scriba_final.json"
                p.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
                with mock.patch.object(B, "LEVITICUS_SCRIBA_FINAL", p):
                    return getattr(B, loader)({})
        rows = [dict(getattr(B, rows_fn)()[0])]
        mutate(rows)
        with mock.patch.object(B, rows_fn, lambda: rows):
            return getattr(B, loader)({})

    def test_every_book_loader_runs_the_lepra_wording_check(self):
        def banned(rows):
            rows[0]["swapGroup"] = "lepra_people"
            rows[0]["proposedPrimary"] = "skin disease"
        def banned_note(rows):
            rows[0]["swapGroup"] = "lepra_people_related"
            rows[0]["note"] = "a person with leprosy"
        for name, rows_fn, loader in LOADERS:
            for mutate in (banned, banned_note):
                with self.subTest(book=name, mutate=mutate.__name__):
                    with self.assertRaises(ValueError):
                        self.run_with(rows_fn, loader, mutate)

    def test_the_shared_check_still_accepts_the_ruled_lepra_wording(self):
        def ok(rows):
            rows[0]["swapGroup"] = "lepra_people"
        for name, rows_fn, loader in LOADERS:
            with self.subTest(book=name):
                self.run_with(rows_fn, loader, ok)
        self.assertEqual("leprosy", B.scriba_row_text({"swapGroup": "lepra_people", "proposedPrimary": "leprosy", "note": ""})[0])
        self.assertEqual(("x", None), B.scriba_row_text({"swapGroup": None, "proposedPrimary": "x", "note": ""}))
        for variant in ("skin dísease", "skin.disease", "person.with.leprosy", "persón with leprósy"):
            with self.subTest(variant=variant):
                self.assertTrue(B.lepra_ruled_out(variant))
                with self.assertRaises(ValueError):
                    B.scriba_row_text({"swapGroup": "lepra_people", "proposedPrimary": variant, "note": ""})


if __name__ == "__main__":
    unittest.main()
