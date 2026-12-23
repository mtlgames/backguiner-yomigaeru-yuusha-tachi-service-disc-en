"""A build writes only where it may, and everything it should: the EXE by address, archives by entry.

Checked on the marker texts, which replace every string, and on the English there is so far. The images: test_identity_disc.py.
"""
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path += [str(ROOT), str(ROOT / "tools")]

import bpe  # noqa: E402
import build  # noqa: E402
import disc  # noqa: E402
import engine  # noqa: E402
import extract  # noqa: E402
import gametext  # noqa: E402
import insert  # noqa: E402
import marker  # noqa: E402
import opening  # noqa: E402
import pictures  # noqa: E402
import romdiff  # noqa: E402
import speech  # noqa: E402
import tak  # noqa: E402

HEADER_SIZE = range(0x1C, 0x20)
# Windows of the scripts that are wider (insert.wider): op, x y w h before and after, or the number of a preset
WINDOWS = {(0x1A, (6,), (2,)), (0x1B, (220, 100, 84, 12), (192, 100, 112, 12)), (0x52, (212, 92, 100, 28), (184, 92, 128, 28))}
CODE = range(0x80014C00, 0x80063000, 4)  # the game's instructions


def original(path: str) -> bytes:
    return (disc.tree() / path).read_bytes()


def unpacked(raw: bytes) -> bytes:
    return bpe.decompress(raw) if bpe.is_block(raw) else raw


def entries(archive: bytes) -> list[bytes]:
    return [archive[o:o + s] for o, s in bpe.entries(archive)]


