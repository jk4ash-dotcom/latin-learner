import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "tools" / "pipeline" / "build_genesis_pack.py"


class BuildGuardsTest(unittest.TestCase):
    def test_the_build_refuses_to_run_under_python_O(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = subprocess.run([sys.executable, "-O", str(BUILD), "--out", tmp], capture_output=True, text=True)
            self.assertNotEqual(0, run.returncode)
            self.assertIn("relies on assert checks; do not run it with python -O", run.stderr)
            self.assertEqual([], list(Path(tmp).iterdir()))

    def test_calling_build_under_python_O_refuses_too(self):
        with tempfile.TemporaryDirectory() as tmp:
            code = f"import sys; sys.path.insert(0, {str(BUILD.parent)!r}); import build_genesis_pack; build_genesis_pack.build(__import__('pathlib').Path({tmp!r}))"
            run = subprocess.run([sys.executable, "-O", "-c", code], capture_output=True, text=True)
            self.assertNotEqual(0, run.returncode)
            self.assertIn("relies on assert checks; do not run it with python -O", run.stderr)
            self.assertEqual([], list(Path(tmp).iterdir()))


if __name__ == "__main__":
    unittest.main()
