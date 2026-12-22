"""The phase-1 notes in docs/re/ agree with the disc: strings of the EXE, and the pictures named in the survey."""
import re
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))

import bpe  # noqa: E402
import disc  # noqa: E402
import exerefs  # noqa: E402

BASE = 0x80010000
RANGES = ((0x80010000, 0x80014990), (0x8006C8FC, 0x8006CB70))
# strings whose only reference is an addiu far from its lui (text.md): string -> instruction
LONE = {0x80010288: 0x800238C4, 0x8001299C: 0x8002DB04, 0x80012C70: 0x8002ED2C, 0x80013048: 0x80032880,
        0x800144B8: 0x8003E1E0, 0x80014558: 0x8003F0FC, 0x80014574: 0x8003F104, 0x8006CB68: 0x80041724}
ROWS = [*range(1, 28), 35, 37]  # numbers as in Hishou-hen's survey; 28-34 and 36 are on its discs only, 37 is new


def japanese(raw: bytes) -> bool:
    try:
        s = raw.decode("cp932")
    except UnicodeDecodeError:
        return False
    return s.isprintable() and any("\u3000" <= c <= "\u9fff" or "\uff01" <= c <= "\uff9f" for c in s)


@unittest.skipUnless(disc.cue(), "no dump in rom/")
class SurveyTest(unittest.TestCase):
    def test_every_exe_string_has_a_reference(self):
        exe = (disc.tree() / disc.EXE).read_bytes()
        refs = exerefs.references(exe)
        found = 0
        for lo, hi in RANGES:
            p = lo
            while p < hi:
                raw = exe[p - BASE + 0x800:exe.index(b"\0", p - BASE + 0x800)]
                if len(raw) >= 4 and japanese(raw):
                    found += 1
                    if p in LONE:
                        word = struct.unpack_from("<I", exe, LONE[p] - BASE + 0x800)[0]
                        self.assertEqual((word >> 26, word & 0xFFFF), (9, p & 0xFFFF), f"{p:08X}")
                    else:
                        self.assertIn(p, refs, raw.decode("cp932"))
                p += len(raw) + 1
        self.assertGreater(found, 540)

    def test_survey_rows_name_real_pictures(self):
        text = (ROOT / "docs/re/graphics.md").read_text(encoding="utf-8")
        rows = [ln.split("|") for ln in text.splitlines() if re.match(r"\| G\d", ln)]
        movies = {p.stem for p in (disc.tree() / "ZMOV").glob("*.STR")}
        numbers = []
        for _, number, _, where, *_ in rows:
            ids = [int(n) for n in re.findall(r"\d+", number)]
            numbers += range(ids[0], ids[-1] + 1)
            named = re.findall(r"`(\w+)`", where)
            self.assertTrue(named, number)
            self.assertLessEqual({n for n in named if n.startswith("MOV")}, movies)
            if m := re.search(r"`(WALL\d|EV\w+)` (\d+)(?:-(\d+))?", where):
                folder = "EV_ACT1" if m[1].startswith("EV") else "DATA"
                arc = (disc.tree() / folder / f"{m[1]}.BPE").read_bytes()
                entries = bpe.entries(arc)
                for i in range(int(m[2]), int(m[3] or m[2]) + 1):
                    o, s = entries[i]
                    self.assertEqual(bpe.decompress(arc[o:o + s])[:4], b"\x10\0\0\0", f"{m[1]} {i}")
        self.assertEqual(numbers, ROWS)


if __name__ == "__main__":
    unittest.main()