@unittest.skipUnless(disc.cue(), "no dump in rom/")
class MarkerTest(unittest.TestCase):
    @staticmethod
    def texts() -> dict[str, str]:
        return marker.texts()

    @classmethod
    def setUpClass(cls):
        cls.rows, cls.new = extract.load(), cls.texts()
        cls.files = insert.files(cls.new)
        cls.old, cls.exe = extract.exe_bytes(), cls.files[disc.EXE]
        cls.strings = struct.unpack_from(f"<{engine.MAX_STRINGS}I", cls.exe, engine.PTRS - engine.FILE_BASE)

    def read(self, path: str) -> bytes:
        return self.files.get(path) or original(path)

    def hooks(self) -> list[range]:
        """Where the assembler writes, found by assembling onto an image of zeros and one of FF."""
        size, found = len(self.exe), set()
        for fill in (b"\0", b"\xff"):
            blank = fill * size
            done = engine.assemble(blank, engine.FILE_BASE + size)
            found |= {n for n in range(0, engine.BSS_END - engine.FILE_BASE) if done[n] != blank[n]}
        return [range(n, n + 1) for n in sorted(found)]

    def test_only_these_files_change(self):
        kinds = {("DATA/TALK.BPE" if n[0].isdigit() or n.startswith("spk:") else "DATA/STATUS.BPE") for n in self.new
                 if not n.startswith("exe:")} | {"DATA/TALK.BPE"}  # it has the subtitles, too
        self.assertEqual(set(self.files), {disc.EXE, *kinds})

    def test_exe_writes(self):
        hooks = self.hooks()
        self.assertLess(len(hooks), 0x240)
        texts = []
        for name in self.new:
            if name.startswith("exe:"):
                at = 0x80000000 + int(name[4:], 16) - engine.FILE_BASE
                texts.append(range(at, self.old.index(b"\0", at)))
        gap = self.exe[len(self.old):engine.CODE - engine.FILE_BASE]
        self.assertFalse(any(gap), "the BSS must load as zeros")
        errors, _ok = romdiff.check(self.old, self.exe, [HEADER_SIZE, *hooks, *texts, range(len(self.old), len(self.exe))], [])
        self.assertEqual(errors[:10], [])
        inside = {n for r in texts for n in r}
        self.assertFalse([hex(r.start) for r in hooks if r.start in inside], "a hook in a string")

    def test_every_exe_string_is_in(self):
        for name, text in self.new.items():
            if name.startswith("exe:"):
                at = 0x80000000 + int(name[4:], 16) - engine.FILE_BASE
                got = self.inserted(self.exe[at:self.exe.index(b"\0", at)])
                self.assertEqual(got, insert.encode(text, self.rows[name]["box"]), name)

    def inserted(self, raw: bytes) -> bytes:
        if raw[:1] != b"\x04":
            return raw
        at = self.strings[(raw[1] & 31) << 5 | raw[2] & 31] - engine.FILE_BASE
        return self.exe[at:self.exe.index(b"\0", at)]

    def test_names(self):
        old = [unpacked(r) for r in entries(original("DATA/STATUS.BPE"))]
        new = [unpacked(r) for r in entries(self.read("DATA/STATUS.BPE"))]
        self.assertEqual([len(t) for t in old], [len(t) for t in new])
        seen = 0
        for name, _kind, field in extract.names(old):
            table, record = int(name[3]), int(name[5:])
            at = record * extract.RECORDS[table][0]
            got = new[table][at:at + len(field)]
            if name in self.new:
                seen += 1
                self.assertEqual(self.inserted(got.split(b"\0")[0]), insert.encode(self.new[name], ""), name)
                self.assertFalse(any(got[len(got.split(b"\0")[0]):]), name)
            old[table] = old[table][:at] + got + old[table][at + len(field):]
        self.assertEqual(seen, sum(name.startswith("sta") for name in self.new))
        self.assertEqual(old, new, "something besides the names changed")

    def test_names_of_an_introduction_do_not_touch(self):
        script, _tail = speech.split(unpacked(entries(self.read("DATA/TALK.BPE"))[extract.INTROS - 1]))
        frames, seen = [], 0
        for ins in tak.parse(script)[2]:
            values = [v for _k, v in ins.args]
            if ins.op == 0x1B and values[1] == insert.INTRO_Y:
                frames.append((values[0] - insert.FRAME, values[0] + values[2] + insert.FRAME))
            elif ins.op == 0x00:  # the end of one introduction
                frames.sort()
                for (_x, end), (after, _end) in zip(frames, frames[1:]):
                    self.assertLessEqual(end, after, f"before {ins.off:04x}: {frames}")
                seen += len(frames)
                frames = []
        self.assertEqual(seen, 47)

    def test_scripts(self):
        old, new = entries(original("DATA/TALK.BPE")), entries(self.read("DATA/TALK.BPE"))
        speakers = {self.rows[name]["jp"]: text for name, text in self.new.items() if name.startswith("spk:")}
        self.assertEqual(len(old), len(new))
        lines, windows, named = 0, {}, {}
        for number, (a, b) in enumerate(zip(old, new), 1):
            if a == b:
                continue
            missed, script = None, unpacked(b)
            if number in speech.FILES:
                script, tail = speech.split(script)
                self.assertTrue(tail)
            for two, one in insert.paired(number, script, unpacked(a)):
                if one is None:  # a name plate the original forgot: only here may the build add an instruction
                    self.assertEqual((two.op, two.flags, len(two.args)), (0x59, 0, 1))
                    missed = two.args[0][1][:-1]
                    continue
                if missed:
                    named[number, one.off], missed = missed, None
                self.assertEqual((one.op, one.flags, len(one.args)), (two.op, two.flags, len(two.args)))
                goals = tak.targets(one)  # branches move with the text
                was, now = (tuple(v for k, (kind, v) in enumerate(i.args) if kind != "s" and k not in goals) for i in (one, two))
                if was != now and number == extract.INTROS and one.op == 0x1B and was[1:4] == (204, 84, 12):
                    self.assertEqual((now[1], now[3:]), (was[1], was[3:]))  # x and width follow the names (test_engine)
                    self.assertLessEqual(now[0] + now[2], insert.INTRO_RIGHT)
                elif was != now:
                    self.assertIn((one.op, was[:4], now[:4]), WINDOWS, f"{number}:{one.off:04x}")
                    self.assertEqual(was[4:], now[4:])
                    windows[one.op] = windows.get(one.op, 0) + 1
                if one.op not in tak.TEXT_OPS:
                    continue
                name = f"{number:03d}:{one.off:04x}"
                was, now = one.args[-1][1][:-1], two.args[-1][1][:-1]
                text = speakers.get(gametext.decode(was)) if one.op == 0x59 else self.new.get(name)
                lines += one.op != 0x59 and text is not None
                self.assertEqual(now, insert.encode(text, "") if text else was, name)
        self.assertEqual(lines, sum(name[:3].isdigit() for name in self.new))
        if lines:
            self.check_whole(named, windows, speakers)

    def check_whole(self, named, windows, speakers):
        """Where every script is translated."""
        self.assertEqual(named, {k: insert.encode(speakers[name], "") for k, name in extract.MISSED_NAMES.items()})
        self.assertEqual(windows[0x1B], windows[0x52], "a name window is erased as often as it opens")

    def test_no_jump_into_a_hook(self):
        """A hook of two instructions (j, nop) must not be entered at the second: no branch, jump or pointer goes there."""
        def words(data):
            return struct.unpack_from(f"<{(CODE.stop - CODE.start) // 4}I", data, CODE.start - engine.FILE_BASE)
        old, new = words(self.old), words(self.exe)
        second = {a + 4 for a, was, now in zip(CODE, old, new) if was != now and now >> 26 == 2 and 0x80000000 | (now & 0x3FFFFFF) << 2 >= engine.CODE}
        self.assertGreaterEqual(len(second), 6)
        goals = {w for at in range(0, len(self.old) - 3, 4) for w in struct.unpack_from("<I", self.old, at)}
        for a, w in zip(CODE, old):
            if w >> 26 in (1, 4, 5, 6, 7):
                goals.add(a + 4 + 4 * ((w & 0xFFFF ^ 0x8000) - 0x8000))
            elif w >> 26 in (2, 3):
                goals.add(0x80000000 | (w & 0x3FFFFFF) << 2)
        self.assertEqual([hex(a) for a in sorted(second & goals)], [])


