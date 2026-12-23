"""The cards of the opening movie: the data follow movtext.py, and the engine's drawing equals opening.draw() byte for byte."""
import random
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path += [str(ROOT / "tools"), str(ROOT / "tests")]

import disc  # noqa: E402
import engine  # noqa: E402
import extract  # noqa: E402
import movtext  # noqa: E402
import opening  # noqa: E402
import test_engine  # noqa: E402

FRAME, CHUNK, DEC, STOPPED = 0x8006CC6C, 0x80126248, 0x8006F5C0, 0x8006CA28
DATA = CHUNK + opening.PICTURE + 0x800
READ_FILE, WAIT, DCT_IN, DCT_OUT, SPRINTF, AFTER = 0x80020DE0, 0x80030394, 0x8004C8FC, 0x8004C978, 0x800209D0, 0x8005A798
VSYNC = 0x800568D8


@unittest.skipUnless(disc.cue(), "no dump in rom/")
class DataTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = opening.build()
        cls.noise = random.Random(36).randbytes(opening.PICTURE)

    def test_only_card_frames_and_places_change(self):
        rows = movtext.cards()
        for n in {0, int(rows[0]["first"]) - 1, int(rows[0]["last"]) + 1, int(rows[-1]["last"]) + 1}:
            self.assertIs(opening.draw(self.data, n, self.noise), self.noise)
        for number, row in enumerate(rows):
            card = opening.layers(number)
            may = card["hidden"] | card["on"] | (card["alpha"] > 0)
            n = int(row["first"]) + 40
            changed = (opening.joined(opening.draw(self.data, n, self.noise)) != opening.joined(self.noise)).any(axis=2)
            self.assertFalse((changed & ~may).any(), row["id"])
            solid = card["alpha"] == 255  # at full strength nothing of the picture is left there
            self.assertTrue((changed & solid).sum() > 0.95 * solid.sum(), row["id"])

    def test_a_calm_picture_gets_the_card_as_movtext_draws_it(self):
        """On one colour the fill is that colour, so the two must agree: up to rounding, 256 colours and the solid middle."""
        import numpy as np
        calm = np.full((opening.H, opening.W, 3), 100, "uint8")
        for number, row in enumerate(movtext.cards()):
            n = int(row["first"]) + int(row["in"]) + 5
            want = np.asarray(movtext.shown(row, calm, opening.layers(number)["hidden"], n, opening.look(number).astype(float)))
            got = opening.joined(opening.draw(self.data, n, opening.strips(calm)))
            off = np.abs(want.astype(int) - got).max(axis=2)
            self.assertLess(np.percentile(off[opening.layers(number)["alpha"] > 0], 99), 14, row["id"])
            self.assertLess(off.mean(), 0.6, row["id"])

    def test_near_fills_from_clean_pixels_only(self):
        import numpy as np
        for number in range(1, len(movtext.cards())):
            hidden = opening.layers(number)["hidden"]
            y, x, ys, xs, second = movtext.nearest(hidden)
            self.assertFalse(hidden[ys, xs].any())
            self.assertTrue(((ys == y) | (xs == x)).all() and second.min() > 0 and second.max() <= 128)
            slope = np.dstack([np.add.outer(np.arange(240), np.arange(320)) * 0.4] * 3)  # an even slope stays nearly even
            self.assertLess(np.abs(movtext.near(slope, hidden) - slope).max(), 8)


