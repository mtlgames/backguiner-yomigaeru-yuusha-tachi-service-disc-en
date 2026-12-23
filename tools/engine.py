"""Builds the English executable: the text engine (tools/asm/engine.asm, speech.asm), its font and the strings of the EXE.

The payload lies between the game's BSS and its heap, so the EXE file grows to reach it (docs/re/engine.md):
CODE, FONT (tools/font.py), PTRS (u32 addresses of up to 1024 strings), the strings. Behind the file, up to the heap, are
the WORKBUF_SIZE bytes the subtitles are drawn in. A string of the original EXE stays where it is and becomes the 3-byte code
[str:N]: no reference to it has to change.
"""
import struct
import subprocess
import tempfile
from functools import cache
from pathlib import Path

import font
import gametext

ROOT = Path(__file__).resolve().parents[1]
FILE_BASE = 0x80010000 - 0x800  # address of file offset 0
BSS_END = 0x800963E0
CODE = 0x800963F0
FONT = CODE + 0x2000
PTRS = FONT + 0xA00
MAX_STRINGS = 1024
STRINGS = PTRS + 4 * MAX_STRINGS
WORKBUF_SIZE = 0x1A40
LIMIT = 0x800AF800  # the heap must keep the game's one block of 0x140000 bytes, and the block must end below 801F0000,
# where the debug tools keep their log (tools/debug/warp.lua)
SCRIPT_BUFFER, SCRIPT_BUFFER_JP = 0x7C00, 0x5000  # bytes for a script of TALK.BPE, packed or not: ours, the original's
SCRIPT_MORE = -(-2 * (SCRIPT_BUFFER - SCRIPT_BUFFER_JP) // 0x400)  # KB that pool chunk 0 takes from chunk 2 for the two buffers


class Strings:
    """The engine's string table: add() returns the [str:N] code of a string, one entry for equal ones."""

    def __init__(self):
        self.items: list[bytes] = []
        self.index: dict[bytes, int] = {}

    def add(self, raw: bytes) -> bytes:
        if 0 in raw or 4 in raw:  # 4: the menu's copy routine follows one level only
            raise ValueError(f"zero or nested string in {raw!r}")
        if raw not in self.index:
            self.index[raw] = len(self.items)
            self.items.append(raw)
        return gametext.number_code("str", self.index[raw])

    def layout(self) -> tuple[bytes, bytes]:
        """(pointer table, strings)"""
        if len(self.items) > MAX_STRINGS:
            raise ValueError(f"{len(self.items)} strings, the table holds {MAX_STRINGS}")
        table, body = bytearray(), bytearray()
        for raw in self.items:
            table += struct.pack("<I", STRINGS + len(body))
            body += raw + b"\0"
        return bytes(table), bytes(body)


@cache
def symbols() -> dict[str, int]:
    """Addresses of the labels in tools/asm; the code comes before the strings, so they hold for every build."""
    import extract
    with tempfile.TemporaryDirectory() as tmp:
        listing = Path(tmp) / "symbols.txt"
        build(extract.exe_bytes(), {}, Strings(), listing)
        rows = [line.split() for line in listing.read_text().splitlines()]
    return {r[1]: int(r[0], 16) for r in rows if len(r) == 2 and not r[1].startswith(("@", "."))}


def armips() -> Path:
    found = next((p for p in (ROOT / "tools/armips").glob("armips*") if p.is_file()), None)
    if found is None:
        raise FileNotFoundError("tools/armips is missing (see AGENTS.md)")
    return found


def assemble(exe: bytes, end: int, listing: Path | None = None) -> bytes:
    """The EXE with the code and hooks in it. `end`: start of the heap."""
    symbols = {"CODE": CODE, "FONT": FONT, "PTRS": PTRS, "PAYLOAD_END": end, "SCRIPT_BUFFER": SCRIPT_BUFFER,
               "SCRIPT_MORE": SCRIPT_MORE, "WORKBUF": end - WORKBUF_SIZE, "WORKBUF_SIZE": WORKBUF_SIZE}
    (ROOT / "work").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="asm_", dir=ROOT / "work") as tmp:
        target = Path(tmp) / "exe.bin"
        target.write_bytes(exe)
        args = [str(armips()), str(ROOT / "tools/asm/engine.asm"), "-erroronwarning", "-strequ", "EXE_FILE", target.as_posix(),
                "-strequ", "SPEECH_ASM", (ROOT / "tools/asm/speech.asm").as_posix(),
                "-strequ", "OPENING_ASM", (ROOT / "tools/asm/opening.asm").as_posix()]
        for name, value in symbols.items():
            args += ["-equ", name, f"0x{value:X}"]
        if listing:
            args += ["-sym2", str(listing)]
        r = subprocess.run(args, cwd=tmp, capture_output=True, text=True, errors="replace")
        if r.returncode:
            raise RuntimeError(f"armips failed:\n{r.stdout}{r.stderr}")
        return target.read_bytes()


def build(exe: bytes, texts: dict[int, bytes], strings: Strings, listing: Path | None = None) -> bytes:
    """The executable with the engine in it and the strings at the addresses of `texts` replaced (bytes, no zero)."""
    out = bytearray(exe)
    for address, raw in texts.items():
        at = address - FILE_BASE
        room = exe.index(b"\0", at) - at
        code = strings.add(raw) if room >= 3 else raw
        if len(code) > room:
            raise ValueError(f"{address:08X}: the original string has {room} bytes, too few for {raw!r} or a code")
        out[at:at + room] = code.ljust(room, b"\0")
    table, body = strings.layout()
    size = -(-(STRINGS + len(body) - FILE_BASE) // 0x800) * 0x800
    end = FILE_BASE + size + WORKBUF_SIZE
    if end > LIMIT:
        raise ValueError(f"payload ends at {end:08X}, over the limit {LIMIT:08X}")
    out += bytes(size - len(out))
    for address, data in ((FONT, font.table()), (PTRS, table), (STRINGS, body)):
        out[address - FILE_BASE:address - FILE_BASE + len(data)] = data
    struct.pack_into("<I", out, 0x1C, size - 0x800)  # header: bytes to load
    return assemble(bytes(out), end, listing)