class EnglishTest(MarkerTest):
    @staticmethod
    def texts() -> dict[str, str]:
        return {name: row["en"] for name, row in extract.load().items() if row["en"]}

    def check_whole(self, named, windows, speakers):
        if all(row["en"] for row in self.rows.values()):
            super().check_whole(named, windows, speakers)

    def test_the_build_uses_script(self):
        made = build.files()
        self.assertEqual({k: v for k, v in made.items() if k in self.files}, self.files)
        self.assertEqual(set(made) - set(self.files), {f"{n}.BPE" for n in (*pictures.CARDS, *pictures.COMPOSED)} | disc.NEW)
        self.assertEqual(made[opening.PATH], opening.build())
        self.pictures(made)

    def pictures(self, made):
        """Only the listed pictures change, and of the disc's own ones neither the palette nor most of the pixels."""
        for name, numbers in {**pictures.CARDS, **pictures.COMPOSED}.items():
            old, new = entries(original(f"{name}.BPE")), entries(made[f"{name}.BPE"])
            self.assertEqual(len(old), len(new))
            self.assertEqual([n for n, (a, b) in enumerate(zip(old, new)) if a != b], sorted(numbers), name)
            for n in numbers:
                a, b = unpacked(old[n]), unpacked(new[n])
                at = pictures.PIXELS
                self.assertEqual((len(a), a[:pictures.HEAD], a[at - 12:at]), (len(b), b[:pictures.HEAD], b[at - 12:at]))
                if name in pictures.COMPOSED:
                    self.assertEqual(a[:at], b[:at])
                    self.assertLess(sum(x != y for x, y in zip(a[at:], b[at:])), 0.35 * len(a), f"{name} {n}")
                else:
                    self.assertEqual(b[pictures.HEAD:pictures.HEAD + 2], b"\0\0")  # colour 0 is see-through, no other one
                    self.assertNotIn(b"\0\0", {b[k:k + 2] for k in range(pictures.HEAD + 2, pictures.HEAD + 2 * max(b[at:]) + 2, 2)})


if __name__ == "__main__":
    unittest.main()
