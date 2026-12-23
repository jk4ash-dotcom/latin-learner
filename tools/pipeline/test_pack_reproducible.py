import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "tools" / "pipeline" / "build_genesis_pack.py"
GENERATED = [
    "app/src/main/assets/data/books/Gen.json.gz",
    "app/src/main/assets/data/glosses.json.gz",
    "app/src/main/assets/data/catalog.json",
    "app/src/test/resources/data/pack_genesis_samples.json",
    "reports/pack_genesis.json",
    "app/src/main/assets/data/books/Exo.json.gz",
    "reports/pack_exodus.json",
    "app/src/main/assets/data/books/Lev.json.gz",
    "reports/pack_leviticus.json",
    "app/src/main/assets/data/books/Num.json.gz",
    "reports/pack_numbers.json",
    "app/src/main/assets/data/books/Deut.json.gz",
    "reports/pack_deuteronomy.json",
    "app/src/main/assets/data/books/Josh.json.gz",
    "reports/pack_joshua.json",
    "app/src/main/assets/data/books/Judg.json.gz",
    "reports/pack_judges.json",
    "app/src/main/assets/data/books/Ruth.json.gz",
    "app/src/main/assets/data/books/1Sam.json.gz",
    "app/src/main/assets/data/books/2Sam.json.gz",
    "app/src/main/assets/data/books/1Kgs.json.gz",
    "app/src/main/assets/data/books/2Kgs.json.gz",
    "app/src/main/assets/data/books/1Chr.json.gz",
    "reports/pack_1paralipomenon.json",
    "app/src/main/assets/data/books/2Chr.json.gz",
    "app/src/main/assets/data/books/Ezra.json.gz",
    "app/src/main/assets/data/books/Neh.json.gz",
    "app/src/main/assets/data/books/Tob.json.gz",
    "app/src/main/assets/data/books/Jdt.json.gz",
    "app/src/main/assets/data/books/Esth.json.gz",
    "app/src/main/assets/data/books/Job.json.gz",
    "app/src/main/assets/data/books/Ps.json.gz",
    "app/src/main/assets/data/books/Prov.json.gz",
    "app/src/main/assets/data/books/Eccl.json.gz",
    "app/src/main/assets/data/books/Song.json.gz",
    "app/src/main/assets/data/books/Wis.json.gz",
    "app/src/main/assets/data/books/Sir.json.gz",
    "reports/pack_2paralipomenon.json",
    "reports/pack_1esdras.json",
    "reports/pack_2esdras.json",
    "reports/pack_tobit.json",
    "reports/pack_judith.json",
    "reports/pack_esther.json",
    "reports/pack_job.json",
    "reports/pack_ps.json",
    "reports/pack_prov.json",
    "reports/pack_eccl.json",
    "reports/pack_song.json",
    "reports/pack_wis.json",
    "reports/pack_sir.json",
    "reports/pack_ruth.json",
]


def regenerate(out: Path, **env: str) -> None:
    run_env = {**os.environ, **env}
    subprocess.run([sys.executable, str(BUILD), "--out", str(out)], check=True, env=run_env, capture_output=True)


class PackReproducibleTest(unittest.TestCase):
    def test_committed_pack_equals_a_fresh_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            regenerate(Path(tmp))
            stale = [rel for rel in GENERATED if (ROOT / rel).read_bytes() != (Path(tmp) / rel).read_bytes()]
        self.assertEqual([], stale, "regenerate with: python3 tools/pipeline/build_genesis_pack.py")

    def test_build_ignores_hash_seed_and_wall_clock(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            regenerate(Path(a), PYTHONHASHSEED="1", PACK_KEEP_HASH_SEED="1")
            regenerate(Path(b), PYTHONHASHSEED="12345", PACK_KEEP_HASH_SEED="1")
            for rel in GENERATED:
                self.assertEqual((Path(a) / rel).read_bytes(), (Path(b) / rel).read_bytes(), rel)

    def test_hash_seed_override_really_runs_with_the_given_seed(self):
        probe = "import os; print(os.environ['PYTHONHASHSEED'], hash('latin') != 0)"
        out = subprocess.run(
            [sys.executable, "-c", probe], env={**os.environ, "PYTHONHASHSEED": "12345"}, capture_output=True, text=True
        ).stdout.split()
        self.assertEqual(["12345", "True"], out)

    def test_source_date_epoch_sets_generated_at(self):
        with tempfile.TemporaryDirectory() as tmp:
            regenerate(Path(tmp), SOURCE_DATE_EPOCH="86400")
            self.assertIn('"generatedAt": "1970-01-02T00:00:00Z"', (Path(tmp) / GENERATED[2]).read_text())

    def test_gzip_header_carries_no_timestamp_or_name(self):
        for rel in [rel for rel in GENERATED if rel.endswith(".gz")]:
            head = (ROOT / rel).read_bytes()[:10]
            self.assertEqual(b"\x1f\x8b", head[:2], rel)
            self.assertEqual(0, head[3], f"{rel}: FNAME/FEXTRA flags set")
            self.assertEqual(b"\x00\x00\x00\x00", head[4:8], f"{rel}: mtime set")

    def test_gloss_catalog_is_sorted_by_id(self):
        import gzip
        import json

        glosses = json.loads(gzip.decompress((ROOT / GENERATED[1]).read_bytes()))
        self.assertEqual(sorted(glosses), list(glosses))


if __name__ == "__main__":
    unittest.main()
