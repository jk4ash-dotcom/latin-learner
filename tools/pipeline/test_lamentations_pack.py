import csv
import gzip
import hashlib
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "pipeline"))
import build_genesis_pack as B
import user_notes

DATA = ROOT / "app" / "src" / "main" / "assets" / "data"
FP_EXEMPT_PSUBJ = {"5.1#3"}
SCRIBA_SHA = "fa99908eb90c6c522dc2d82d160857ac4312942919f2b09a09afc1f923f8c503"
REUSE_SHA = "30adb226efd88ff973caa16b4ab7a2d88e9dfbeaf1b31f8bd80632e84601b0ee"
DRBO_SHA = "c9cc5294a4434b551e5f31e3442a3f5a0786c21c2a703592e94df2433930e2b9"
LETTERS = {
    "Aleph": "Aleph (Hebrew letter)", "Beth": "Beth (Hebrew letter)", "Ghimel": "Ghimel (Hebrew letter: Gimel)",
    "Daleth": "Daleth (Hebrew letter)", "He": "He (Hebrew letter)", "Vau": "Vau (Hebrew letter: Waw)",
    "Zain": "Zain (Hebrew letter: Zayin)", "Heth": "Heth (Hebrew letter)", "Teth": "Teth (Hebrew letter)",
    "Jod": "Jod (Hebrew letter: Yod)", "Caph": "Caph (Hebrew letter: Kaph)", "Lamed": "Lamed (Hebrew letter)",
    "Mem": "Mem (Hebrew letter)", "Nun": "Nun (Hebrew letter)", "Samech": "Samech (Hebrew letter)",
    "Ain": "Ain (Hebrew letter: Ayin)", "Phe": "Phe (Hebrew letter: Pe)", "Sade": "Sade (Hebrew letter: Tsade)",
    "Coph": "Coph (Hebrew letter: Qoph)", "Res": "Res (Hebrew letter: Resh)", "Sin": "Sin (Hebrew letter: Shin)",
    "Thau": "Thau (Hebrew letter: Taw)",
}
TRAPS = {
    "1.2#18": "dear ones", "4.5#10": "scarlet (robes)", "2.18#24": "apple (of the eye)",
    "1.15#14": "might crush (destroy)", "2.4#1": "drew", "3.12#1": "drew", "2.8#7": "stretched",
    "1.4#1": "ways", "1.4#13": "gates", "2.9#5": "gates", "1.18#13": "peoples", "2.3#15": "of the enemy",
    "2.7#11": "of the enemy", "1.22#8": "gather (as a vintage)!", "5.15#8": "choir", "2.16#19": "day",
}


def load_gz(rel):
    return json.loads(gzip.decompress((DATA / rel).read_bytes()))


CATALOG = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
GLOSSES = load_gz("glosses.json.gz")
LAM = load_gz("books/Lam.json.gz")
EARLIER = [load_gz(f"books/{b['osis']}.json.gz") for b in CATALOG["books"] if b["osis"] not in ("Lam", "Bar", "Ezek", "Dan", "Hos", "Joel", "Amos", "Obad", "Jonah", "Mic", "Nah", "Hab", "Zeph", "Hag", "Zech", "Mal", "1Macc", "2Macc", "Matt", "Mark", "Luke", "John", "Acts", "Rom", "1Cor", "2Cor", "Gal", "Eph", "Phil", "Col", "1Thess", "2Thess", "1Tim", "2Tim", "Titus", "Phlm", "Heb", "Jas", "1Pet", "2Pet", "1John", "2John", "3John", "Jude", "Rev")]
DRBO = B.load_drbo_douay()
TOKENS = {f"{v['chapter']}.{v['verse']}#{i}": w for v in LAM["verses"] for i, w in enumerate(v["words"])}


def words(pack):
    return [w for v in pack["verses"] for w in v["words"]]


