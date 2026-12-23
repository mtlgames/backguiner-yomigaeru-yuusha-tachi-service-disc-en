"""The subtitles of the digest and the introductions: the table behind the script is movies/subs.tsv, and the engine reads it."""
import re
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path += [str(ROOT / "tools"), str(ROOT / "tests")]

import bpe  # noqa: E402
import disc  # noqa: E402
import engine  # noqa: E402
import extract  # noqa: E402
import insert  # noqa: E402
import speech  # noqa: E402
import tak  # noqa: E402
import test_engine  # noqa: E402

CONTEXT, POINTERS, COUNT, TICKS, LAYER = 0x8006C9D4, 0x8007DC80, 0x8006CD76, 0x800818A8, 0x80080120
SCRIPT, ARGS, SHOWN = 0x801A8000, 0x80181800, 0x80181900
# the game's instructions 4C and 43; the routine that puts the window layer on the screen
VOICE, COUNTER, SHOW = 0x8002B124, 0x8002ACA0, 0x80025554
OP45 = 0x8002AD48  # the game's own handler, which op_skip goes on to


def scripts(raw: bytes) -> list[bytes]:
    items = [raw[o:o + s] for o, s in bpe.entries(raw)]
    return [bpe.decompress(item) if bpe.is_block(item) else item for item in items]


