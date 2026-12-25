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
SCRIBA_SHA = "27c0ec81959ccd33e3e3b1e0a5ecfc33bc7e521295c45d6cf8348b8257673d2b"
DRBO_SHA = "c9cc5294a4434b551e5f31e3442a3f5a0786c21c2a703592e94df2433930e2b9"


def load(rel: str):
    return json.loads(gzip.decompress((DATA / rel).read_bytes()))


def words(book):
    return [w for verse in book["verses"] for w in verse["words"]]


GLOSSES = load("glosses.json.gz")
EARLIER_BOOKS = ("Gen", "Exo", "Lev", "Num", "Deut", "Josh", "Judg", "Ruth", "1Sam", "2Sam", "1Kgs", "2Kgs", "1Chr", "2Chr", "Ezra", "Neh", "Tob", "Jdt", "Esth", "Job")
EARLIER = [load(f"books/{osis}.json.gz") for osis in EARLIER_BOOKS]
PS = load("books/Ps.json.gz")
CATALOG = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
TOKENS = {f"{v['chapter']}.{v['verse']}#{i}": w for v in PS["verses"] for i, w in enumerate(v["words"])}
VERSES = {f"{v['chapter']}.{v['verse']}": v for v in PS["verses"]}
DRBO = {k: t for k, t in B.load_drbo_douay().items() if k.startswith("Ps.")}
SOURCES = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
PINS = (ROOT / "vendor" / "SOURCE_PINS.md").read_text(encoding="utf-8")

FP_EXEMPT_PSUBJ = {
    "16.15#9": "curated:apparuerit",
    "21.12#1": "curated:discesseris_ps",
    "21.20#4": "curated:elongaveris_ps",
    "24.7#7": "curated:memineris",
    "36.1#8": "curated:zelaveris_ps",
    "37.22#7": "curated:discesseris_ps",
    "39.18#20": "curated:tardaveris_ps",
    "48.17#1": "curated:timueris_ps",
    "54.2#6": "curated:despexeris_2sam",
    "69.1#8": "curated:fecerit",
    "78.8#1": "curated:memineris",
    "91.8#7": "curated:apparuerint",
    "108.2#4": "curated:tacueris_ps",
    "126.1#15": "curated:custodierit",
    "126.2#14": "curated:dederit_1chr",
    "138.19#1": "curated:occideris_1sam",
}

HEBREW_LETTERS = {
    "Aleph": "Aleph (Hebrew letter)", "Beth": "Beth (Hebrew letter)", "Ghimel": "Ghimel (Hebrew letter: Gimel)",
    "Daleth": "Daleth (Hebrew letter)", "He": "He (Hebrew letter)", "Vau": "Vau (Hebrew letter: Waw)",
    "Zain": "Zain (Hebrew letter: Zayin)", "Heth": "Heth (Hebrew letter)", "Teth": "Teth (Hebrew letter)",
    "Jod": "Jod (Hebrew letter: Yod)", "Caph": "Caph (Hebrew letter: Kaph)", "Lamed": "Lamed (Hebrew letter)",
    "Mem": "Mem (Hebrew letter)", "Nun": "Nun (Hebrew letter)", "Samech": "Samech (Hebrew letter)",
    "Ain": "Ain (Hebrew letter: Ayin)", "Phe": "Phe (Hebrew letter: Pe)", "Sade": "Sade (Hebrew letter: Tsade)",
    "Coph": "Coph (Hebrew letter: Qoph)", "Res": "Res (Hebrew letter: Resh)", "Sin": "Sin (Hebrew letter: Shin)",
    "Tau": "Tau (Hebrew letter: Taw)",
}

AUDIT_FIXES = {
    "curated:nescivi_ps": "I knew not",
    "curated:susceptor_ps": "protector (supporter)",
    "curated:clamavi_ps": "I cried",
    "curated:soporatus_ps": "fallen asleep",
    "curated:exsurrexi_ps": "I arose",
    "curated:deargentatae_ps": "covered with silver",
    "curated:flagellatus_ps": "scourged",
    "curated:infixae_ps": "stuck fast",
    "curated:laudans_ps": "praising",
    "curated:exspectavi_ps": "I waited for",
    "curated:exspectaverunt_ps": "they waited for",
    "curated:habiti_ps": "counted (held)",
    "curated:interemptorum_ps": "of the slain",
    "curated:laudes_2chr_ps": "praises",
    "curated:laudabant_2chr_ps": "praised",
    "curated:laudatio_job_ps": "praise",
    "curated:angeli_ps": "of the angel",
    "curated:hostias_ps": "grain offerings",
}


