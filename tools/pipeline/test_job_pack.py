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
PACK_SHA = "3786e37aea966c5fb7e75136bbef035bda5ab942aeeff8168b47df880864721f"


def load(rel: str):
    return json.loads(gzip.decompress((DATA / rel).read_bytes()))


GLOSSES = load("glosses.json.gz")
EARLIER_BOOKS = ("Gen", "Exo", "Lev", "Num", "Deut", "Josh", "Judg", "Ruth", "1Sam", "2Sam", "1Kgs", "2Kgs", "1Chr", "2Chr", "Ezra", "Neh", "Tob", "Jdt", "Esth")
EARLIER = [load(f"books/{osis}.json.gz") for osis in EARLIER_BOOKS]
JOB = load("books/Job.json.gz")
CATALOG = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
TOKENS = {f"{v['chapter']}.{v['verse']}#{i}": w for v in JOB["verses"] for i, w in enumerate(v["words"])}
DRBO = {k: t for k, t in B.load_drbo_douay().items() if k.startswith("Job.")}
ENG = B.parse_douay(B.DOUAY_JOB)
SOURCES = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
PINS = (ROOT / "vendor" / "SOURCE_PINS.md").read_text(encoding="utf-8")

FP_EXEMPT_PSUBJ = {
    "1.5#23": "curated:peccaverint_psubj_job",
    "1.5#27": "curated:benedixerint_job",
    "9.11#8": "curated:abierit_1sam",
    "9.16#8": "curated:audierit",
    "10.7#5": "curated:fecerim",
    "10.9#5": "curated:feceris",
    "10.13#10": "curated:memineris",
    "11.14#7": "curated:abstuleris_2chr",
    "12.6#9": "curated:dederit_1chr",
    "12.9#7": "curated:fecerit",
    "19.6#8": "curated:afflixerit_psubj_job",
    "19.6#14": "curated:cinxerit_job",
    "24.17#2": "curated:apparuerit",
    "31.14#4": "curated:surrexerit",
    "31.19#6": "curated:habuerit_psubj_job",
    "33.13#8": "curated:responderit_psubj_job",
    "34.29#10": "curated:absconderit",
    "37.7#7": "curated:noverint",
    "37.12#12": "curated:praeceperit",
    "37.13#15": "curated:jusserit_jdt",
    "37.15#3": "curated:praeceperit_psubj_job",
    "39.25#1": "curated:audierit",
}

AUDIT_FIXES = (
    ("26.12#4", "curated:maria_job", "seas"),
    ("4.11#0", "curated:tigris_job", "tiger"),
    ("13.26#0", "curated:scribis_write_job", "you write"),
    ("2.8#1", None, "potsherd"),
    ("7.6#14", "curated:spe_job", "hope"),
    ("18.10#4", "curated:pedica_job", "snare (trap)"),
    ("1.16#16", None, "and the servants (boys)"),
    ("5.14#9", None, "they will grope"),
    ("5.16#6", None, "will shut (draw in)"),
    ("7.5#12", None, "shrunk (drawn together)"),
    ("1.20#9", "curated:capite_head_job", "head"),
    ("2.5#6", "curated:os_bone_job", "bone"),
    ("3.1#4", "curated:exo_os", "mouth"),
    ("16.11#3", "curated:ora_mouths_job", "mouths"),
    ("16.17#0", "curated:facies_face_job", "face"),
    ("11.8#5", "curated:exo_facies_make", "you shall make / do"),
    ("15.19#1", "curated:solis_alone_job", "alone"),
    ("41.21#4", "curated:solis_deu", "of the sun"),
    ("7.6#7", "curated:tela_web_job", "web"),
    ("6.21#3", "curated:modo", "now"),
)


def words(book):
    return [w for verse in book["verses"] for w in verse["words"]]


def scriba_tokens():
    tokens = {}
    for row in B.job_rows():
        for ref in row["tokenRefs"].split():
            tokens[ref] = row
    return tokens


