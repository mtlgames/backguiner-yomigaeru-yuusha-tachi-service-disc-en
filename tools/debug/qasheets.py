"""Review sheets of an English tour, each row the English screen on the left and the original's on the right.

    python -X utf8 tools/debug/qasheets.py [text scenes speech opening stress]   default: all, into work/qa/tour/<group>/

Input (English | original), all from a cold boot:
  text     view.py: work/qa/view_en | work/qa/view: every string in the game's windows, cropped to the window
  scenes   regen.py: work/states/en | scenes: full frames (the voiced scenes are left to `speech`, but for digest_0e and its
           caption), work/states/en_battle | scenes_battle, and work/qa/boot/en | jp: the publisher card, frame 840 of a
           boot without a route
  speech   speechtour.py: every subtitle, a strip of work/qa/speech/<scene>/ | the Japanese of movies/subs.tsv in letters of
           ours, as the original has only speech
  opening  opentour.py: every shot of work/qa/opening/en with a card | jp, the shot next to it in movie frames
  stress   stress.py: work/qa/stress/en | jp: full frames
A sheet is rewritten only when its pixels changed, so verdicts on unchanged sheets keep counting (qa_gate.py).
The groups run side by side, a process each. Exit 1 when an English shot has no original beside it.
"""
import argparse
import io
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path += [str(ROOT / "tools"), str(ROOT / "tools/debug")]
import extract  # noqa: E402
import movtext  # noqa: E402
import speech  # noqa: E402

QA, STATES, TOUR = ROOT / "work/qa", ROOT / "work/states", ROOT / "work/qa/tour"
W, UP, LABEL, HIGH = 320, 2, 14, 1500  # pixels; HIGH: a sheet's height, what a reviewer reads without shrinking
FRAME = (90, 255, 255)  # a window's edge
DEVELOPERS = ("120:", "121:")  # menus no player sees, kept Japanese (script/keep_jp.txt)
SCENE_DIRS = {"en": "scenes", "en_battle": "scenes_battle"}
VOICED = re.compile(r"(digest|intro)_[0-9a-f]{2}$")


def table(folder: Path) -> dict[str, list[Path]]:
    """{string id: its shots} of a view.py run."""
    rows = (folder / "strings.tsv").read_text(encoding="utf-8").rstrip("\n").split("\n")[1:]
    return {sid: [folder / s for s in shots.split()] for sid, shots, _text in (r.split("\t", 2) for r in rows)}


def load(path: Path) -> Image.Image:
    with Image.open(path) as im:
        return im.convert("RGB")


def window(im: Image.Image) -> tuple[int, int]:
    """(first, last) row of the windows on a shot of the string viewer; of the letters where a string has no window (script 110)."""
    data, edge = im.tobytes(), bytes(FRAME)
    found = [y for y in range(im.height) if data.count(edge, y * W * 3, (y + 1) * W * 3) > 20]
    if not found:
        box = im.convert("L").point(lambda v: 255 * (v > 60)).getbbox()
        return (box[1], box[3]) if box else (0, 16)
    return found[0], found[-1]


def text_rows():
    en, jp = table(QA / "view_en"), table(QA / "view")
    first: dict[Path, str] = {}
    for sid, shots in en.items():
        for shot in shots:
            first[shot] = sid  # the last id wins: a speaker name shares the shot of its line
    seen, script = set(), extract.load()
    for shot, sid in first.items():
        if sid.startswith(DEVELOPERS) or (sid.startswith("exe:") and sid not in script):  # bytes that only look like text
            continue
        page = int(re.search(r"_(\d+)\.png$", shot.name)[1])
        a, twins = load(shot), jp.get(sid, [])
        b = load(twins[min(page, len(twins)) - 1]) if twins else None
        spans = [window(im) for im in (a, b) if im]
        top, bottom = max(min(s[0] for s in spans) - 3, 0), min(max(s[1] for s in spans) + 4, 240)
        pair = [im.crop((0, top, W, bottom)) if im else None for im in (a, b)]
        key = tuple(im.tobytes() if im else b"" for im in pair)
        if key in seen:  # the same line in the same window
            continue
        seen.add(key)
        yield sid.split(":")[0], f"{sid} p{page}", pair


MOVIE = "opening (movie, no counterpart here)"  # label of the one scene without its original


def scene_rows():
    for new, old in SCENE_DIRS.items():
        for shot in sorted((STATES / new).glob("*.png")):
            if VOICED.match(shot.stem) and shot.stem != "digest_0e":
                continue
            twin = STATES / old / shot.name
            if shot.stem == "opening":  # the movie starts later than the original's: opening_rows has the same frames side by side
                yield new, MOVIE, [load(shot), None]
                continue
            yield new, shot.stem, [load(shot), load(twin) if twin.is_file() else None]
    shot, twin = (QA / "boot" / side / "f000840.png" for side in ("en", "jp"))
    yield "boot", "publisher card", [load(shot), load(twin) if twin.is_file() else None]


