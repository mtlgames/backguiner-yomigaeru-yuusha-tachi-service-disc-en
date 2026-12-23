"""Puts English into the game's files: {id: text} in the notation of script/ -> {path on the disc: new bytes}.

Ids without a text keep the Japanese, so a half-translated game builds and runs. build.py calls files().
"""
import re
from functools import cache

import bpe
import disc
import engine
import extract
import font
import gametext
import speech
import tak

TITLE_BYTES = 64  # the BIOS memory card screen shows 32 full-width characters
TITLE_BOX = "card_title"
NAME_WINDOW, NAME_WINDOW_EN = (220, 100, 84, 12), (192, 100, 112, 12)  # x, y, w, h
MAPS = range(101, 110)  # scripts of the floors the player walks through
# Elsewhere, windows with a place name over 192 pixels: script -> op 1A. None has a portrait at the top right, which the wide one
# covers. In 059, 241C, 3718 and 38E8 have short names, but nothing erases the wide window before them: a narrow one would leave
# its end. 034 to 036 are new here (inside the Galderant). tools/fit.py names any other place that is too long.
LONG_PLACES = {30: (0x113E, 0x17C1), 31: (0x255,), 34: (0x245, 0xD70), 35: (0x2499, 0x2BFE), 36: (0x128E, 0x1549),
               59: (0x20F5, 0x2207, 0x241C, 0x24F4, 0x2E24, 0x368A, 0x3718, 0x38E8)}
INTRO_X, INTRO_Y, INTRO_WIDTH = (16, 120, 224), 204, 84  # up to three names side by side in the character introductions
INTRO_RIGHT, FRAME, GAP = 308, 8, 4  # where the right one ends; the frame around a window; between two frames, as in the original
NAME_BYTES = extract.NAME - 1
WEAPONS, WEAPON_BYTES = 2, 8  # the unit menu (8003E224) puts four names with their colours into one %s of 0x50 bytes


def full_width(text: str) -> str:
    """ASCII as full-width Shift-JIS, for the BIOS screen. printf fields stay."""
    out, at = "", 0
    for field in [*gametext.FIELD.finditer(text), None]:
        part = text[at:field.start() if field else len(text)]
        out += "".join("\u3000" if c == " " else {'"': "\u201d", "'": "\u2019"}.get(c, chr(ord(c) + 0xFEE0))
                       if " " <= c < "\x7f" else c for c in part)
        if field:
            out, at = out + field[0], field.end()
    return out


def encode(text: str, box: str) -> bytes:
    if box != TITLE_BOX:
        return gametext.encode(gametext.english(text))
    raw = gametext.encode(full_width(text))
    longest = len(re.sub(rb"%s", b"0000", raw))  # two full-width digits
    if longest > TITLE_BYTES:
        raise ValueError(f"save title of {longest} bytes, at most {TITLE_BYTES}: {text!r}")
    return raw


@cache
def font_widths() -> dict[str, int]:
    return font.widths()


def name_width(raw: bytes) -> int:
    """Pixels of an encoded name without codes in the middle; 12 for a 2-byte character."""
    text = gametext.plain(gametext.decode(raw))
    return sum(font_widths().get(c, 12) for c in text)