def gloss_at(ref: str) -> dict:
    return GLOSSES[TOKENS[ref]["glossId"]]


class JobPackTest(unittest.TestCase):
    def test_scriba_file_is_pinned_by_hash_and_row_count(self):
        raw = B.JOB_SCRIBA_FINAL.read_bytes()
        self.assertEqual(PACK_SHA, hashlib.sha256(raw).hexdigest())
        self.assertEqual(B.JOB_SCRIBA_SHA256, hashlib.sha256(raw).hexdigest())
        self.assertEqual(4215, len(json.loads(raw)["rows"]))
        self.assertEqual(4215, B.JOB_SCRIBA_ROWS)
        self.assertIn(B.JOB_SCRIBA_SHA256, SOURCES)

    def test_a_tampered_or_unfinished_scriba_file_is_refused(self):
        data = json.loads(B.JOB_SCRIBA_FINAL.read_text(encoding="utf-8"))
        data["rows"][0]["proposedPrimary"] += " x"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "final.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            with mock.patch.object(B, "JOB_SCRIBA_FINAL", path), self.assertRaises(AssertionError):
                B.job_rows()
            data["rows"][0]["status"] = "draft"
            path.write_text(json.dumps(data), encoding="utf-8")
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            with mock.patch.object(B, "JOB_SCRIBA_FINAL", path), mock.patch.object(B, "JOB_SCRIBA_SHA256", digest), self.assertRaises(ValueError):
                B.job_rows()

    def test_every_token_has_exactly_one_scriba_row_and_ships_its_gloss(self):
        rows = B.job_rows()
        refs = [ref for row in rows for ref in row["tokenRefs"].split()]
        self.assertEqual(len(refs), len(set(refs)))
        self.assertEqual(12567, len(refs))
        self.assertEqual((42, 1070, 12567), (len(JOB["chapters"]), len(JOB["verses"]), len(words(JOB))))
        reviewed = scriba_tokens()
        self.assertEqual(set(TOKENS), set(reviewed))
        for ref, row in reviewed.items():
            w = TOKENS[ref]
            self.assertIn(w["la"], row["surfaceForms"], ref)
            primary, note = B.scriba_row_text(row)
            self.assertEqual(primary, GLOSSES[w["glossId"]]["primary"], ref)
            if note:
                self.assertEqual(note, GLOSSES[w["glossId"]].get("note"), ref)

    def test_every_new_key_carries_the_job_suffix(self):
        ids = {w["glossId"] for w in words(JOB)}
        earlier = {w["glossId"] for b in EARLIER for w in words(b)}
        self.assertEqual(1743, len(ids - earlier))
        for gid in ids - earlier:
            self.assertTrue(gid.endswith("_job"), gid)
        self.assertEqual(4215, len(ids))

    def test_every_token_has_a_reviewed_gloss_and_a_phonetic(self):
        for w in words(JOB):
            self.assertIn(w["glossId"], GLOSSES)
            self.assertFalse(w["glossId"].startswith("stub:"), w["glossId"])
            self.assertFalse(w["phoneticPending"], w["la"])

    def test_douay_equals_drbo_verse_for_verse(self):
        self.assertEqual({}, B.DOUAY_JOINED.get("Job", {}))
        self.assertEqual(set(DRBO), {v["id"] for v in JOB["verses"]})
        self.assertEqual({}, {v["id"]: v["english"]["text"] for v in JOB["verses"] if v["english"]["text"] != DRBO[v["id"]]})
        self.assertEqual((163, 1), tuple(sum(len(f) for f in t.values()) for t in B.DOUAY_FIXES["Job"]))
        self.assertEqual((145, 1), tuple(len(t) for t in B.DOUAY_FIXES["Job"]))

    def test_drbo_job_pages_are_in_the_single_drbo_pin(self):
        raw = B.DRBO_DOUAY.read_bytes()
        self.assertEqual(B.DRBO_DOUAY_SHA256, hashlib.sha256(raw).hexdigest())
        self.assertEqual("c9cc5294a4434b551e5f31e3442a3f5a0786c21c2a703592e94df2433930e2b9", B.DRBO_DOUAY_SHA256)
        pages = [u for u in json.loads(raw)["pages"] if "/chapter/20" in u]
        self.assertEqual([f"https://www.drbo.org/chapter/20{c:03d}.htm" for c in range(1, 43)], pages)
        for url in pages:
            self.assertIn(f"| {url} | {json.loads(raw)['pages'][url]} |", SOURCES)
        self.assertIn(B.DRBO_DOUAY_SHA256, SOURCES)
        self.assertIn(B.DRBO_DOUAY_SHA256, PINS)
        self.assertEqual(1070, len(DRBO))
        self.assertEqual([], sorted((ROOT / "vendor" / "drbo").glob("drbo_douay_*.json")))

    def test_two_remaps_and_two_drbo_restores(self):
        self.assertEqual({(32, 19): (32, 18), (39, 35): (39, 34)}, B.DOUAY_SOURCES["Job"])
        self.assertEqual({(32, 18), (39, 34)}, set(B.DRBO_RESTORES["Job"]))
        self.assertEqual(1069, len(ENG))
        self.assertEqual("dummy verses inserted by amos", ENG[(32, 19)])
        self.assertNotIn((39, 35), ENG)
        by_id = {v["id"]: v for v in JOB["verses"]}
        self.assertEqual("Douay-Rheims Challoner (drbo.org)", by_id["Job.32.18"]["english"]["source"])
        self.assertEqual("Douay-Rheims Challoner (drbo.org)", by_id["Job.39.34"]["english"]["source"])
        self.assertEqual("Douay-Rheims Challoner (eng-dra Job.32.18)", by_id["Job.32.19"]["english"]["source"])
        self.assertEqual("Douay-Rheims Challoner (eng-dra Job.39.34)", by_id["Job.39.35"]["english"]["source"])
        for v in JOB["verses"]:
            self.assertTrue(v["english"]["text"].strip(), v["id"])
            self.assertNotIn("dummy", v["english"]["text"].lower(), v["id"])
            self.assertFalse(B.DOUAY_PLACEHOLDER.search(v["english"]["text"]), v["id"])
        self.assertEqual(
            [{"vulgate": "Job.32.18", "reason": "eng-dra has no text for this verse", "resolution": "drbo_restore"},
             {"vulgate": "Job.39.34", "reason": "eng-dra has no text for this verse", "resolution": "drbo_restore"}],
            JOB["meta"]["gaps"],
        )

    def test_catalog_lists_job_after_esth(self):
        books = CATALOG["books"]
        self.assertEqual([*EARLIER_BOOKS, "Job", "Ps", "Prov", "Eccl", "Song", "Wis", "Sir", "Isa", "Jer", "Lam", "Bar", "Ezek", "Dan", "Hos", "Joel", "Amos", "Obad", "Jonah", "Mic", "Nah", "Hab", "Zeph", "Hag", "Zech", "Mal", "1Macc", "2Macc", "Matt", "Mark", "Luke", "John", "Acts", "Rom", "1Cor", "2Cor", "Gal", "Eph", "Phil", "Col", "1Thess", "2Thess", "1Tim", "2Tim", "Titus", "Phlm", "Heb", "Jas", "1Pet", "2Pet", "1John", "2John", "3John", "Jude", "Rev"], [b["osis"] for b in books])
        book = next(b for b in books if b["osis"] == "Job")
        self.assertEqual(("Job", 19, 42, 1070, "data/books/Job.json.gz"), (book["title"], book["order"], book["chapters"], book["verses"], book["assetGz"]))
        self.assertEqual(("0.1.73-poc", "0.1.73-poc", 73, 35809, 0), (B.PACK_VERSION, CATALOG["version"], CATALOG["totals"]["books"], CATALOG["totals"]["verses"], CATALOG["totals"]["glossStubs"]))
        self.assertTrue(CATALOG["navOrder"].endswith("Tobias, Judith, Esther, Job, Psalms, Proverbs, Ecclesiastes, Canticle of Canticles, Wisdom, Ecclesiasticus, Isaias, Jeremias, Lamentations, Baruch, Ezechiel, Daniel, Osee, Joel, Amos, Abdias, Jonas, Micheas, Nahum, Habacuc, Sophonias, Aggeus, Zacharias, Malachias, 1 Machabees, 2 Machabees, Matthew, Mark, Luke, John, Acts, Romans, 1 Corinthians, 2 Corinthians, Galatians, Ephesians, Philippians, Colossians, 1 Thessalonians, 2 Thessalonians, 1 Timothy, 2 Timothy, Titus, Philemon, Hebrews, James, 1 Peter, 2 Peter, 1 John, 2 John, 3 John, Jude, Revelation)"))

    def test_future_perfect_tokens_read_will_have_with_the_exact_note(self):
        checked = []
        for row in B.job_rows():
            if not (re.search(r"fut\. ?perf", row["parse"] or "") or row["note"] == "Future perfect."):
                continue
            for ref in row["tokenRefs"].split():
                checked.append(ref)
                g = gloss_at(ref)
                self.assertIn("will have", g["primary"], ref)
                self.assertEqual("Future perfect.", g["note"], ref)
                self.assertNotIn(ref, FP_EXEMPT_PSUBJ, ref)
        self.assertEqual(101, len(checked))
        psubj = {ref for ref, w in TOKENS.items() if re.search(r"(?<![im])(?<!plu)perf\. subj\.", GLOSSES[w["glossId"]].get("definition") or "") and ref not in checked}
        self.assertEqual(set(FP_EXEMPT_PSUBJ), psubj)
        for ref, gid in FP_EXEMPT_PSUBJ.items():
            g = gloss_at(ref)
            self.assertEqual(gid, g["id"], ref)
            self.assertIn("perf. subj.", g["definition"], ref)
            self.assertNotIn("will have", g["primary"], ref)
        for gid in {w["glossId"] for w in words(JOB)}:
            text = json.dumps(GLOSSES[gid], ensure_ascii=False)
            self.assertNotIn("usually uses", text, gid)
            self.assertNotIn("often uses", text, gid)

    def test_no_lepra_tokens_and_no_skin_disease_wording(self):
        self.assertEqual([], [ref for ref, w in TOKENS.items() if "lepr" in w["la"].lower()])
        for gid in {w["glossId"] for w in words(JOB)}:
            self.assertNotIn("skin disease", json.dumps(GLOSSES[gid], ensure_ascii=False).lower(), gid)

    def test_hebrew_check_rows_keep_the_future_perfect_note(self):
        rows = B.job_rows()
        noted = [r for r in rows if "Hebrew check" in (r["note"] or "")]
        self.assertEqual(76, len(noted))
        refs = [ref for r in noted for ref in r["tokenRefs"].split()]
        self.assertEqual(94, len(refs))
        self.assertEqual(18, sum(r["hebrewCheck"] == "applied" for r in rows))
        broader = sorted(ref for ref in TOKENS if "Latin is broader; Hebrew check:" in (gloss_at(ref).get("note") or ""))
        self.assertEqual(23, len(broader))
        self.assertEqual("Sheol (realm of the dead)", gloss_at("11.8#7")["primary"])
        for ref, primary in (("6.14#5", "mercy"), ("10.12#2", "mercy"), ("37.13#12", "of mercy")):
            self.assertEqual(primary, gloss_at(ref)["primary"], ref)
            self.assertTrue(gloss_at(ref)["note"].startswith("Hebrew check:"), ref)
        g = gloss_at("1.11#13")
        self.assertEqual(("benedixerit", "will have blessed", "Future perfect."), (TOKENS["1.11#13"]["la"], g["primary"], g["note"]))
        hebrew_source = [gid for gid in {w["glossId"] for w in words(JOB)} if GLOSSES[gid]["source"] == B.JOB_HEBREW_SOURCE]
        self.assertEqual(18, len(hebrew_source))
        self.assertEqual(1773, sum(g["source"].endswith("Hebrew check") for g in GLOSSES.values()))
        self.assertEqual(2160, sum("Hebrew check" in (g.get("note") or "") for g in GLOSSES.values()))
        self.assertEqual(2378, sum("Greek check:" in (g.get("note") or "") for g in GLOSSES.values()))
        self.assertEqual(1058, sum("Greek check" in g["source"] for g in GLOSSES.values()))
        self.assertEqual([], [ref for ref in TOKENS if "Greek check" in json.dumps(gloss_at(ref), ensure_ascii=False)])

    def test_learner_text_has_no_agent_or_process_words_and_no_job_exemption(self):
        ids = {w["glossId"] for w in words(JOB)}
        self.assertEqual({}, {gid: user_notes.agent_text_in(GLOSSES[gid]) for gid in ids if user_notes.agent_text_in(GLOSSES[gid])})
        for gid in ids:
            g = GLOSSES[gid]
            text = " ".join(filter(None, [g["primary"], g.get("note"), g.get("definition"), *g.get("senses", [])]))
            self.assertNotRegex(text, user_notes.DRAFT_OR_AGENT_WORDS, gid)
            self.assertNotIn("MY CALL", text, gid)
        self.assertEqual(set(), {k for k in user_notes.AGENT_EXEMPT_FIELDS if "_job" in k[0]})
        self.assertEqual(
            [("13.26#0", "scribis", "curated:scribis_write_job"), ("19.23#4", "scribantur", "curated:scribantur_job"), ("31.35#11", "scribat", "curated:scribat_job")],
            sorted((ref, w["la"], w["glossId"]) for ref, w in TOKENS.items() if "scrib" in w["la"].lower()),
        )

    def test_gloss_audit_fixes(self):
        for ref, gid, primary in AUDIT_FIXES:
            g = gloss_at(ref)
            self.assertEqual(primary, g["primary"], ref)
            if gid:
                self.assertEqual(gid, g["id"], ref)
        for ref, w in TOKENS.items():
            text = " ".join([GLOSSES[w["glossId"]]["primary"]]).lower()
            if w["la"][0].islower():
                self.assertNotIn("miriam", text, ref)
            self.assertNotIn("testicle", text if w["la"].lower() != "testiculorum" else "", ref)
            if w["la"][0].islower() and w["la"] != "behemoth":
                self.assertNotIn("proper name", text, ref)

    def test_earlier_books_keep_their_gloss_entries(self):
        for b in EARLIER:
            for w in words(b):
                self.assertNotIn("(Job)", GLOSSES[w["glossId"]]["source"], w["glossId"])

    def test_proper_name_style_and_no_lowercase_proper_names(self):
        ids = {w["glossId"] for w in words(JOB)}
        self.assertEqual([], [gid for gid in ids if re.search(r"\([^()]*\(", GLOSSES[gid]["primary"] + " " + (GLOSSES[gid].get("note") or ""))])
        self.assertEqual([], [gid for gid in ids if "\u2014 proper name" in GLOSSES[gid]["primary"]])
        bad = [ref for ref, w in TOKENS.items() if w["la"][0].islower() and "proper name" in GLOSSES[w["glossId"]]["primary"]]
        self.assertEqual(["40.10#1"], bad)
        self.assertEqual("Behemoth (proper name)", gloss_at("40.10#1")["primary"])
        cap = sorted({w["glossId"] for ref, w in TOKENS.items() if w["la"][0].islower() and GLOSSES[w["glossId"]]["primary"][:1].isupper() and GLOSSES[w["glossId"]]["primary"] not in ("I",) and not GLOSSES[w["glossId"]]["primary"].startswith(("I ", "I'"))})
        self.assertEqual(
            ["curated:behemoth_job", "curated:inferna_job", "curated:inferno_job", "curated:infernum_job", "curated:infernus_job", "curated:luna_o_moon", "curated:o", "curated:perditionem_job"],
            cap,
        )


if __name__ == "__main__":
    unittest.main()
