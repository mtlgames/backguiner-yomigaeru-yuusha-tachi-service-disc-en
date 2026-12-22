"""The formats in docs/re/ hold for every file of the original disc (skipped without the dump)."""
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))

import bpe  # noqa: E402
import disc  # noqa: E402
import gfx  # noqa: E402
import tak  # noqa: E402
import voices  # noqa: E402

HANDLERS = 0x80068204  # script opcode table: u32 routine, u32 flags (0x8000: the last argument is a string)


def decoded(raw: bytes) -> bytes:
    return bpe.decompress(raw) if bpe.is_block(raw) else raw


@unittest.skipUnless(disc.cue(), "no dump in rom/")
class FormatTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tree = disc.tree()

    def entries(self, name):
        arc = (self.tree / name).read_bytes()
        self.assertEqual(struct.unpack_from("<I", arc, 4)[0], len(arc), name)
        return [arc[o:o + s] for o, s in bpe.entries(arc)]

    def test_scripts_parse_to_the_last_byte(self):
        scripts = [decoded(r) for r in self.entries("DATA/TALK.BPE") if r]
        self.assertEqual(len(scripts), 68)
        self.assertEqual(max(map(len, scripts)), 0x46FB)
        exe = (self.tree / disc.EXE).read_bytes()
        takes_string = {op for op in range(0x62)
                        if struct.unpack_from("<I", exe, HANDLERS - 0x80010000 + 0x800 + op * 8 + 4)[0] & 0x8000}
        self.assertEqual(takes_string, tak.TEXT_OPS | tak.PATH_OPS)
        branches = texts = 0
        for data in scripts:
            _count, slots, code = tak.parse(data)
            starts = {i.off for i in code}
            self.assertTrue(all(s in starts for s in slots if s))
            for ins in code:
                for k in tak.targets(ins):
                    value = ins.args[k][1]
                    if value >= 0x100:
                        self.assertIn(value, starts, f"op {ins.op:02x} at {ins.off:#x}")
                        branches += 1
                strings = [v for kind, v in ins.args if kind == "s"]
                if ins.op in tak.PATH_OPS:
                    continue
                self.assertEqual(bool(strings), ins.op in tak.TEXT_OPS)
                for s in strings:
                    self.assertEqual(s.index(0), len(s) - 1)
                    s[:-1].decode("cp932")
                    texts += 1
        self.assertEqual((branches, texts), (1958, 4612))

    def test_status_names(self):
        for raw, size, count in zip(self.entries("DATA/STATUS.BPE"), (34, 50, 32), (111, 62, 180)):
            table = decoded(raw)
            self.assertEqual(len(table), size * count)
            for i in range(count):
                name = table[i * size:i * size + 17]
                self.assertEqual((name[16], table[i * size + 17]), (0, i))
                name.rstrip(b"\0").decode("cp932")

    def test_font_sizes(self):
        sizes = [len(decoded(r)) for r in self.entries("DATA/PARTS.BPE")]
        self.assertEqual(sizes[:3], [256 * 8, 6879 * 18, 80 * 18])

    def test_digest_script_names_every_event_archive(self):
        named = {v.rstrip(b"\0").decode("ascii").replace("\\", "/") for ins in voices.script(voices.DIGEST)
                 if ins.op in tak.PATH_OPS for kind, v in ins.args if kind == "s"}
        self.assertEqual(named, {f"EV_ACT1/{p.name}" for p in (self.tree / "EV_ACT1").iterdir()})
        self.assertEqual(len(named), 29)

    def test_event_archives_hold_full_screen_pictures_only(self):
        pictures = 0
        for path in sorted((self.tree / "EV_ACT1").iterdir()):
            for raw in filter(None, self.entries(f"EV_ACT1/{path.name}")):
                data = decoded(raw)
                self.assertEqual(data[:4], b"\x10\0\0\0", path.name)
                self.assertEqual([im.size for im in gfx.tim(data)], [(320, 240)], path.name)
                pictures += 1
        self.assertEqual(pictures, 182)

    def test_voice_clips_fit_their_channels(self):
        """Every clip the digest and the introductions play exists and is no longer than its channel's sound."""
        length = {}
        for xa in (33, 34, 40, 41):
            data = (self.tree / f"CV/CV{xa:03d}.XA").read_bytes()
            self.assertEqual(len(data) % voices.SECTOR, 0)
            for ch, offs in voices.channels(data).items():
                self.assertEqual({data[o + 3] for o in offs}, {5}, "stereo, 18.9 kHz")
                length[xa, ch] = len(offs) * voices.SECONDS
        digest, intros = voices.played(voices.DIGEST), voices.played(voices.INTROS)
        self.assertEqual((len(digest), len(intros)), (29, 26))
        for xa, ch, start, end in digest + intros:
            self.assertEqual(start, 0)
            self.assertLessEqual(end, length[xa, ch] + 0.1, (xa, ch))
        self.assertEqual({(c[0], c[1]) for c in digest + intros}, set(length))


if __name__ == "__main__":
    unittest.main()
