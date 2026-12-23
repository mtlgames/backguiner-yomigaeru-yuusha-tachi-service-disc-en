"""Unpack, then repack with no edits: the disc image comes back byte for byte (archives: test_identity.py).

Skipped without the dump. The images are written to a temporary folder in work/ and removed again.
"""
import mmap
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))

import check_rom  # noqa: E402
import disc  # noqa: E402


@unittest.skipUnless(disc.cue(), "no dump in rom/")
class DiscIdentityTest(unittest.TestCase):
    def setUp(self):
        disc.tree()
        tmp = tempfile.TemporaryDirectory(prefix="identity_", dir=ROOT / "work")
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)

    def test_disc(self):
        # against rom.sha1, which test_rom checks the dump with
        lines = (ROOT / "rom.sha1").read_text(encoding="utf-8").splitlines()
        image = self.tmp / "disc.bin"
        disc.pack({}, image)
        self.assertEqual(check_rom.sha1(image), next(ln.split()[0] for ln in lines if "Service Disc" in ln))

    def test_a_replaced_file_reaches_the_image(self):
        # else test_disc would pass while every edit was ignored
        marker = b"IDENTITY TEST MARKER"
        path = disc.tree() / "DATA/TALK.BPE"
        old = path.read_bytes()
        image = self.tmp / "disc.bin"
        disc.pack({"DATA/TALK.BPE": old + bytes(0x3000) + marker.ljust(0x800, b"\0")}, image)
        with open(image, "rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as data:
            self.assertGreater(data.find(marker), 0)
        self.assertEqual(path.read_bytes(), old)
        with self.assertRaises(KeyError):
            disc.pack({"DATA/NONE.BPE": b""}, self.tmp / "never.bin")


if __name__ == "__main__":
    unittest.main()
