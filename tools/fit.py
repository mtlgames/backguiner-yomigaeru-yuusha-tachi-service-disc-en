"""Width gate: every text group has a box measured in the game with a shot, and every English string fits its box.

    python -X utf8 tools/fit.py                  all of script/; exit 1 on a string that doesn't fit or a missing box
    python -X utf8 tools/fit.py ID [TEXT]        lays one string out (its English, or TEXT) and prints each line's width
    python -X utf8 tools/fit.py --text           without the shots (work/ isn't in git): what the pre-commit check runs
    python -X utf8 tools/fit.py --marker         all of it, and the marker disc's tour: every string shows its id, none Japanese

docs/boxes.tsv has a row per group (column `box` of script/): group, px, width in pixels, shot, note. The note starts with
"lines=N" and goes on with "mono" for a box with 8 px lines, where only the game's own 8 px font fits.
The layout is the engine's (docs/re/engine.md): widths from tools/font.py, fields at their widest (FIELDS below). The
skill's scripts/boxes.py then checks the table itself: each group has a row, each row a shot that exists. The titles of
the save files (TITLE_BOX) are in neither: the console's memory card screen draws them, and insert.encode checks their size.
"""
import re
import subprocess
import sys
from functools import cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import extract  # noqa: E402
import font  # noqa: E402
import gametext  # noqa: E402
import insert  # noqa: E402

BOXES = ROOT / "docs/boxes.tsv"
TEXT = ROOT / "work/boxes/text.tsv"
WINDOW = 288  # inside of the message window and of the one with place and time
PRESETS = {6: 192}  # windows op 1A opens (engine.asm): 6 is narrower, 2 as wide as WINDOW
BOLD = {"sta0:": 116, "sta1:": 119}  # units and pilots in bold on the status screen, one pixel more a letter: to the frame, to LV
# (119 also ends before "Kills" on the pilot page: exe:0142C4 starts at 235 + 17, the name at 128)
DIGITS = 3  # of a %d without a width: levels, damage and percentages
SHORT = {"exe:012AC8": 1, "exe:013150": 1, "exe:014380": 1,  # pages of a list
         "exe:0102C0": 1, "exe:010304": 1, "exe:01007C": 1,  # discs, scale of the map
         "exe:012B3C": 2,  # chapters 1-27
         "exe:014208": 2, "exe:06CB0C": 2, "exe:06CB14": 2, "exe:014908": 2, "exe:01491C": 2}  # ranges, shots, units
ARCS = ["exe:06C900", "exe:06C908", "exe:06C910"]  # the table at 80067860
# Widest value of each %s: ids of script/ whose English (or Japanese) can stand there, or a prefix of ids.
FIELDS = {
    "exe:0102C0": [ARCS],
    "exe:012A90": [["exe:06CA0C", "exe:06CA14"]],
    "exe:012AD4": [ARCS],
    "exe:012E04": [["exe:06CA0C", "exe:06CA14"]],
    "exe:014364": [["sta0:"]],
    "exe:01440C": [["sta1:"]],
    "exe:014424": [["sta0:"]],
    "exe:0144E8": [[], ["exe:014508", "exe:06CB58"]],  # the first is the lines of the weapons
    "exe:0145E4": [["sta2:007"]],  # 8003FF1C: this item only
    "exe:014674": [["sta0:"]],
    "exe:014908": [["sta2:010"]],  # the one weapon of kind 7
    "exe:06CAF0": [["sta0:046"]],  # the one unit of kind 4
}
# Longest result in bytes, with the 0 at its end, of strings that go through sprintf into a buffer on the stack.
# 0144E8: 0x80 less four weapons (insert.WEAPON_BYTES and 5 bytes of codes each).
BYTES = {"exe:0102C0": 0xA0, "exe:012B24": 0x38, "exe:013D8C": 0x50, "exe:01440C": 0x40, "exe:0144E8": 0x80 - 4 * 13}


@cache
def widths() -> dict[str, int]:
    return font.widths()


@cache
def rows() -> dict[str, dict[str, str]]:
    return extract.load()


def boxes() -> dict[str, dict]:
    out = {}
    for line in BOXES.read_text(encoding="utf-8").split("\n"):
        if line and not line.startswith("#"):
            group, _wrap, width, _shot, note = line.split("\t")
            words = note.replace(";", " ").split()
            limit = next(int(w[6:]) for w in words if w.startswith("lines="))
            out[group] = {"width": int(width), "lines": limit, "mono": "mono" in words[:2]}
    return out


