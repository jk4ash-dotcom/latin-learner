import gzip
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


def load_gz(rel):
    return json.loads(gzip.decompress((DATA / rel).read_bytes()))


CATALOG = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
GLOSSES = load_gz("glosses.json.gz")
ISA = load_gz("books/Isa.json.gz")
EARLIER = [load_gz(f"books/{b['osis']}.json.gz") for b in CATALOG["books"] if b["osis"] != "Isa"]
DRBO = {k: v for k, v in B.load_drbo_douay().items() if k.startswith("Isa.")}
TOKENS = {f"{v['chapter']}.{v['verse']}#{i}": w for v in ISA["verses"] for i, w in enumerate(v["words"])}


def words(pack):
    return [w for v in pack["verses"] for w in v["words"]]


class IsaiahPackTest(unittest.TestCase):
    def test_catalog_and_book_metadata(self):
        self.assertEqual("0.1.73-poc", CATALOG["version"])
        self.assertEqual(73, CATALOG["totals"]["books"])
        self.assertEqual(35809, CATALOG["totals"]["verses"])
        self.assertEqual(62585, CATALOG["totals"]["glosses"])
        self.assertEqual(0, CATALOG["totals"]["glossStubs"])
        self.assertEqual(0, CATALOG["totals"]["phoneticPending"])
        self.assertEqual(177, CATALOG["totals"]["englishGaps"])
        self.assertTrue(CATALOG["scope"].endswith("Wisdom, Ecclesiasticus, Isaias, Jeremias, Lamentations, Baruch, Ezechiel, Daniel, Osee, Joel, Amos, Abdias, Jonas, Micheas, Nahum, Habacuc, Sophonias, Aggeus, Zacharias, Malachias, 1 Machabees, 2 Machabees, Matthew, Mark, Luke, John, Acts, Romans, 1 Corinthians, 2 Corinthians, Galatians, Ephesians, Philippians, Colossians, 1 Thessalonians, 2 Thessalonians, 1 Timothy, 2 Timothy, Titus, Philemon, Hebrews, James, 1 Peter, 2 Peter, 1 John, 2 John, 3 John, Jude and Revelation (POC)"))
        self.assertTrue(CATALOG["navOrder"].endswith("Wisdom, Ecclesiasticus, Isaias, Jeremias, Lamentations, Baruch, Ezechiel, Daniel, Osee, Joel, Amos, Abdias, Jonas, Micheas, Nahum, Habacuc, Sophonias, Aggeus, Zacharias, Malachias, 1 Machabees, 2 Machabees, Matthew, Mark, Luke, John, Acts, Romans, 1 Corinthians, 2 Corinthians, Galatians, Ephesians, Philippians, Colossians, 1 Thessalonians, 2 Thessalonians, 1 Timothy, 2 Timothy, Titus, Philemon, Hebrews, James, 1 Peter, 2 Peter, 1 John, 2 John, 3 John, Jude, Revelation)"))
        self.assertEqual("0.1.47-poc", ISA["meta"]["version"])
        self.assertEqual("Isa", ISA["meta"]["book"])
        self.assertEqual("Isaias", ISA["meta"]["title"])
        self.assertEqual("Prophetic books", ISA["meta"]["division"])

    def test_counts_and_zero_stubs_or_pending_phonetics(self):
        self.assertEqual(66, len(ISA["chapters"]))
        self.assertEqual(1292, len(ISA["verses"]))
        ws = words(ISA)
        self.assertEqual(24658, len(ws))
        self.assertEqual(6191, len({w["lemmaId"] for w in ws}))
        self.assertEqual(0, sum(w["glossId"].startswith("stub:") for w in ws))
        self.assertEqual(0, sum(w["phoneticPending"] for w in ws))
        self.assertEqual(23, len(ISA["meta"]["gaps"]))

    def test_douay_matches_drbo_with_join_merge_and_restores(self):
        self.assertEqual(1292, len(DRBO))
        for v in ISA["verses"]:
            c, n = v["chapter"], v["verse"]
            if (c, n) == (46, 12):
                self.assertEqual("", v["english"]["text"])
                self.assertEqual("Isa.46.11", v["english"]["joinedWith"])
                continue
            if (c, n) == (45, 23):
                expected = DRBO["Isa.45.23"] + " " + DRBO["Isa.45.24"]
                self.assertEqual(expected, v["english"]["text"])
                continue
            sc, sn = B.ISAIAH_DOUAY_SOURCE.get((c, n), (c, n))
            self.assertEqual(DRBO[f"Isa.{sc}.{sn}"], v["english"]["text"], (c, n))

    def test_every_gloss_id_resolves_and_none_unused(self):
        used = {w["glossId"] for bk in EARLIER + [ISA] for w in words(bk)}
        self.assertEqual(set(), used - set(GLOSSES))
        self.assertEqual(set(), set(GLOSSES) - used)

    def test_hebrew_check_notes_and_sources(self):
        hebrew_applied = [g for g in GLOSSES.values() if g.get("source") == B.ISAIAH_HEBREW_SOURCE]
        self.assertEqual(35, len(hebrew_applied))
        self.assertTrue(all("Latin is broader; Hebrew check:" in (g.get("note") or "") for g in hebrew_applied))
        isa_hebrew_notes = [g for gid, g in GLOSSES.items() if gid.endswith("_isa") and "Hebrew check:" in (g.get("note") or "")]
        self.assertEqual(90, len(isa_hebrew_notes))
        total_hebrew_notes = [g for g in GLOSSES.values() if "Hebrew check:" in (g.get("note") or "")]
        self.assertEqual(2019, len(total_hebrew_notes))

    def test_future_perfect_lepra_and_agent_hygiene(self):
        fp_tokens = 0
        for ref, w in TOKENS.items():
            g = GLOSSES[w["glossId"]]
            note = g.get("note") or ""
            defn = (g.get("definition") or "").lower()
            if note == "Future perfect." or re.search(r"fut\. ?perf", defn):
                fp_tokens += 1
                self.assertIn("will have", g["primary"].lower(), (ref, g))
                self.assertEqual("Future perfect.", note, (ref, g))
        self.assertEqual(107, fp_tokens)
        lepra = [(ref, w["glossId"], GLOSSES[w["glossId"]]["primary"]) for ref, w in TOKENS.items() if "lepr" in (w["lemmaId"] or "")]
        self.assertEqual([("53.4#15", "curated:leprosum", "leprous person")], lepra)
        leaks = []
        for gid, g in GLOSSES.items():
            if not gid.endswith("_isa"):
                continue
            for field in ("primary", "note", "definition"):
                val = g.get(field) or ""
                if user_notes.DRAFT_OR_AGENT_WORDS.search(val):
                    leaks.append((gid, field, val))
                self.assertNotIn("skin disease", val.lower(), (gid, field, val))
        self.assertEqual([], leaks)


if __name__ == "__main__":
    unittest.main()
