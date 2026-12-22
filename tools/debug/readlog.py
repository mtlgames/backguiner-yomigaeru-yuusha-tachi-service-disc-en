"""Read a charlog.lua log: the text the game drew, as Japanese.

    python -X utf8 tools/debug/readlog.py work/qa/RUN/log.txt      P lines (print) and C lines (putchar, joined), in order
"""
import re
import sys
from pathlib import Path


def show(code: int) -> str:
    raw = bytes([code]) if code < 0x100 else code.to_bytes(2, "big")
    return raw.decode("cp932", "replace")


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    last = None
    for line in Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace").splitlines():
        if m := re.search(r"\bP (\d+) ([0-9a-f]+) ([0-9a-f]*)$", line):
            out = f"P {m[1]} {m[2]} {bytes.fromhex(m[3]).decode('cp932', 'replace')}"
        elif m := re.search(r"\bC (\d+) ((?:[0-9a-f]+/\d+ ?)+)$", line):
            cells = [c.split("/") for c in m[2].split()]
            out = f"C {m[1]} {'/'.join(sorted({s for _, s in cells}))}px {''.join(show(int(c, 16)) for c, _ in cells)}"
        else:
            continue
        key = out.split(" ", 2)[2]
        if key != last:
            print(out)
        last = key
    return 0


if __name__ == "__main__":
    sys.exit(main())
