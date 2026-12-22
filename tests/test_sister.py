"""This disc shares its executable and DATA/ with Hishou-hen's disc 1 (docs/re/archives.md); skipped without that repo."""
import filecmp
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))

import disc  # noqa: E402

SISTER = ROOT.parent / "backguiner-yomigaeru-yuusha-tachi-hishou-hen-uragiri-no-senjou-en/work/disc1/tree"


@unittest.skipUnless(disc.cue() and SISTER.is_dir(), "no dump in rom/, or Hishou-hen's disc isn't unpacked beside this repo")
class SisterTest(unittest.TestCase):
    def test_executable_and_data_are_the_same_files(self):
        here = disc.tree()
        pairs = [(here / disc.EXE, SISTER / "SLPS_014.46")]
        pairs += [(p, SISTER / "DATA" / p.name) for p in sorted((here / "DATA").iterdir())]
        self.assertEqual(len(pairs), 28)
        self.assertEqual({b.name for _, b in pairs[1:]}, {p.name for p in (SISTER / "DATA").iterdir()})
        for a, b in pairs:
            self.assertTrue(filecmp.cmp(a, b, shallow=False), a.name)


if __name__ == "__main__":
    unittest.main()
