"""Where an address of the prequel's executable (Kakusei-hen, SLPS_012.17) lies in this disc's (SLPS_014.48).

    python -X utf8 tools/portmap.py ADDR ...          hex RAM addresses of the prequel; prints ours
    python -X utf8 tools/portmap.py --back ADDR ...   the other way round
    python -X utf8 tools/portmap.py --new             code of this game that has no counterpart in the prequel

Both games share one engine. Code is matched on instruction words with their addresses masked out, starting from runs of
12 instructions that occur once in each file. Data is matched through the matched instructions that point at it: the
number of them that agree is printed, and other candidates with their votes. Needs the prequel's repo beside this one
(AGENTS.md) or its executable in $PREQUEL_EXE. A result is where the same code or data is, not proof that it still
behaves the same: check the listing (tools/exedis.py) before patching.
"""
import os
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))

import disc  # noqa: E402
import exerefs  # noqa: E402

PREQUEL = ROOT.parent / "backguiner-yomigaeru-yuusha-tachi-kakusei-hen-guiner-tensei-en" / "work/disc1/tree/SLPS_012.17"
BASE, HEADER = exerefs.BASE, exerefs.HEADER
RUN = 12


def words(exe: bytes) -> list[int]:
    n = (len(exe) - HEADER) // 4
    return list(struct.unpack_from(f"<{n}I", exe, HEADER))


def mask(w: int) -> int:
    """The instruction without the bits that change when code or data moves."""
    op = w >> 26
    if op in (2, 3):
        return op << 26
    if op in (8, 9, 0x0D, 0x0F) or op >= 0x20:
        return w & 0xFFFF0000
    return w


def match_code(old: list[int], new: list[int]) -> dict[int, int]:
    """{index of an old instruction: index of the new one}"""
    a, b = [mask(w) for w in old], [mask(w) for w in new]

    def once(seq):
        seen = {}
        for i in range(len(seq) - RUN + 1):
            key = tuple(seq[i:i + RUN])
            seen[key] = None if key in seen else i
        return {k: i for k, i in seen.items() if i is not None and len(set(k)) > RUN // 2}

    first, second = once(a), once(b)
    pairs: dict[int, int] = {}
    taken: set[int] = set()
    for key, i in first.items():
        j = second.get(key)
        if j is None or i in pairs:
            continue
        lo = 0
        while i - lo > 0 and j - lo > 0 and a[i - lo - 1] == b[j - lo - 1] and i - lo - 1 not in pairs and j - lo - 1 not in taken:
            lo += 1
        k = -lo
        while i + k < len(a) and j + k < len(b) and a[i + k] == b[j + k] and i + k not in pairs and j + k not in taken:
            pairs[i + k] = j + k
            taken.add(j + k)
            k += 1
    return pairs


def by_source(exe: bytes) -> dict[int, int]:
    """address of an instruction -> the address it refers to (pointer words left out)"""
    return {pc: target for target, refs in exerefs.references(exe).items() for kind, pc in refs if kind != "ptr"}


class Map:
    def __init__(self, old: bytes, new: bytes):
        self.old, self.new = words(old), words(new)
        self.code = match_code(self.old, self.new)
        ours, theirs = by_source(new), by_source(old)
        self.data: dict[int, Counter] = defaultdict(Counter)
        for i, j in self.code.items():
            t, u = theirs.get(BASE + i * 4), ours.get(BASE + j * 4)
            if t is not None and u is not None:
                self.data[t][u] += 1

    def find(self, addr: int) -> str:
        out = []
        index = (addr - BASE) // 4
        if index in self.code:
            out.append(f"code {BASE + self.code[index] * 4:08X}")
        if votes := self.data.get(addr):
            out.append("refs " + ", ".join(f"{t:08X} x{n}" for t, n in votes.most_common(3)))
        return "; ".join(out) or "not found"


def load(back: bool = False) -> Map:
    prequel = Path(os.environ.get("PREQUEL_EXE", PREQUEL))
    if not prequel.is_file():
        raise FileNotFoundError(f"the prequel's executable is missing: {prequel}")
    old, new = prequel.read_bytes(), (disc.tree() / disc.EXE).read_bytes()
    return Map(new, old) if back else Map(old, new)


def main() -> int:
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 2
    if args == ["--new"]:
        m = load()
        used = set(m.code.values())
        start = None
        for j in range(len(m.new) + 1):
            if j < len(m.new) and j not in used:
                start = j if start is None else start
            elif start is not None:
                if j - start >= 16:
                    print(f"{BASE + start * 4:08X}-{BASE + j * 4:08X} {j - start} words")
                start = None
        print(f"matched {len(m.code)} of {len(m.old)} words of the prequel, {len(m.new)} here")
        return 0
    back = args[0] == "--back"
    m = load(back)
    for a in args[back:]:
        print(f"{int(a, 16):08X} -> {m.find(int(a, 16))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
