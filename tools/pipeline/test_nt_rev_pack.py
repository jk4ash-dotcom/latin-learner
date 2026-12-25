import csv
import gzip
import hashlib
import io
import json
import re
import subprocess
import sys
import tokenize
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "pipeline"))
import build_genesis_pack as B
import user_notes

ASSETS = ROOT / "app" / "src" / "main" / "assets" / "data"
REPORTS = ROOT / "reports"
DATA = ROOT / "tools" / "pipeline" / "data"
CATALOG = json.loads((ASSETS / "catalog.json").read_text(encoding="utf-8"))
GLOSSES = json.loads(gzip.decompress((ASSETS / "glosses.json.gz").read_bytes()))
DRBO_FILE = json.loads(B.DRBO_DOUAY.read_text(encoding="utf-8"))
DRBO = DRBO_FILE["verses"]
SOURCES_MD = (ROOT / "docs" / "SOURCES.md").read_text(encoding="utf-8")
BASE = "ce21450f2a3f30e8b1de50d20f2bf436d44c5a1b"
EARLIER = [
    "Gen", "Exo", "Lev", "Num", "Deut", "Josh", "Judg", "Ruth", "1Sam", "2Sam",
    "1Kgs", "2Kgs", "1Chr", "2Chr", "Ezra", "Neh", "Tob", "Jdt", "Esth", "Job",
    "Ps", "Prov", "Eccl", "Song", "Wis", "Sir", "Isa", "Jer", "Lam", "Bar",
    "Ezek", "Dan", "Hos", "Joel", "Amos", "Obad", "Jonah", "Mic", "Nah", "Hab",
    "Zeph", "Hag", "Zech", "Mal", "1Macc", "2Macc", "Matt", "Mark", "Luke", "John",
    "Acts", "Rom", "1Cor", "2Cor", "Gal", "Eph", "Phil", "Col", "1Thess", "2Thess",
    "1Tim", "2Tim", "Titus", "Phlm", "Heb", "Jas", "1Pet", "2Pet", "1John", "2John",
    "3John", "Jude",
]
REV_PACK = json.loads(gzip.decompress((ASSETS / "books" / "Rev.json.gz").read_bytes()))
REV_REPORT = json.loads((REPORTS / "pack_revelation.json").read_text(encoding="utf-8"))
REV_DATA = json.loads((DATA / "revelation_scriba_final.json").read_text(encoding="utf-8"))
REV_SHA = "763f57d2ec3cab656bd7833c3aebe29d2ae3b10e1ecbc0ffe097fa6ce490c519"


def _git_show(spec: str) -> bytes:
    proc = subprocess.run(
        ["git", "-C", str(ROOT), "show", spec],
        check=True,
        capture_output=True,
    )
    return proc.stdout


def _word_at(chapter: int, verse: int, surface: str) -> list[dict]:
    vid = f"Rev.{chapter}.{verse}"
    for v in REV_PACK["verses"]:
        if v["id"] == vid:
            return [w for w in v["words"] if w["la"] == surface]
    return []