@unittest.skipUnless(disc.cue() and test_engine.unicorn, "no dump in rom/ or no unicorn")
class EngineTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exe, cls.data = engine.build(extract.exe_bytes(), {}, engine.Strings()), opening.build()
        cls.at = engine.symbols()

    def machine(self, here=True):
        """The player's calls are answered here: the file is read, the strips arrive, the screen is self.sent."""
        class Machine(test_engine.Machine):
            def load(self):
                """Its text layer isn't there."""

        m, self.sent, self.log = Machine(self.exe), [], []
        m.write(0x8007D7B0, struct.pack("<I", CHUNK))

        def read():
            name = m.read(m.argument(0), 16).split(b"\0")[0]
            self.log.append((name, m.argument(1)))
            if here:
                m.write(m.argument(1), self.data)
            m.uc.reg_write(test_engine.reg.UC_MIPS_REG_V0, len(self.data) if here else 0xFFFFFFFF)

        self.waited = []
        calls = {READ_FILE: read, WAIT: lambda: None, VSYNC: lambda: self.waited.append(m.argument(0)),AFTER: lambda: self.log.append("after"),
                 SPRINTF: lambda: self.log.append(("sprintf", *(m.argument(n) for n in range(3)))),
                 DCT_IN: lambda: self.log.append(("in", m.argument(0), m.argument(1))),
                 DCT_OUT: lambda: self.log.append(("out", m.argument(0), m.argument(1))),
                 test_engine.LOAD_IMAGE: lambda: self.sent.append((struct.unpack("<4h", m.read(m.argument(0), 8)), m.argument(1)))}
        for address, call in calls.items():
            m.write(address, struct.pack("<2I", 0x03E00008, 0))
            m.uc.hook_add(test_engine.unicorn.UC_HOOK_CODE, lambda uc, at, size, data, c=call: c(), None, address, address)
        return m

    def test_drawing(self):
        m, noise = self.machine(), random.Random(1)
        m.call(self.at["movie_begin"], 0x80181000, 0x80012EF0, 36)
        self.assertEqual(self.log, [(b"ZMOV\\CARDS.BIN", DATA), ("sprintf", 0x80181000, 0x80012EF0, 36)])
        self.assertEqual(self.waited, [0] * 15)  # for the drive (tools/debug/moviestart.py)
        rows = movtext.cards()
        logo = [221, 224, 230, 231, 236, 241, 247, 249, 250, 251, 300, 304, 312, 320, 328, 339]
        for n in logo + [n for r in rows[1:] for n in (int(r["first"]), int(r["first"]) + 50, int(r["last"]) - 6, int(r["last"]))]:
            picture = noise.randbytes(opening.PICTURE)
            m.write(FRAME, struct.pack("<I", n + 1))
            screen = n % 2
            m.write(DEC + 0x18, struct.pack("<8hI", 0, 0, 480, 240, 0, 256, 480, 240, screen))
            self.log.clear()
            self.sent.clear()
            m.call(self.at["movie_frame"], 0x1234, 3)
            for k in range(20):
                m.call(self.at["movie_out"], 0x5678, 2880)
                m.call(self.at["movie_load"], 0x80181000, 0x5678)
            self.assertEqual(self.log, [("in", 0x1234, 3), *(("out", CHUNK + k * opening.STRIP, 2880) for k in range(20))])
            self.assertEqual(self.sent, [])
            m.write(CHUNK, picture)
            m.write(FRAME, struct.pack("<I", n + 2 + noise.randrange(3)))  # the player has the next frame by then, or drops some
            m.call(self.at["movie_wait"])
            self.assertEqual(self.sent, [((24 * k, 256 * screen, 24, 240), CHUNK + k * opening.STRIP) for k in range(20)])
            self.assertTrue(m.read(CHUNK, opening.PICTURE) == opening.draw(self.data, n, picture), f"frame {n}")
        self.assertEqual(m.read(DATA, len(self.data)), self.data)

    def test_everything_else_plays_as_it_did(self):
        for movie, here, n in ((33, True, 250), (36, False, 250), (36, True, 100), (36, True, 345), (36, True, 2100)):
            m = self.machine(here)
            m.call(self.at["movie_begin"], 0x80181000, 0x80012EF0, movie)
            m.write(FRAME, struct.pack("<I", n + 1))
            self.log.clear()
            m.call(self.at["movie_frame"], 0x1234, 3)
            m.call(self.at["movie_out"], 0x5678, 2880)
            m.write(0x80181000, struct.pack("<4h", 24, 0, 24, 240))
            m.call(self.at["movie_load"], 0x80181000, 0x5678)
            m.call(self.at["movie_wait"])
            self.assertEqual((self.log, self.sent), ([("in", 0x1234, 3), ("out", 0x5678, 2880)], [((24, 0, 24, 240), 0x5678)]))

    def test_a_movie_after_it_or_a_stop_draws_nothing(self):
        m = self.machine()
        m.call(self.at["movie_begin"], 0x80181000, 0x80012EF0, 36)
        m.write(FRAME, struct.pack("<I", 251))
        m.call(self.at["movie_frame"], 0, 0)
        m.write(STOPPED, struct.pack("<I", 1))
        m.call(self.at["movie_wait"])
        self.assertEqual(self.sent, [])
        m.write(STOPPED, bytes(4))
        m.call(self.at["movie_end"], 0)
        self.assertEqual(self.log[-1], "after")
        m.call(self.at["movie_frame"], 0, 0)  # as in a battle movie, which doesn't pass movie_begin
        m.call(self.at["movie_out"], 0x5678, 2880)
        self.assertEqual(self.log[-1], ("out", 0x5678, 2880))


if __name__ == "__main__":
    unittest.main()