def japanese() -> dict[tuple[int, int, int], str]:
    """{(file, channel, first tick): Japanese} of the subtitles."""
    out = {}
    for r in speech.table():
        name, channel = r["id"].split(":")[0].split("_")
        out[int(name[2:]), int(channel), round(float(r["start"]) * speech.TICKS)] = r["jp"]
    return out


def speech_rows():
    import speechtour
    said, letters = japanese(), ImageFont.truetype("msgothic.ttc", 16)
    for scene in speechtour.SCENES:
        number = speech.DIGEST if scene.startswith("digest") else speech.INTROS
        lines = [(f, c, first) for f, c, _s in speechtour.clips_of(scene) for first, _end, _en in
                 speech.clips(number).get((f, c), [])]
        log = (QA / "speech" / scene / "log.txt").read_text(encoding="utf-8", errors="replace")
        came = [line.split() for line in log.splitlines() if line.startswith("SUB ")]
        if len(came) != len(lines):
            raise ValueError(f"{scene}: {len(came)} subtitles seen, {len(lines)} wanted: speechtour.py first")
        top = max(speech.PLACES[number][0] - 4, 0)
        for event, (f, c, first) in zip(came, lines):
            left = load(QA / "speech" / scene / f"sub_{first:05d}_{event[4]}.png").crop((0, top, W, min(top + 48, 240)))
            right, text = Image.new("RGB", left.size, (0, 0, 60)), said[f, c, first]
            draw = ImageDraw.Draw(right)
            for k in range(0, len(text), 19):
                draw.text((4, 1 + k // 19 * 16), text[k:k + 19], (220, 220, 220), letters)
            yield scene.split("_")[0], f"{scene} CV{f:03d}_{c:02d} tick {first}", [left, right]


def opening_rows():
    cards = [(int(r["first"]), int(r["last"])) for r in movtext.cards()]
    twins = {int(p.stem[1:]): p for p in (QA / "opening/jp").glob("m*.png")}
    for shot in sorted((QA / "opening/en").glob("m*.png")):
        at = int(shot.stem[1:])
        if any(a <= at <= z + 3 for a, z in cards):
            near = min(twins, key=lambda n: abs(n - at), default=None)
            yield "opening", f"opening movie, frame {at}", [load(shot), load(twins[near]) if near and abs(near - at) < 8 else None]


def stress_rows():
    for shot in sorted((QA / "stress/en").glob("*/*.png")):
        twin = QA / "stress/jp" / shot.parent.name / shot.name
        yield shot.parent.name, f"{shot.parent.name} {shot.stem}", [load(shot), load(twin) if twin.is_file() else None]


GROUPS = {"text": text_rows, "scenes": scene_rows, "speech": speech_rows, "opening": opening_rows, "stress": stress_rows}


def write(path: Path, rows) -> None:
    height = sum(LABEL + UP * pair[0].height for _name, pair in rows)
    sheet = Image.new("RGB", (2 * UP * W + 8, height), (70, 0, 70))
    draw, y = ImageDraw.Draw(sheet), 0
    for name, pair in rows:
        draw.text((2, y + 1), name, (255, 255, 0))
        for k, im in enumerate(pair):
            if im:
                sheet.paste(im.resize((UP * W, UP * im.height), Image.NEAREST), (k * (UP * W + 8), y + LABEL))
        y += LABEL + UP * pair[0].height
    if path.is_file() and ((old := load(path)).size == sheet.size) and not ImageChops.difference(old, sheet).getbbox():
        path.touch()  # shot again on this build, same pixels
        return
    data = io.BytesIO()
    sheet.save(data, "PNG", compress_level=2)  # the default takes three times as long
    path.write_bytes(data.getvalue())


def build(group: str) -> tuple[bool, str]:
    out, sheets, alone = TOUR / group, {}, []
    out.mkdir(parents=True, exist_ok=True)
    for part, name, pair in GROUPS[group]():
        if pair[1] is None and name != MOVIE:
            alone.append(name)
        pages = sheets.setdefault(part, [[]])
        if pages[-1] and sum(LABEL + UP * p[0].height for _n, p in [*pages[-1], (name, pair)]) > HIGH:
            pages.append([])
        pages[-1].append((name, pair))
    keep = set()
    for part, pages in sheets.items():
        for n, page in enumerate(pages, 1):
            path = out / f"{part}_{n:02d}.png"
            keep.add(path)
            write(path, page)
    for old in set(out.glob("*.png")) - keep:
        old.unlink()
    total = sum(len(p) for pages in sheets.values() for p in pages)
    return bool(total and not alone), f"{group}: {total} pairs on {len(keep)} sheets" + (
        f"; no original for {' '.join(alone[:20])}" if alone else "")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("groups", nargs="*", help=" ".join(GROUPS))
    args = ap.parse_args()
    if bad := set(args.groups) - set(GROUPS):
        ap.error(f"no such group: {' '.join(bad)}")
    passed = True
    with ProcessPoolExecutor(len(GROUPS)) as pool:
        for ok, text in pool.map(build, args.groups or GROUPS):
            passed &= ok
            print(text, flush=True)
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