class NtRevPackTest(unittest.TestCase):
    def test_catalog_and_full_catholic_canon(self):
        self.assertEqual("0.1.73-poc", CATALOG["version"])
        self.assertEqual(73, CATALOG["totals"]["books"])
        self.assertEqual(73, len(CATALOG["books"]))
        self.assertEqual(35809, CATALOG["totals"]["verses"])
        self.assertEqual(62585, CATALOG["totals"]["glosses"])
        self.assertEqual(0, CATALOG["totals"]["glossStubs"])
        self.assertEqual(0, CATALOG["totals"]["phoneticPending"])
        self.assertTrue(CATALOG["navOrder"].endswith("1 John, 2 John, 3 John, Jude, Revelation)"))
        self.assertTrue(CATALOG["scope"].endswith("3 John, Jude and Revelation (POC)"))
        entry = CATALOG["books"][-1]
        self.assertEqual("Rev", entry["osis"])
        self.assertEqual("Revelation", entry["title"])
        self.assertEqual("Apocalypse", entry["division"])
        self.assertEqual(72, entry["order"])
        self.assertEqual(22, entry["chapters"])
        self.assertEqual(405, entry["verses"])

    def test_rev_report_and_data_counts(self):
        self.assertEqual("Rev", REV_REPORT["book"])
        self.assertEqual(22, REV_REPORT["chapters"])
        self.assertEqual(405, REV_REPORT["verses"])
        self.assertEqual(8483, REV_REPORT["tokens"])
        self.assertEqual(2147, REV_REPORT["distinctWords"])
        self.assertEqual(0, REV_REPORT["glossStubTokens"])
        self.assertEqual(8483, REV_REPORT["curatedTokens"])
        self.assertEqual(0, REV_REPORT["whitakerTokens"])
        self.assertEqual(0, REV_REPORT["phoneticPending"])
        self.assertEqual(0, REV_REPORT["metaGaps"])
        self.assertEqual(1732, REV_REPORT["scribaRowsOnEarlierIds"])
        self.assertEqual(464, REV_REPORT["newGlossEntries"])
        raw = (DATA / "revelation_scriba_final.json").read_bytes()
        self.assertEqual(REV_SHA, hashlib.sha256(raw).hexdigest())
        self.assertEqual(2196, len(REV_DATA["rows"]))
        csv_raw = (DATA / "revelation_key_reuse_map.csv").read_bytes()
        self.assertNotIn(b"\r", csv_raw)
        rows = list(csv.DictReader(io.StringIO(csv_raw.decode("utf-8"))))
        self.assertEqual(1732, len(rows))
        self.assertTrue(all(r["same wording"] == "False" for r in rows))

    def test_earlier_books_and_glosses_byte_identical(self):
        for osis in EARLIER:
            shipped = (ASSETS / "books" / f"{osis}.json.gz").read_bytes()
            pinned = _git_show(f"{BASE}:app/src/main/assets/data/books/{osis}.json.gz")
            self.assertEqual(pinned, shipped, f"{osis} drifted from {BASE}")
        old_glosses = json.loads(gzip.decompress(_git_show(f"{BASE}:app/src/main/assets/data/glosses.json.gz")))
        self.assertEqual(62121, len(old_glosses))
        for gid, entry in old_glosses.items():
            self.assertEqual(entry, GLOSSES.get(gid), f"earlier gloss {gid} changed")
        self.assertEqual(464, len(GLOSSES) - len(old_glosses))

    def test_drbo_parity_and_vendor_hashes(self):
        self.assertEqual(1334, len(DRBO_FILE["pages"]))
        self.assertEqual(35804, len(DRBO))
        self.assertIn(B.DRBO_DOUAY_SHA256, SOURCES_MD)
        lat_sha = hashlib.sha256(B.VULGATE_REVELATION.read_bytes()).hexdigest()
        eng_sha = hashlib.sha256(B.DOUAY_REVELATION.read_bytes()).hexdigest()
        self.assertIn(lat_sha, SOURCES_MD)
        self.assertIn(eng_sha, SOURCES_MD)
        for v in REV_PACK["verses"]:
            self.assertEqual(DRBO[v["id"]], v["english"]["text"], v["id"])

    def test_no_ot_leaks_and_agent_hygiene(self):
        ot_note_re = re.compile(r"(Hebrew check|Aramaic check|Masoretic|YHWH|Tetragrammaton|\bGenesis\b)", re.I)
        agent_re = re.compile(r"\b(Scriba|Mahomes|Critic|Argus|Andy|Poteto|Sleuth|Sofer|Grammateus)\b", re.I)
        used = {w["glossId"] for v in REV_PACK["verses"] for w in v["words"]}
        for gid in used:
            g = GLOSSES[gid]
            for field in ("primary", "note"):
                val = g.get(field) or ""
                self.assertIsNone(ot_note_re.search(val), f"{gid}.{field}: {val}")
                self.assertIsNone(agent_re.search(val), f"{gid}.{field}: {val}")
            src = g.get("source") or ""
            self.assertNotIn("Hebrew check", src, gid)
            self.assertNotIn("Aramaic check", src, gid)

    def test_dominus_proper_names_and_future_perfects(self):
        for v in REV_PACK["verses"]:
            for w in v["words"]:
                if w["la"].lower().startswith("domin"):
                    prim = GLOSSES[w["glossId"]]["primary"]
                    self.assertNotIn("YHWH", prim, f"{v['id']} {w['la']}")
        for gid in ("curated:abaddon_rev", "curated:apollyon_rev", "curated:armagedon_rev", "curated:babylon_rev", "curated:patmos_rev", "curated:sardis_rev", "curated:alpha_rev", "curated:omega_rev"):
            self.assertIn(gid, GLOSSES)
        fp_gids = [r["glossKey"] for r in REV_DATA["rows"] if "fut. perf." in (r.get("parse") or "")]
        self.assertGreaterEqual(len(fp_gids), 10)
        for gid in fp_gids:
            g = GLOSSES[gid]
            self.assertIn("will have", g["primary"].lower(), gid)
            self.assertEqual("Future perfect.", g.get("note"), gid)

    def test_pre_handoff_self_audit_regressions(self):
        checks = [
            (6, 11, "conservi", "curated:conservi_rev", "fellow-servants"),
            (20, 12, "libris", "curated:libris_rev", "books"),
            (2, 10, "passurus", "curated:passurus_rev", "about to suffer"),
            (2, 28, "stellam", "curated:stellam_rev", "star"),
            (13, 10, "vadet", "curated:vadet_rev", "he shall go"),
            (8, 4, "incensorum", "curated:incensorum_rev", "of incenses"),
            (1, 8, "finis", "curated:finis_rev", "end"),
            (21, 9, "novissimis", "curated:novissimis_rev", "last"),
            (1, 17, "novissimus", "curated:novissimus_rev", "last"),
            (4, 7, "secundum", "curated:secundum_ord_rev", "second"),
            (2, 23, "secundum", "curated:secundum_ps", "according to"),
            (5, 8, "sanctorum", "curated:sanctorum_rev", "of the saints"),
            (14, 10, "sanctorum", "curated:sanctorum_c14v10_rev", "holy"),
            (13, 7, "sanctis", "curated:sanctis_rev", "saints"),
            (1, 20, "ecclesiæ", "curated:ecclesiae_pl_rev", "churches"),
            (2, 1, "ecclesiæ", "curated:ecclesiae_sg_rev", "of the church"),
            (5, 12, "Agnus", "curated:agnus_rev", "Lamb"),
            (5, 8, "Agno", "curated:agno_rev", "Lamb"),
            (14, 4, "Agnum", "curated:agnum_rev", "Lamb"),
            (2, 18, "Filius", "curated:filius_c2v18_rev", "Son"),
            (1, 13, "Filio", "curated:filio_rev", "to the Son"),
            (2, 28, "Patre", "curated:patre_rev", "Father"),
            (1, 6, "Patri", "curated:patri_rev", "to the Father"),
            (14, 1, "Patris", "curated:patris_rev", "of the Father"),
            (22, 16, "testificari", "curated:testificari_rev", "to testify"),
            (17, 6, "miratus", "curated:miratus_rev", "having wondered"),
            (19, 20, "apprehensa", "curated:apprehensa_rev", "seized, taken"),
            (2, 13, "tenes", "curated:tenes_rev", "you hold"),
            (7, 8, "Joseph", "curated:joseph_rev", "Joseph"),
            (5, 5, "vicit", "curated:vicit_rev", "has overcome, prevailed"),
            (3, 17, "egeo", "curated:egeo_rev", "I have need of"),
            (6, 5, "niger", "curated:niger_rev", "black"),
            (19, 20, "stagnum", "curated:stagnum_rev", "pool, lake"),
            (15, 6, "lino", "curated:lino_rev", "linen"),
            (21, 18, "vitro", "curated:vitro_rev", "glass"),
            (1, 16, "facies", "curated:facies_rev", "face, faces"),
            (1, 17, "cecidi", "curated:cecidi_rev", "I fell"),
            (2, 5, "sin", "curated:sin_rev", "but if, or else"),
            (3, 21, "vici", "curated:vici_rev", "I have overcome"),
            (4, 2, "sedes", "curated:sedes_rev", "throne, seat"),
            (4, 2, "sedem", "curated:sedem_rev", "throne, seat"),
            (22, 1, "sede", "curated:sede_rev", "throne, seat"),
            (9, 1, "clavis", "curated:clavis_rev", "key"),
            (1, 7, "tribus", "curated:tribus_rev", "tribes"),
            (9, 18, "tribus", "curated:tribus_three", "three"),
            (1, 6, "ipsi", "curated:ipsi_c1v6_rev", "to him"),
            (18, 11, "merces", "curated:merces_rev", "merchandise"),
            (22, 12, "merces", "curated:merces_c22v12_rev", "reward"),
            (14, 19, "lacum", "curated:lacum_c14v19_rev", "winepress, vat"),
            (18, 17, "lacum", "curated:lacum_c18v17_rev", "lake"),
            (22, 2, "folia", "curated:folia_rev", "leaves"),
            (1, 17, "vidissem", "curated:vidissem_rev", "I had seen"),
            (21, 19, "ornata", "curated:ornata_rev", "adorned"),
            (11, 17, "agimus", "curated:agimus_rev", "we give (thanks)"),
            (4, 5, "voces", "curated:voces_rev", "voices"),
        ]
        for ch, vs, surf, expected_gid, expected_prim in checks:
            hits = _word_at(ch, vs, surf)
            self.assertTrue(hits, f"missing {surf} at Rev.{ch}.{vs}")
            gids = [w["glossId"] for w in hits]
            self.assertIn(expected_gid, gids, f"Rev.{ch}.{vs} {surf}: {gids}")
            self.assertEqual(expected_prim, GLOSSES[expected_gid]["primary"], expected_gid)

    def test_zero_comments_and_zero_backspace_bytes(self):
        src = Path(__file__).read_bytes()
        self.assertNotIn(b"\x08", src)
        tokens = list(tokenize.tokenize(io.BytesIO(src).readline))
        comments = [t for t in tokens if t.type == tokenize.COMMENT]
        self.assertEqual([], comments)


if __name__ == "__main__":
    unittest.main()
