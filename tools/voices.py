"""Cut the voice clips out of CV/*.XA. Format and script opcode: docs/re/voices.md.

    python -X utf8 tools/voices.py CV033 [CV034 ...]    work/voice/CV033_00.wav ..., one per XA channel
    python -X utf8 tools/voices.py --list               every clip the digest (042) and the introductions (045) play

A file holds up to 16 interleaved channels: 2336-byte sectors, u8 file, u8 channel, u8 submode, u8 coding first.
"""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import bpe  # noqa: E402
import disc  # noqa: E402
import movies  # noqa: E402
import tak  # noqa: E402

OUT = ROOT / "work/voice"
SECTOR = 2336
AUDIO = 0x04            # submode bit
SECONDS = 2016 / 18900  # one sector: stereo, 18.9 kHz (coding 05)
DIGEST, INTROS = 42, 45


def channels(data: bytes) -> dict[int, list[int]]:
    """Channel -> offsets of its audio sectors."""
    found = {}
    for off in range(0, len(data), SECTOR):
        if data[off + 2] & AUDIO:
            found.setdefault(data[off + 1], []).append(off)
    return found


def script(entry: int) -> list[tak.Ins]:
    arc = (disc.tree() / "DATA/TALK.BPE").read_bytes()
    off, size = bpe.entries(arc)[entry]
    return tak.parse(bpe.decompress(arc[off:off + size]))[2]


def played(entry: int) -> list[tuple[int, int, float, float]]:
    """(XA number, channel, start s, end s) of every `4C xa, channel, s, 1/100 s, s, 1/100 s` in a script."""
    clips = []
    for ins in script(entry):
        if ins.op == 0x4C and ins.args:
            xa, ch, s0, h0, s1, h1 = (v for _, v in ins.args)
            clips.append((xa, ch, s0 + h0 / 100, s1 + h1 / 100))
    return clips


def cut(name: str) -> list[str]:
    data = (disc.tree() / f"CV/{name}.XA").read_bytes()

    def one(item) -> str:
        ch, offs = item
        raw, wav = OUT / f"{name}_{ch:02d}.str", OUT / f"{name}_{ch:02d}.wav"
        raw.write_bytes(b"".join(movies.SYNC + data[o:o + SECTOR] for o in offs))
        movies.ffmpeg("-f", "psxstr", "-i", str(raw), str(wav))
        raw.unlink()
        return f"{wav.name}: {len(offs) * SECONDS:.1f} s"

    OUT.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        return list(pool.map(one, sorted(channels(data).items())))


def main() -> int:
    if "--list" in sys.argv:
        for entry in (DIGEST, INTROS):
            clips = played(entry)
            print(f"script {entry:03d}: {len(clips)} clips, {sum(c[3] - c[2] for c in clips):.0f} s")
            print(" ".join(f"CV{xa:03d}/{ch:02d}:{end:.1f}" for xa, ch, _, end in clips))
        return 0
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    for name in sys.argv[1:]:
        print("\n".join(cut(name)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