@unittest.skipUnless(disc.cue(), "no dump in rom/")
class TableTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.new = scripts(insert.talk({}))
        cls.old = scripts((disc.tree() / "DATA/TALK.BPE").read_bytes())

    def test_the_scripts_stay_as_they_are(self):
        for n, (old, new) in enumerate(zip(self.old, self.new, strict=True), 1):
            if n in speech.FILES:
                new, tail = speech.split(new)
                self.assertTrue(tail)
            self.assertEqual(new, old, n)

    def test_no_script_uses_the_entry_point(self):
        used = [bool(tak.parse(s)[1][speech.SLOT]) for s in self.old if s.startswith(tak.MAGIC)]
        self.assertGreater(len(used), 60)
        self.assertFalse(any(used))

    def test_every_subtitle_is_in(self):
        lines = 0
        for number in speech.FILES:
            data, at = self.new[number - 1], 0
            at = tak.parse(data)[1][speech.SLOT]
            found = {}
            while data[at:at + 4] != b"\xff" * 4:
                name, channel, o = struct.unpack_from("<2BH", data, at)
                rows = found[name, channel] = []
                while data[o:o + 4] != b"\xff" * 4:
                    first, end, text, row, zero = struct.unpack_from("<3H2B", data, o)
                    raw = data[o + text:data.index(b"\0", o + text)]
                    self.assertEqual((row, zero), (speech.PLACES[number][0], 0))
                    parts = re.findall(rb"\x01[^\0](.)([ -~]+)", raw, re.S)  # 1, y, x, letters
                    self.assertEqual(len(raw), sum(3 + len(t) for _x, t in parts))
                    lines_ = [t.decode("ascii") for _x, t in parts]
                    self.assertEqual([x[0] for x, _t in parts], [(speech.W - speech.width(t)) // 2 for t in lines_])
                    rows.append((first, end, "[n]".join(lines_)))
                    o += 8
                at += 4
            self.assertEqual(found, speech.clips(number))
            lines += sum(map(len, found.values()))
        self.assertEqual(lines, len(speech.table()))

    def test_every_clip_of_the_scripts_has_its_subtitles(self):
        """The digest's one clip without any is the caption of a picture (CV033, 13)."""
        for number in speech.FILES:
            code = tak.parse(self.old[number - 1])[2]
            played = {(i.args[0][1], i.args[1][1]) for i in code if i.op == 0x4C and i.args}
            self.assertEqual(played - set(speech.clips(number)), {(33, 13)} if number == speech.DIGEST else set())
            self.assertLessEqual(set(speech.clips(number)), played)


@unittest.skipUnless(disc.cue() and test_engine.unicorn, "no dump in rom/ or no unicorn")
class EngineTest(unittest.TestCase):
    """The hooks run on the script of the introductions; the screen is the layer of test_engine.Machine."""

    def setUp(self):
        self.m, self.at = test_engine.Machine(engine.build(extract.exe_bytes(), {}, engine.Strings())), engine.symbols()
        self.script = scripts(insert.talk({}))[speech.INTROS - 1]
        m = self.m
        m.write(SCRIPT, self.script)
        m.write(SHOWN, struct.pack("<I", SCRIPT))
        m.write(CONTEXT, struct.pack("<I", SHOWN))
        m.write(LAYER, struct.pack("<I6h", 0, 0, 0, 320, 240, test_engine.PAPER, 0))
        for address in (VOICE, COUNTER, SHOW):
            m.write(address, struct.pack("<2I", 0x03E00008, 0))

    def run_op(self, name, *args):
        for n, value in enumerate(args):
            self.m.write(ARGS + 4 * n, struct.pack("<h", value))
            self.m.write(POINTERS + 4 * n, struct.pack("<I", ARGS + 4 * n))
        self.m.write(COUNT, struct.pack("<h", len(args)))
        self.m.call(self.at[name])

    def voice(self, name, channel):
        """As the scripts do it: the clip, then the counter from 0."""
        self.run_op("op_voice", name, channel, 0, 0, 5, 0)
        self.run_op("op_ticks", 0)

    def frame(self, tick):
        self.m.write(TICKS, struct.pack("<I", tick))
        self.m.call(self.at["speech_frame"])

    def ink(self):
        return {(x, y) for y, row in enumerate(self.m.vram) for x, c in enumerate(row) if c == speech_ink}

    def test_a_clip_from_start_to_end(self):
        (name, channel), lines = next(iter(speech.clips(speech.INTROS).items()))
        self.voice(name, channel)
        seen = 0
        for tick in range(0, lines[-1][1] + 5):
            self.frame(tick)
            want = next((en for first, end, en in lines if first <= tick < end), None)
            if tick in {t for first, end, _en in lines for t in (first, end - 1, end)} or tick == 0:
                pixels = self.ink()
                self.assertEqual(bool(pixels), want is not None, (tick, want))
                if want:
                    seen += 1
                    rows = speech.PLACES[speech.INTROS]
                    self.assertEqual(pixels, drawn(want, *rows), (tick, want))
        self.assertGreaterEqual(seen, 2 * len(lines))

    def test_the_skip_clears_the_line(self):
        (name, channel), lines = next(iter(speech.clips(speech.INTROS).items()))
        self.m.write(OP45, struct.pack("<2I", 0x03E00008, 0))
        # voice without arguments: it stops; op 45 with 1: skipping is on; with 0: it is off again, after the end or a skip
        for op, args, stays in (("op_voice", (), False), ("op_skip", (1,), True), ("op_skip", (0,), False)):
            self.voice(name, channel)
            self.frame(lines[0][0])
            self.assertTrue(self.ink())
            self.run_op(op, *args)
            self.frame(lines[0][0] + 1)
            self.assertEqual(bool(self.ink()), stays, (op, args))

    def test_other_voices_have_none(self):
        self.voice(1, 1)
        for tick in range(0, 400, 7):
            self.frame(tick)
        self.assertFalse(self.ink())


speech_ink = 15


def drawn(en: str, top: int, rows: dict[int, tuple[int, ...]]) -> set[tuple[int, int]]:
    """The white pixels of a subtitle, from the font: bold, centred."""
    import font
    out, glyphs, lines = set(), font.glyphs(), en.split("[n]")
    for y, line in zip(rows[len(lines)], lines):
        x = (320 - speech.width(line)) // 2
        for char in line:
            advance, bits = glyphs[char]
            for n, row in enumerate(bits):
                out |= {(x + i, top + y + n) for i in range(16) if (row | row >> 1) >> 15 - i & 1}
            x += advance + 1
    return out


if __name__ == "__main__":
    unittest.main()