def intro_windows(places: list[int], needs: list[int]) -> list[tuple[int, int]]:
    """(x, w) of the names that stand side by side: those at `places` (indexes into INTRO_X), `needs` pixels wide."""
    if max(needs) <= INTRO_WIDTH:
        return [(INTRO_X[p], INTRO_WIDTH) for p in places]
    size = {p: -(-n // 4) * 4 for p, n in zip(places, needs)}
    wide = {p: s if p == 1 else max(INTRO_WIDTH, s) for p, s in size.items()}
    room = INTRO_RIGHT - INTRO_X[0] - (len(places) - 1) * (2 * FRAME + GAP)
    while sum(wide.values()) > room:  # the one with the most to spare gives way: the frames must not touch
        p = max(wide, key=lambda p: wide[p] - size[p])
        if wide[p] == size[p]:
            raise ValueError(f"names of {needs} px don't fit side by side")
        wide[p] -= 4
    out = {0: (INTRO_X[0], wide.get(0, 0)), 2: (INTRO_RIGHT - wide.get(2, 0), wide.get(2, 0))}
    if 1 in wide:  # in the middle of what the other two leave
        left = INTRO_X[0] + wide[0] + FRAME if 0 in wide else INTRO_X[0] - FRAME
        right = out[2][0] - FRAME if 2 in wide else INTRO_RIGHT + FRAME
        out[1] = ((left + right - wide[1]) // 2 // 4 * 4, wide[1])
    return [out[p] for p in places]


def intro_names(script: bytearray, new: dict[int, bytes]) -> None:
    """Widens the name windows of script 46 in place: groups of op 1B, each followed by its name, until the next op 52 or end."""
    group = []

    def place():
        if not group:
            return
        windows = intro_windows([INTRO_X.index(x) for _at, x, _n in group], [n for _at, _x, n in group])
        for (at, _x, _n), (x, w) in zip(group, windows):
            script[at], script[at + 2] = x, w
        group.clear()

    code = tak.parse(bytes(script))[2]
    for ins, after in zip(code, [*code[1:], None]):
        values = [v for _k, v in ins.args]
        if ins.op == 0x1B and values[1:4] == [INTRO_Y, INTRO_WIDTH, 12]:
            if any(x == values[0] for _at, x, _n in group):  # the next group; within one the middle name comes last
                place()
            text = new.get(after.off, after.args[-1][1][:-1])
            at = script.index(bytes(values[:4]), ins.off + 1, ins.off + ins.length)
            group.append((at, values[0], name_width(text)))
        elif ins.op in (0x00, 0x52):
            place()


def wider(script: bytes, number: int, new: dict[int, bytes] | None = None) -> bytes:
    """Windows of the script (game's number) that English needs wider: (op, its first bytes, new ones).

    Op 1B opens the name under a portrait, from 84 to 112 pixels to the left: "Superintendent Suda". Op 52 erases it, frame
    included. Op 1A opens a preset: on the maps the building and the room share a line, in preset 2 (engine.asm); so do long
    places. `new` are the strings that go into the script: the names of the character introductions."""
    swaps = [(0x1B, NAME_WINDOW, NAME_WINDOW_EN), (0x52, framed(NAME_WINDOW), framed(NAME_WINDOW_EN)), (0x1A, (6,), (2,))]
    out = bytearray(script)
    for ins in tak.parse(script)[2]:
        if ins.op == 0x1A and number not in MAPS and ins.off not in LONG_PLACES.get(number, ()):
            continue
        for op, old, value in swaps:
            if ins.op == op and tuple(v for _kind, v in ins.args[:len(old)]) == old:
                at = script.index(bytes(old), ins.off + 1, ins.off + ins.length)
                out[at:at + len(old)] = bytes(value)
    if number == extract.INTROS:
        intro_names(out, new or {})
    return bytes(out)


def framed(window: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
    x, y, w, h = window
    return x - FRAME, y - FRAME, w + 2 * FRAME, h + 2 * FRAME


def paired(number: int, script: bytes, original: bytes) -> list[tuple[tak.Ins, tak.Ins | None]]:
    """The instructions of a script of either build beside the original's; None beside a name that talk() added."""
    new, old = tak.parse(script)[2], tak.parse(original)[2]
    if len(new) != len(old):
        for off in sorted((o for n, o in extract.MISSED_NAMES if n == number), reverse=True):
            old.insert(next(k for k, ins in enumerate(old) if ins.off == off), None)
    return list(zip(new, old, strict=True))


def talk(texts: dict[str, str]) -> bytes:
    """DATA/TALK.BPE with the lines and speaker names in `texts`, and the subtitles of the voiced scenes."""
    data = (disc.tree() / "DATA/TALK.BPE").read_bytes()
    items = [data[o:o + s] for o, s in bpe.entries(data)]
    speakers = {row["jp"]: texts[i] for i, row in extract.load().items() if i.startswith("spk:") and i in texts}
    for index, raw in enumerate(items):
        if not raw:
            continue
        script, new = bpe.decompress(raw) if bpe.is_block(raw) else raw, {}
        for ins in tak.parse(script)[2]:
            text = texts.get(f"{index + 1:03d}:{ins.off:04x}")
            if ins.op == 0x59:
                text = speakers.get(gametext.decode(ins.args[-1][1][:-1]))
            if ins.op in tak.TEXT_OPS and text is not None:
                new[ins.off] = encode(text, "")
        if new:
            missed = {off: tak.speaker(encode(speakers.get(name, name), ""))
                      for (number, off), name in extract.MISSED_NAMES.items() if number == index + 1}
            script = tak.build(wider(script, index + 1, new), new, missed)
        if index + 1 in speech.FILES:
            script = speech.attach(index + 1, script)
        if new or index + 1 in speech.FILES:
            items[index] = bpe.compress(script)
            if max(len(script), len(items[index])) > engine.SCRIPT_BUFFER:
                raise ValueError(f"script {index + 1:03d} grew to {len(script):#x} bytes ({len(items[index]):#x} packed): "
                                 f"the buffer holds {engine.SCRIPT_BUFFER:#x}")
    return bpe.pack(items, 0x800)


def status(texts: dict[str, str], strings: engine.Strings) -> bytes | None:
    """DATA/STATUS.BPE with the names in `texts`. One over 16 bytes (a weapon: 8) goes to the engine's string table."""
    data = (disc.tree() / "DATA/STATUS.BPE").read_bytes()
    items = [data[o:o + s] for o, s in bpe.entries(data)]
    tables = [bytearray(bpe.decompress(r) if bpe.is_block(r) else r) for r in items]
    changed = set()
    for name, _kind, field in extract.names(tables):
        if name not in texts:
            continue
        table, record = int(name[3]), int(name[5:])
        raw = encode(texts[name], "")
        if len(raw) > (WEAPON_BYTES if table == WEAPONS else NAME_BYTES):
            raw = strings.add(raw)
        at = record * extract.RECORDS[table][0]
        tables[table][at:at + len(field)] = raw.ljust(len(field), b"\0")
        changed.add(table)
    for t in changed:
        items[t] = bpe.compress(bytes(tables[t])) if bpe.is_block(items[t]) else bytes(tables[t])
    return bpe.pack(items, 4 if any(o % 0x800 for o, _s in bpe.entries(data)) else 0x800) if changed else None


def files(texts: dict[str, str]) -> dict[str, bytes]:
    """Every changed file. The executable always has the engine, with or without English in it."""
    rows, strings = extract.load(), engine.Strings()
    out = {"DATA/STATUS.BPE": status(texts, strings), "DATA/TALK.BPE": talk(texts)}
    exe = {}
    for name, text in texts.items():
        if name.startswith("exe:"):
            exe[0x80000000 + int(name[4:], 16)] = encode(text, rows[name]["box"])
    out[disc.EXE] = engine.build(extract.exe_bytes(), exe, strings)
    return {path: data for path, data in out.items() if data is not None}