def filled(name: str, text: str) -> str:
    """printf fields replaced by their widest value."""
    values = iter(FIELDS.get(name, []))

    def value(match):
        field = match[0]
        if field == "%%":
            return "%"
        size = re.search(r"\d+", field)
        if field[-1] != "s":
            return "0" * (int(size[0]) if size else SHORT.get(name, DIGITS))
        prefixes = next(values, None)
        if prefixes is None:
            raise ValueError("add the widest %s of this string to FIELDS in tools/fit.py")
        found = [gametext.plain(r["en"] or r["jp"]) for i, r in rows().items() if prefixes and i.startswith(tuple(prefixes))]
        return max((gametext.FIELD.sub("000", t) for t in found), default="", key=lambda t: sum(widths().get(c, 12) for c in t))

    parts = re.split(f"({gametext.TOKEN.pattern})", text)  # not inside codes: [c:%c]
    return "".join(p if n % 2 else gametext.FIELD.sub(value, p) for n, p in enumerate(parts))


def layout(text: str, cell: int = 12) -> list[list[int]]:
    """Right edge of every line, per page ([clear] starts a page). cell: of the window, 8 in the "mono" boxes."""
    pages, pen = [[0]], 0
    vwf, half, bold = bool(re.search("[a-z]", gametext.plain(text))), False, 0
    for part in re.split(f"({gametext.TOKEN.pattern})", gametext.english(text)):
        name, _, arg = part[1:-1].partition(":")
        if not gametext.TOKEN.fullmatch(part):
            glyphs = part
        elif part in ("[lb]", "[rb]"):
            glyphs = "[" if part == "[lb]" else "]"
        elif part in ("[1C]", "[1D]"):
            pen, glyphs = (pen + 1 & ~1) + 8, ""
        else:
            glyphs = ""
            if part == "[n]":
                pages[-1].append(0)
                pen = 0
            elif part == "[clear]":
                if pages != [[0]]:
                    pages.append([0])
                pen = 0
            elif part in ("[half]", "[/half]"):
                half = part == "[half]"
            elif part in ("[vwf]", "[mono]"):
                vwf = part == "[vwf]"
            elif part in ("[f1000]", "[/f1000]"):  # bold: a pixel more for each letter
                bold = int(part == "[f1000]")
            elif name == "x":
                if pen > int(arg):
                    raise ValueError(f"the text in front of {part} is {pen} px wide and runs into that column")
                pen = int(arg)
        for char in glyphs:
            if vwf and char in widths():
                pen += widths()[char] + bold
            elif char == " ":
                pen += 8 if half or cell == 8 else 6
            else:
                pen = (pen + 1 & ~1) + (8 if char.isascii() or "\uff61" <= char <= "\uff9f" else 12)
        pages[-1][-1] = max(pages[-1][-1], pen)
    return pages


def problems(name: str, text: str, box: dict) -> list[str]:
    out = []
    try:
        full = filled(name, text)
        pages, size = layout(full, 8 if box["mono"] else 12), len(gametext.encode(gametext.english(full))) + 1
    except ValueError as e:
        return [str(e)]
    if size > BYTES.get(name, size):
        out.append(f"{size} bytes with its fields filled in, the game's buffer holds {BYTES[name]}")
    for page in pages:
        out += [f"line {n + 1} is {w} px wide, the box {box['width']}" for n, w in enumerate(page) if w > box["width"]]
        if len(page) > box["lines"] and page[box["lines"]:] != [0] * (len(page) - box["lines"]):
            out.append(f"{len(page)} lines, the box holds {box['lines']}")
    if name[:5] in BOLD and (bold := pages[0][0] + len(gametext.plain(full))) > BOLD[name[:5]]:
        out.append(f"{bold} px wide in bold on the status screen, where {BOLD[name[:5]]} fit")
    if box["mono"] and any("[mono]" not in line for line in text.split("[n]")[:1]):
        out.append("this box has 8 px lines: start with [mono]")
    return out


def kept() -> set[str]:
    lines = (extract.SCRIPT / "keep_jp.txt").read_text(encoding="utf-8").splitlines()
    return {line.split(None, 1)[0] for line in lines if line and not line.startswith("#")}


