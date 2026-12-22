"""The dump in rom/ matches rom.sha1; skipped on a clone without it."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))


class RomTest(unittest.TestCase):
    def test_dump_matches_sha1(self):
        if not any((ROOT / "rom").glob("*.bin")):
            self.skipTest("no dump in rom/")
        import check_rom
        check_rom.check()

    def test_disc_listed(self):
        lines = [ln for ln in (ROOT / "rom.sha1").read_text(encoding="utf-8").splitlines()
                 if ln.strip() and not ln.startswith("#")]
        self.assertEqual(len(lines), 1)
        self.assertIn("Service Disc (Japan).bin", lines[0])


if __name__ == "__main__":
    unittest.main()
