"""Write work/tmp/grown.bin/.cue: the original disc with files grown and moved, to prove that the game doesn't mind.

    python -X utf8 tools/debug/grown.py

- The executable is 0x4000 bytes longer (its header too), so every later file sits at a new sector, voice clips included.
- TALK.BPE and all of EV_ACT1/ have a gap after their table, so every entry sits at a new offset.
Then run scenes on it (scene_states.py regen --rom work/tmp/grown.cue) and compare with work/states/scenes.
"""
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "tools"))

import bpe  # noqa: E402
import disc  # noqa: E402


def shifted(arc: bytes, gap: int) -> bytes:
    """The same entries, `gap` bytes further on."""
    rows = bpe.entries(arc)
    first = min(o for o, s in rows if s)
    table = b"".join(struct.pack("<II", o + gap, s) for o, s in rows)
    head = struct.pack("<II", len(rows), len(arc) + gap) + table
    return head + bytes(first + gap - len(head)) + arc[first:]


def grown_exe(exe: bytes, more: int) -> bytes:
    size = struct.unpack_from("<I", exe, 0x1C)[0]
    return exe[:0x1C] + struct.pack("<I", size + more) + exe[0x20:] + bytes(more)


def files() -> dict[str, bytes]:
    tree = disc.tree()
    out = {disc.EXE: grown_exe((tree / disc.EXE).read_bytes(), 0x4000),
           "DATA/TALK.BPE": shifted((tree / "DATA/TALK.BPE").read_bytes(), 0x36000)}
    return out | {f"EV_ACT1/{p.name}": shifted(p.read_bytes(), 0x1800) for p in sorted((tree / "EV_ACT1").iterdir())}


if __name__ == "__main__":
    image = ROOT / "work/tmp/grown.bin"
    disc.pack(files(), image)
    print(image.with_suffix(".cue").relative_to(ROOT).as_posix())