class LamentationsPackTest(unittest.TestCase):
    def test_catalog_and_book_metadata(self):
        self.assertEqual("0.1.73-poc", CATALOG["version"])
        self.assertEqual(73, CATALOG["totals"]["books"])
        self.assertEqual(35809, CATALOG["totals"]["verses"])
        self.assertEqual(62667, CATALOG["totals"]["glosses"])
        self.assertEqual(612226, CATALOG["totals"]["glossHits"])
        self.assertEqual(594471, CATALOG["totals"]["glossCurated"])
        self.assertEqual(0, CATALOG["totals"]["glossStubs"])
        self.assertEqual(0, CATALOG["totals"]["phoneticPending"])
        self.assertEqual(177, CATALOG["totals"]["englishGaps"])
        self.assertEqual("Rev", CATALOG["books"][-1]["osis"])
        self.assertEqual("Acts", CATALOG["books"][-23]["osis"])
        self.assertEqual("Revelation", CATALOG["books"][-1]["title"])
        self.assertTrue(CATALOG["scope"].endswith("Wisdom, Ecclesiasticus, Isaias, Jeremias, Lamentations, Baruch, Ezechiel, Daniel, Osee, Joel, Amos, Abdias, Jonas, Micheas, Nahum, Habacuc, Sophonias, Aggeus, Zacharias, Malachias, 1 Machabees, 2 Machabees, Matthew, Mark, Luke, John, Acts, Romans, 1 Corinthians, 2 Corinthians, Galatians, Ephesians, Philippians, Colossians, 1 Thessalonians, 2 Thessalonians, 1 Timothy, 2 Timothy, Titus, Philemon, Hebrews, James, 1 Peter, 2 Peter, 1 John, 2 John, 3 John, Jude and Revelation (POC)"))
        self.assertTrue(CATALOG["navOrder"].endswith("Wisdom, Ecclesiasticus, Isaias, Jeremias, Lamentations, Baruch, Ezechiel, Daniel, Osee, Joel, Amos, Abdias, Jonas, Micheas, Nahum, Habacuc, Sophonias, Aggeus, Zacharias, Malachias, 1 Machabees, 2 Machabees, Matthew, Mark, Luke, John, Acts, Romans, 1 Corinthians, 2 Corinthians, Galatians, Ephesians, Philippians, Colossians, 1 Thessalonians, 2 Thessalonians, 1 Timothy, 2 Timothy, Titus, Philemon, Hebrews, James, 1 Peter, 2 Peter, 1 John, 2 John, 3 John, Jude, Revelation)"))
        self.assertEqual("0.1.49-poc", LAM["meta"]["version"])
        self.assertEqual("Lam", LAM["meta"]["book"])
        self.assertEqual("Lamentations", LAM["meta"]["title"])
        self.assertEqual("Prophetic books", LAM["meta"]["division"])
        jer = load_gz("books/Jer.json.gz")
        self.assertEqual("0.1.48-poc", jer["meta"]["version"])
        gradle = (ROOT / "app" / "build.gradle.kts").read_text(encoding="utf-8")
        self.assertIn("versionCode = 74", gradle)
        self.assertIn('versionName = "0.1.73-poc"', gradle)

    def test_counts_and_zero_stubs_or_pending_phonetics(self):
        self.assertEqual(5, len(LAM["chapters"]))
        self.assertEqual(154, len(LAM["verses"]))
        self.assertEqual([22, 22, 66, 22, 22], [len(c["verseIds"]) for c in LAM["chapters"]])
        ws = words(LAM)
        self.assertEqual(2431, len(ws))
        self.assertEqual(1091, len({w["lemmaId"] for w in ws}))
        self.assertEqual(0, sum(w["glossId"].startswith("stub:") for w in ws))
        self.assertEqual(0, sum(w["phoneticPending"] for w in ws))
        self.assertEqual([], LAM["meta"]["gaps"])
        report = json.loads((ROOT / "reports" / "pack_lam.json").read_text(encoding="utf-8"))
        self.assertEqual((5, 154, 2431, 1091, 1100, 892, 208, 0, 0, 0), tuple(report[k] for k in (
            "chapters", "verses", "tokens", "distinctForms", "scribaRows", "scribaRowsOnEarlierIds",
            "newGlossEntries", "glossStubTokens", "phoneticPending", "metaGaps")))

    def test_source_pins(self):
        self.assertEqual(SCRIBA_SHA, hashlib.sha256(B.LAMENTATIONS_SCRIBA_FINAL.read_bytes()).hexdigest())
        reuse = B.LAMENTATIONS_KEY_REUSE.read_bytes()
        self.assertEqual(REUSE_SHA, hashlib.sha256(reuse).hexdigest())
        self.assertNotIn(b"\r", reuse)
        rows = list(csv.DictReader(reuse.decode("utf-8").splitlines()))
        self.assertEqual(79, len(rows))
        self.assertEqual({"False"}, {r["same wording"] for r in rows})
        draft = json.loads(B.LAMENTATIONS_SCRIBA_FINAL.read_text(encoding="utf-8"))
        self.assertEqual("63afdcdf4c88ad24ed50e89de8a224f74168d063188610fa636cf0c74823ebda", draft["soferSweepSha256"])
        self.assertEqual(DRBO_SHA, hashlib.sha256(B.DRBO_DOUAY.read_bytes()).hexdigest())
        self.assertIn(DRBO_SHA, (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8"))
        self.assertIn(DRBO_SHA, (ROOT / "vendor" / "SOURCE_PINS.md").read_text(encoding="utf-8"))

    def test_douay_matches_drbo_exactly_and_prologue_is_not_verse_text(self):
        self.assertEqual(154, sum(k.startswith("Lam.") for k in DRBO))
        self.assertEqual({}, B.DOUAY_SOURCES["Lam"])
        self.assertEqual({}, B.DRBO_RESTORES["Lam"])
        self.assertEqual((3, 3), (len(B.LAMENTATIONS_DOUAY_FIXES), sum(len(f) for f in B.LAMENTATIONS_DOUAY_FIXES.values())))
        self.assertEqual({(2, 20), (4, 22), (5, 16)}, set(B.LAMENTATIONS_DOUAY_FIXES))
        for v in LAM["verses"]:
            self.assertEqual(DRBO[v["id"]], v["english"]["text"], v["id"])
            self.assertEqual("Douay-Rheims Challoner (eng-dra)", v["english"]["source"], v["id"])
        first = LAM["verses"][0]
        self.assertTrue(first["latin"].startswith("Prologus"))
        self.assertEqual(
            "Aleph. How doth the city sit solitary that was full of people! how is the mistress of the Gentiles become as a widow: the princes of provinces made tributary!",
            first["english"]["text"])
        self.assertFalse(any("Prayer of Jeremias" in v["english"]["text"] for v in LAM["verses"]))
        sources = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
        self.assertIn("Prologue and chapter 5 heading", sources)

    def test_every_gloss_id_resolves_and_none_unused(self):
        used = {w["glossId"] for bk in EARLIER + [LAM, load_gz("books/Bar.json.gz"), load_gz("books/Ezek.json.gz"), load_gz("books/Dan.json.gz")] + [load_gz("books/Hos.json.gz")] + [load_gz("books/Joel.json.gz")] + [load_gz("books/Amos.json.gz")] + [load_gz("books/Obad.json.gz")] + [load_gz("books/Jonah.json.gz")] + [load_gz("books/Mic.json.gz")] + [load_gz("books/Nah.json.gz")] + [load_gz("books/Hab.json.gz")] + [load_gz("books/Zeph.json.gz")] + [load_gz("books/Hag.json.gz")] + [load_gz("books/Zech.json.gz")] + [load_gz("books/Mal.json.gz")] + [load_gz("books/1Macc.json.gz")] + [load_gz("books/2Macc.json.gz")] + [load_gz("books/Matt.json.gz")] + [load_gz("books/Mark.json.gz")] + [load_gz("books/Luke.json.gz")] + [load_gz("books/John.json.gz")] + [load_gz("books/Acts.json.gz")] + [load_gz("books/Rom.json.gz")] + [load_gz("books/1Cor.json.gz")] + [load_gz("books/2Cor.json.gz")] + [load_gz("books/Gal.json.gz")] + [load_gz("books/Eph.json.gz")] + [load_gz("books/Phil.json.gz")] + [load_gz("books/Col.json.gz")] + [load_gz("books/1Thess.json.gz")] + [load_gz("books/2Thess.json.gz")] + [load_gz("books/1Tim.json.gz")] + [load_gz("books/2Tim.json.gz")] + [load_gz("books/Titus.json.gz")] + [load_gz("books/Phlm.json.gz")] + [load_gz("books/Heb.json.gz")] + [load_gz("books/Jas.json.gz")] + [load_gz("books/1Pet.json.gz")] + [load_gz("books/2Pet.json.gz")] + [load_gz("books/1John.json.gz")] + [load_gz("books/2John.json.gz")] + [load_gz("books/3John.json.gz")] + [load_gz("books/Jude.json.gz")] + [load_gz("books/Rev.json.gz")] for w in words(bk)}
        self.assertEqual(set(), used - set(GLOSSES))
        self.assertEqual(set(), set(GLOSSES) - used)

    def test_own_ids_are_lam_suffixed_and_earlier_books_do_not_use_them(self):
        own = {gid for gid in GLOSSES if gid.endswith("_lam")}
        self.assertEqual(208, len(own))
        lam_ids = {w["glossId"] for w in words(LAM)}
        self.assertEqual(1100, len(lam_ids))
        self.assertEqual(own, {gid for gid in lam_ids if gid.endswith("_lam")})
        earlier_ids = {w["glossId"] for bk in EARLIER for w in words(bk)}
        self.assertEqual(set(), own & earlier_ids)
        self.assertEqual(892, len(lam_ids - own))

    def test_acrostic_letters_and_homograph_traps(self):
        letters = 0
        for v in LAM["verses"]:
            if v["chapter"] > 4:
                continue
            w = v["words"][31] if v["id"] == "Lam.1.1" else v["words"][0]
            self.assertIn(w["la"], LETTERS, v["id"])
            self.assertEqual(LETTERS[w["la"]], GLOSSES[w["glossId"]]["primary"], v["id"])
            letters += 1
        self.assertEqual(132, letters)
        self.assertEqual(22, len(LETTERS))
        for ref, primary in TRAPS.items():
            self.assertEqual(primary, GLOSSES[TOKENS[ref]["glossId"]]["primary"], ref)

    def test_hebrew_check_notes_and_sources(self):
        applied = [g for g in GLOSSES.values() if g.get("source") == B.LAMENTATIONS_HEBREW_SOURCE]
        self.assertEqual(7, len(applied))
        self.assertTrue(all("Latin is broader; Hebrew check:" in (g.get("note") or "") for g in applied))
        lam_hebrew = [g for gid, g in GLOSSES.items() if gid.endswith("_lam") and "Hebrew check:" in (g.get("note") or "")]
        self.assertEqual(27, len(lam_hebrew))
        self.assertEqual(1773, sum(g["source"].endswith("Hebrew check") for g in GLOSSES.values()))
        self.assertEqual(2019, sum("Hebrew check:" in (g.get("note") or "") for g in GLOSSES.values()))

    def test_future_perfect_exemptions_lepra_and_agent_hygiene(self):
        fp_tokens = 0
        for ref, w in TOKENS.items():
            g = GLOSSES[w["glossId"]]
            note = g.get("note") or ""
            defn = (g.get("definition") or "").lower()
            if note == "Future perfect." or re.search(r"fut\. ?perf", defn):
                fp_tokens += 1
                self.assertNotIn(ref, FP_EXEMPT_PSUBJ, ref)
                self.assertIn("will have", g["primary"].lower(), (ref, g))
                self.assertEqual("Future perfect.", note, (ref, g))
        self.assertEqual(4, fp_tokens)
        for ref in sorted(FP_EXEMPT_PSUBJ):
            g = GLOSSES[TOKENS[ref]["glossId"]]
            self.assertNotEqual("Future perfect.", g.get("note") or "", ref)
            self.assertNotIn("will have", g["primary"].lower(), (ref, g))
            self.assertIn("perf. subj", g.get("definition") or "", (ref, g))
        lepra = [(ref, w["glossId"]) for ref, w in TOKENS.items() if "lepr" in (w["lemmaId"] or "")]
        self.assertEqual([], lepra)
        leaks = []
        for gid, g in GLOSSES.items():
            if not gid.endswith("_lam"):
                continue
            for field in ("primary", "note", "definition"):
                val = g.get(field) or ""
                if user_notes.DRAFT_OR_AGENT_WORDS.search(val):
                    leaks.append((gid, field, val))
                self.assertNotIn("skin disease", val.lower(), (gid, field, val))
        self.assertEqual([], leaks)


if __name__ == "__main__":
    unittest.main()
