"""The subtitles of the digest and the character introductions, as tools/asm/speech.asm reads them: movies/subs.tsv in a table
behind the script that plays the clips. The disc's own scripts have the times (docs/re/voices.md).

attach(number, script) returns the script (game's number) with its table. Entry point 255 is the table's offset; all little-endian,
offsets count from the start of the script unless they say otherwise:
  clip       u8 file (CV033: 33), u8 channel, u16 offset of its subtitles; FF FF FF FF closes the list
  subtitle   u16 first tick, u16 the tick it is gone (60 a second), u16 text, from the subtitle's own start, u8 screen row, u8 0.
             In order; FFFF FFFF closes the list
  text       letters; 1 y x moves the pen; 0 ends it
"""
import struct
import sys
from functools import cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import font  # noqa: E402
import tak  # noqa: E402

DIGEST, INTROS = 43, 46
FILES = {DIGEST: ("CV033", "CV034"), INTROS: ("CV040", "CV041")}
SLOT, TICKS, W = 255, 60, 320
MOST = 300  # pixels a line
# screen row of the bitmap, then the pen's rows in it for one line and for two. The digest: as the prequel's movies. The
# introductions have the portraits (from x 16 or 224, y 116-196) and the names under them at the bottom: at the top there.
PLACES = {DIGEST: (196, {1: (15,), 2: (1, 15)}), INTROS: (6, {1: (1,), 2: (1, 15)})}


@cache
def table() -> list[dict[str, str]]:
    head, *rows = [r.split("\t") for r in (ROOT / "movies/subs.tsv").read_text(encoding="utf-8").splitlines()]
    if bad := [r for r in rows if len(r) != len(head)]:
        raise ValueError(f"subs.tsv: wrong column count in {bad[0]}")
    return [dict(zip(head, r)) for r in rows]


@cache
def widths() -> dict[str, int]:
    return {c: w + 1 for c, w in font.widths().items()}  # the engine draws subtitles in bold


def width(text: str) -> int:
    return sum(widths()[c] for c in text) - 1


def text(en: str, rows: dict[int, tuple[int, ...]]) -> bytes:
    lines = en.split("[n]")
    if len(lines) not in rows or max(map(width, lines)) > MOST:
        raise ValueError(f"subtitle too large: {en!r}")
    return b"".join(bytes((1, y, (W - width(t)) // 2)) + t.encode("ascii") for y, t in zip(rows[len(lines)], lines)) + b"\0"


def clips(number: int) -> dict[tuple[int, int], list[tuple[int, int, str]]]:
    """{(file, channel): [(first tick, tick it is gone, English)]} of a script; a line gives way to the next one."""
    out: dict[tuple[int, int], list[tuple[int, int, str]]] = {}
    for r in table():
        clip = r["id"].split(":")[0]
        name, channel = clip.split("_")
        if name not in FILES[number]:
            continue
        lines = out.setdefault((int(name[2:]), int(channel)), [])
        first, end = round(float(r["start"]) * TICKS), round(float(r["end"]) * TICKS)
        if end <= first or lines and first < lines[-1][1]:
            raise ValueError(f"{r['id']}: ends before it starts or overlaps the line before")
        lines.append((first, end, r["en"]))
    return out


def attach(number: int, script: bytes) -> bytes:
    if tak.parse(script)[1][SLOT]:
        raise ValueError(f"script {number}: entry point {SLOT} is in use")
    row, rows = PLACES[number]
    found, out = clips(number), bytearray(script)
    out += bytes(-len(out) % 4)
    start = len(out)
    out += bytes(4 * len(found)) + b"\xff" * 4
    for n, ((name, channel), lines) in enumerate(found.items()):
        struct.pack_into("<2BH", out, start + 4 * n, name, channel, len(out))
        at = len(out)
        out += bytes(8 * len(lines)) + b"\xff" * 8
        for k, (first, end, en) in enumerate(lines):
            struct.pack_into("<3H2B", out, at + 8 * k, first, end, len(out) - (at + 8 * k), row, 0)
            out += text(en, rows)
        out += bytes(-len(out) % 4)
    if len(out) > 0xFFFF:
        raise ValueError(f"script {number} grows to {len(out):#x} bytes: offsets are 16-bit")
    struct.pack_into("<H", out, 8 + 2 * SLOT, start)
    return bytes(out)


def split(script: bytes) -> tuple[bytes, bytes]:
    """(the script as it was, its table)"""
    start = struct.unpack_from("<H", script, 8 + 2 * SLOT)[0]
    if not start:
        return script, b""
    plain = bytearray(script[:struct.unpack_from("<H", script, 4)[0]])
    struct.pack_into("<H", plain, 8 + 2 * SLOT, 0)
    return bytes(plain), script[start:]