def joined() -> list[str]:
    """Strings that go on behind the text of the one before them, in the same window: do both fit one line and three lines?
    `problems` sees each alone. A window, a name or an entry point starts afresh; a caption follows its building only.
    Also: does a place fit the preset the build opens for it (insert.wider)? Too long a line pushes its own start out."""
    import bpe
    import disc
    import tak
    script, out = rows(), []
    data = (disc.tree() / "DATA/TALK.BPE").read_bytes()
    for number, (at, size) in enumerate(bpe.entries(data), 1):
        raw = data[at:at + size]
        if not raw:
            continue
        raw, new = bpe.decompress(raw) if bpe.is_block(raw) else raw, {}
        if number == extract.INTROS:  # names side by side: insert.py makes room for them, if there is any
            new = {int(i[4:], 16): insert.encode(r["en"], "") for i, r in script.items() if r["box"] == "intro_name" and r["en"]}
        try:
            _count, slots, code = tak.parse(insert.wider(raw, number, new))
        except ValueError as e:
            out.append(f"script {number:03d}: {e}")
            continue
        before, room = None, WINDOW
        for ins in code:
            if ins.op == 0x1A:
                room = PRESETS.get(ins.args[0][1], WINDOW)
            elif ins.op in (0x1B, 0x59):
                room = WINDOW
            if ins.off in slots or ins.op in (0x00, 0x01, 0x02, 0x1A, 0x1B, 0x52, 0x59):  # end, exit, jump, windows, name
                before = None
            if ins.op not in (0x1C, 0x58):  # print, message
                continue
            name = f"{number:03d}:{ins.off:04x}"
            row = script.get(name)
            if not row or not row["en"]:
                before = None
                continue
            if ins.op == 0x1C and room < WINDOW and (wide := max(map(max, layout(filled(name, row["en"]))))) > room:
                out.append(f"{name}: {wide} px in a window of {room}: add its op 1A to insert.LONG_PLACES")
            follows =before and (row["box"] == before[1]["box"] or (before[1]["box"], row["box"]) == ("place", "caption"))
            if follows and not row["en"].startswith("[clear]"):
                old, new = layout(filled(before[0], before[1]["en"]))[-1], layout(filled(name, row["en"]))[0]
                if old[-1] + new[0] > WINDOW or len(old) + len(new) - 1 > 3:
                    out.append(f"{name}: goes on behind {before[0]}: {old[-1]} + {new[0]} px, {len(old)} + {len(new)} lines")
            before = name, row
    return out


def main() -> int:
    sizes, text_only, marker = boxes(), sys.argv[1:] == ["--text"], sys.argv[1:] == ["--marker"]
    if len(sys.argv) > 1 and not text_only and not marker:
        name = sys.argv[1]
        row = rows()[name]
        text = sys.argv[2] if len(sys.argv) > 2 else row["en"] or row["jp"]
        box = sizes[row["box"]]
        print(f"{row['box']}: {box['width']} px, {box['lines']} lines{', 8 px font' if box['mono'] else ''}")
        for page in layout(filled(name, text), 8 if box["mono"] else 12):
            print("  lines of", " ".join(map(str, page)), "px")
        found = problems(name, text, box)
        print("\n".join(found) or "fits")
        return bool(found)
    skip, bad, out = kept(), 0, []
    for name, row in rows().items():
        if name in skip or row["box"] == insert.TITLE_BOX:
            continue
        if row["box"] not in sizes:
            bad += 1
            print(f"{name}: docs/boxes.tsv has no row for {row['box']}")
        elif row["en"]:
            for problem in problems(name, row["en"], sizes[row["box"]]):
                bad += 1
                print(f"{name} {row['box']}: {problem}")
        out.append("\t".join((name, row["box"], gametext.plain(row["jp"].replace("[n]", "\\n")), gametext.plain(row["en"]))))
    TEXT.parent.mkdir(parents=True, exist_ok=True)
    TEXT.write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    done = sum(1 for n, r in rows().items() if r["en"] and n not in skip)
    if not text_only:  # reads the event scripts from the disc
        both = joined()
        bad += len(both)
        print("\n".join(both), end="\n" if both else "")
    print(f"{done} English strings laid out, {bad} problems")
    if text_only:
        return bool(bad)
    from skill import SCRIPTS
    gate = subprocess.run([sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "boxes.py"), str(TEXT), str(BOXES), "--root",
                           str(ROOT)], cwd=ROOT)
    unused = set(sizes) - {r["box"] for r in rows().values()}
    if unused:
        print(f"docs/boxes.tsv has groups that no string is in: {sorted(unused)}")
    tour = [["idcheck.py"], ["boxlog.py", "--japanese"]] if marker else []
    codes = [subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools/debug" / a[0]), *a[1:]], cwd=ROOT).returncode for a in tour]
    return 1 if bad or unused or gate.returncode or any(codes) else 0


if __name__ == "__main__":
    sys.exit(main())