def scriba_tokens():
    tokens = {}
    for row in B.psalms_rows():
        for ref in row["tokenRefs"].split():
            tokens[ref] = row
    return tokens


def gloss_at(ref: str) -> dict:
    return GLOSSES[TOKENS[ref]["glossId"]]


class PsalmsPackTest(unittest.TestCase):
    def test_scriba_file_is_pinned_by_hash_and_row_count(self):
        raw = B.PSALMS_SCRIBA_FINAL.read_bytes()
        self.assertEqual(SCRIBA_SHA, hashlib.sha256(raw).hexdigest())
        self.assertEqual(B.PSALMS_SCRIBA_SHA256, hashlib.sha256(raw).hexdigest())
        self.assertEqual(5813, len(json.loads(raw)["rows"]))
        self.assertEqual(5813, B.PSALMS_SCRIBA_ROWS)
        self.assertIn(B.PSALMS_SCRIBA_SHA256, SOURCES)

    def test_a_tampered_or_unfinished_scriba_file_is_refused(self):
        data = json.loads(B.PSALMS_SCRIBA_FINAL.read_text(encoding="utf-8"))
        data["rows"][0]["proposedPrimary"] += " x"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "final.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            with mock.patch.object(B, "PSALMS_SCRIBA_FINAL", path), self.assertRaises(AssertionError):
                B.psalms_rows()
            data["rows"][0]["status"] = "draft"
            path.write_text(json.dumps(data), encoding="utf-8")
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            with mock.patch.object(B, "PSALMS_SCRIBA_FINAL", path), mock.patch.object(B, "PSALMS_SCRIBA_SHA256", digest), self.assertRaises(ValueError):
                B.psalms_rows()

    def test_every_token_has_exactly_one_scriba_row_and_ships_its_gloss(self):
        rows = B.psalms_rows()
        refs = [ref for row in rows for ref in row["tokenRefs"].split()]
        self.assertEqual(len(refs), len(set(refs)))
        self.assertEqual(30335, len(refs))
        self.assertEqual((150, 2527, 30335), (len(PS["chapters"]), len(PS["verses"]), len(words(PS))))
        self.assertEqual(5703, len({w["la"].lower() for w in words(PS)}))
        reviewed = scriba_tokens()
        self.assertEqual(set(TOKENS), set(reviewed))
        for ref, row in reviewed.items():
            w = TOKENS[ref]
            self.assertIn(w["la"], row["surfaceForms"], ref)
            primary, _note = B.scriba_row_text(row)
            self.assertEqual(primary, GLOSSES[w["glossId"]]["primary"], ref)

    def test_every_new_key_carries_the_psalms_suffix(self):
        ids = {w["glossId"] for w in words(PS)}
        earlier = {w["glossId"] for b in EARLIER for w in words(b)}
        self.assertEqual(2378, len(ids - earlier))
        for gid in ids - earlier:
            self.assertTrue(gid.endswith("_ps"), gid)
            self.assertIn("senses", GLOSSES[gid], gid)
        self.assertEqual(3435, len(ids & earlier))
        self.assertEqual(5813, len(ids))
        self.assertEqual(62667, len(GLOSSES))

    def test_every_token_has_a_reviewed_gloss_and_a_phonetic(self):
        for w in words(PS):
            self.assertIn(w["glossId"], GLOSSES)
            self.assertFalse(w["glossId"].startswith("stub:"), w["glossId"])
            self.assertFalse(w["phoneticPending"], w["la"])

    def test_douay_matches_drbo_with_joined_merged_restored_and_remapped_verses(self):
        self.assertEqual({(19, 10): (19, 9), (28, 11): (28, 10), (150, 6): (150, 5)}, B.DOUAY_JOINED["Ps"])
        self.assertEqual({(15, 10), (42, 5), (125, 6), (135, 26)}, set(B.DOUAY_DRBO_MERGED["Ps"]))
        self.assertEqual({(15, 10), (42, 5), (72, 5), (72, 6), (125, 6), (127, 3), (135, 26), (141, 4), (144, 13)}, set(B.DRBO_RESTORES["Ps"]))
        self.assertEqual(37, len(B.PSALMS_DRBO_SOURCE))
        self.assertEqual((9, 101), B.PSALMS_DRBO_SOURCE[(9, 22)])
        self.assertEqual((115, 10), B.PSALMS_DRBO_SOURCE[(115, 1)])
        self.assertEqual((147, 12), B.PSALMS_DRBO_SOURCE[(147, 1)])
        self.assertEqual(2528, len(DRBO))
        self.assertEqual([(104, 123), (285, 302)], [(len(t), sum(len(f) for f in t.values())) for t in B.DOUAY_FIXES["Ps"]])
        for v in PS["verses"]:
            c, vv = v["chapter"], v["verse"]
            eng = v["english"]
            if (c, vv) in B.DOUAY_JOINED["Ps"]:
                host = B.DOUAY_JOINED["Ps"][(c, vv)]
                self.assertEqual("", eng["text"], v["id"])
                self.assertEqual(f"Ps.{host[0]}.{host[1]}", eng["joinedWith"], v["id"])
                continue
            self.assertNotIn("joinedWith", eng, v["id"])
            if (c, vv) in B.DOUAY_DRBO_MERGED["Ps"]:
                want = " ".join(DRBO[f"Ps.{a}.{b}"] for a, b in B.DOUAY_DRBO_MERGED["Ps"][(c, vv)])
            else:
                sc, sv = B.PSALMS_DRBO_SOURCE.get((c, vv), (c, vv))
                want = DRBO[f"Ps.{sc}.{sv}"]
            self.assertEqual(want, eng["text"], v["id"])
            if (c, vv) in B.DRBO_RESTORES["Ps"]:
                self.assertEqual(B.DRBO_RESTORE_SOURCE, eng["source"], v["id"])
            self.assertNotIn("Hebrews Psalm", eng["text"], v["id"])
            self.assertNotIn("dummy", eng["text"].lower(), v["id"])
        gaps = PS["meta"]["gaps"]
        self.assertEqual(12, len(gaps))
        self.assertEqual(9, sum(g["resolution"] == "drbo_restore" for g in gaps))
        self.assertEqual(3, sum(g["resolution"] == "joined_with_previous" for g in gaps))

    def test_drbo_psalms_pages_are_in_the_single_drbo_pin(self):
        raw = B.DRBO_DOUAY.read_bytes()
        self.assertEqual(DRBO_SHA, hashlib.sha256(raw).hexdigest())
        self.assertEqual(DRBO_SHA, B.DRBO_DOUAY_SHA256)
        pin = json.loads(raw)
        pages = [u for u in pin["pages"] if "/chapter/21" in u]
        self.assertEqual([f"https://www.drbo.org/chapter/21{c:03d}.htm" for c in range(1, 151)], pages)
        self.assertEqual(1334, len(pin["pages"]))
        self.assertIn(DRBO_SHA, SOURCES)
        self.assertIn(DRBO_SHA, PINS)

    def test_psalm_118_hebrew_letters_are_glossed_and_not_in_the_english(self):
        found = {}
        for v in PS["verses"]:
            if v["chapter"] != 118:
                continue
            for w in v["words"]:
                la = w["la"].strip(".,;:")
                if la in HEBREW_LETTERS:
                    found[la] = GLOSSES[w["glossId"]]["primary"]
            for letter in HEBREW_LETTERS:
                self.assertIsNone(re.search(rf"\b{letter}\b", v["english"]["text"]), (v["id"], letter))
        self.assertEqual(HEBREW_LETTERS, found)
        self.assertEqual(22, len(found))

    def test_catalog_lists_psalms_after_job(self):
        books = CATALOG["books"]
        self.assertEqual([*EARLIER_BOOKS, "Ps", "Prov", "Eccl", "Song", "Wis", "Sir", "Isa", "Jer", "Lam", "Bar", "Ezek", "Dan", "Hos", "Joel", "Amos", "Obad", "Jonah", "Mic", "Nah", "Hab", "Zeph", "Hag", "Zech", "Mal", "1Macc", "2Macc", "Matt", "Mark", "Luke", "John", "Acts", "Rom", "1Cor", "2Cor", "Gal", "Eph", "Phil", "Col", "1Thess", "2Thess", "1Tim", "2Tim", "Titus", "Phlm", "Heb", "Jas", "1Pet", "2Pet", "1John", "2John", "3John", "Jude", "Rev"], [b["osis"] for b in books])
        book = next(b for b in books if b["osis"] == "Ps")
        self.assertEqual(("Psalms", 20, 150, 2527, "data/books/Ps.json.gz"), (book["title"], book["order"], book["chapters"], book["verses"], book["assetGz"]))
        self.assertEqual(("0.1.73-poc", "0.1.73-poc", 73, 35809, 0, 0), (B.PACK_VERSION, CATALOG["version"], CATALOG["totals"]["books"], CATALOG["totals"]["verses"], CATALOG["totals"]["glossStubs"], CATALOG["totals"]["phoneticPending"]))
        self.assertTrue(CATALOG["navOrder"].endswith("Esther, Job, Psalms, Proverbs, Ecclesiastes, Canticle of Canticles, Wisdom, Ecclesiasticus, Isaias, Jeremias, Lamentations, Baruch, Ezechiel, Daniel, Osee, Joel, Amos, Abdias, Jonas, Micheas, Nahum, Habacuc, Sophonias, Aggeus, Zacharias, Malachias, 1 Machabees, 2 Machabees, Matthew, Mark, Luke, John, Acts, Romans, 1 Corinthians, 2 Corinthians, Galatians, Ephesians, Philippians, Colossians, 1 Thessalonians, 2 Thessalonians, 1 Timothy, 2 Timothy, Titus, Philemon, Hebrews, James, 1 Peter, 2 Peter, 1 John, 2 John, 3 John, Jude, Revelation)"))
        self.assertEqual("0.1.41-poc", PS["meta"]["version"])

    def test_future_perfect_tokens_read_will_have_with_the_exact_note(self):
        checked = []
        for row in B.psalms_rows():
            if not (re.search(r"fut\. ?perf", row["parse"] or "") or row["note"] == "Future perfect."):
                continue
            for ref in row["tokenRefs"].split():
                checked.append(ref)
                g = gloss_at(ref)
                self.assertIn("will have", g["primary"], ref)
                self.assertEqual("Future perfect.", g["note"], ref)
                self.assertNotIn(ref, FP_EXEMPT_PSUBJ, ref)
        self.assertEqual(60, len(checked))
        psubj = {ref for ref, w in TOKENS.items() if re.search(r"(?<![im])(?<!plu)perf\. subj\.", GLOSSES[w["glossId"]].get("definition") or "") and ref not in checked}
        self.assertEqual(set(FP_EXEMPT_PSUBJ), psubj)
        self.assertEqual(16, len(FP_EXEMPT_PSUBJ))
        for ref, gid in FP_EXEMPT_PSUBJ.items():
            g = gloss_at(ref)
            self.assertEqual(gid, g["id"], ref)
            self.assertIn("perf. subj.", g["definition"], ref)
            self.assertNotIn("will have", g["primary"], ref)

    def test_no_lepra_tokens_and_no_skin_disease_wording(self):
        self.assertEqual([], [ref for ref, w in TOKENS.items() if "lepr" in w["la"].lower()])
        for gid in {w["glossId"] for w in words(PS)}:
            self.assertNotIn("skin disease", json.dumps(GLOSSES[gid], ensure_ascii=False).lower(), gid)

    def test_hebrew_check_rows_keep_the_future_perfect_note(self):
        rows = B.psalms_rows()
        noted = [r for r in rows if "Hebrew check" in (r["note"] or "")]
        self.assertEqual(141, len(noted))
        self.assertEqual(315, sum(len(r["tokenRefs"].split()) for r in noted))
        self.assertEqual(37, sum(r["hebrewCheck"] == "applied" for r in rows))
        self.assertEqual(76, sum("Latin is broader; Hebrew check:" in (gloss_at(ref).get("note") or "") for ref in TOKENS))
        for ref in TOKENS:
            g = gloss_at(ref)
            if g.get("note") == "Future perfect.":
                self.assertNotIn("Hebrew check", g["note"], ref)
        ids = {w["glossId"] for w in words(PS)}
        self.assertEqual(37, sum(1 for gid in ids if GLOSSES[gid]["source"] == B.PSALMS_HEBREW_SOURCE))
        self.assertEqual(1773, sum(g["source"].endswith("Hebrew check") for g in GLOSSES.values()))
        self.assertEqual(2160, sum("Hebrew check" in (g.get("note") or "") for g in GLOSSES.values()))
        self.assertEqual(2378, sum("Greek check:" in (g.get("note") or "") for g in GLOSSES.values()))
        self.assertEqual(1058, sum("Greek check" in g["source"] for g in GLOSSES.values()))
        self.assertEqual([], [ref for ref in TOKENS if "Greek check" in json.dumps(gloss_at(ref), ensure_ascii=False)])

    def test_learner_text_has_no_agent_or_process_words_except_the_scribae_exemption(self):
        ids = {w["glossId"] for w in words(PS)}
        self.assertEqual({}, {gid: user_notes.agent_text_in(GLOSSES[gid]) for gid in ids if user_notes.agent_text_in(GLOSSES[gid])})
        exempt = {("curated:scribae_ps", "definition"): "scriba; noun m. gen. sg."}
        self.assertEqual(exempt, {k: v for k, v in user_notes.AGENT_EXEMPT_FIELDS.items() if "_ps" in k[0]})
        for gid in ids:
            g = GLOSSES[gid]
            fields = [("primary", g["primary"]), ("note", g.get("note")), ("definition", g.get("definition")), *[("senses", s) for s in g.get("senses", [])]]
            for field, text in fields:
                if not text or exempt.get((gid, field)) == text:
                    continue
                self.assertNotRegex(text, user_notes.DRAFT_OR_AGENT_WORDS, (gid, field))
                self.assertNotIn("MY CALL", text, gid)
        self.assertEqual("scriba; noun m. gen. sg.", GLOSSES["curated:scribae_ps"]["definition"])
        self.assertEqual("curated:scribae_ps", TOKENS["44.2#13"]["glossId"])
        self.assertEqual(
            [("44.2#13", "scribæ", "curated:scribae_ps"), ("44.2#15", "scribentis", "curated:scribentis_ps"), ("68.29#8", "scribantur", "curated:scribantur_job"), ("101.19#0", "Scribantur", "curated:scribantur_job"), ("138.16#10", "scribentur", "curated:scribentur_ps")],
            sorted(((ref, w["la"], w["glossId"]) for ref, w in TOKENS.items() if "scrib" in w["la"].lower()), key=lambda t: tuple(int(x) for x in t[0].replace("#", ".").split("."))),
        )

    def test_gloss_audit_fixes(self):
        for gid, primary in AUDIT_FIXES.items():
            self.assertEqual(primary, GLOSSES[gid]["primary"], gid)
        for gid in ("curated:laudes_2chr", "curated:laudabant_2chr"):
            self.assertEqual("recommend", GLOSSES[gid]["primary"], gid)
        self.assertEqual("commendation", GLOSSES["curated:laudatio_job"]["primary"])
        ids = {w["glossId"] for w in words(PS)}
        bad = re.compile(r"lookout|recommend|noted know|bestir|contractor|rent to sleep|prize!|will prize|to prize|floged|triped|\b(?:run|stop|cut)ing", re.I)
        self.assertEqual([], sorted(gid for gid in ids if gid.endswith("_ps") and bad.search(GLOSSES[gid]["primary"])))

    def test_earlier_books_keep_their_gloss_entries(self):
        for b in EARLIER:
            for w in words(b):
                self.assertNotIn("(Psalms)", GLOSSES[w["glossId"]]["source"], w["glossId"])

    def test_proper_names_and_no_lowercase_proper_names(self):
        ids = {w["glossId"] for w in words(PS)}
        self.assertEqual([], [gid for gid in ids if re.search(r"\([^()]*\(", GLOSSES[gid]["primary"] + " " + (GLOSSES[gid].get("note") or ""))])
        self.assertEqual([], [ref for ref, w in TOKENS.items() if w["la"][0].islower() and "proper name" in GLOSSES[w["glossId"]]["primary"]])
        cap = sorted({w["glossId"] for ref, w in TOKENS.items() if w["la"][0].islower() and GLOSSES[w["glossId"]]["primary"][:1].isupper() and not GLOSSES[w["glossId"]]["primary"].startswith("I")})
        self.assertEqual(
            ["curated:deum_num", "curated:deus_3_ps", "curated:deus_num", "curated:draco_ps", "curated:inferno_ps", "curated:infernum_ps", "curated:luna_o_moon", "curated:o", "curated:perditione_ps", "curated:popule", "curated:potentissime_ps"],
            cap,
        )


if __name__ == "__main__":
    unittest.main()
