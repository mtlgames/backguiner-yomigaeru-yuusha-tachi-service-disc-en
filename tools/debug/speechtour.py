"""Plays the voiced scenes (digest and character introductions) of the English disc and proves every subtitle: it comes on its
tick, goes on its tick, and the shot shows its letters in white with their edge around them, where they belong.

    python -X utf8 tools/debug/speechtour.py [SCENE ...] [--jobs N] [--sheets]      default: all 53, about 2 min
    python -X utf8 tools/debug/speechtour.py --check                                only judge the last tour again

Writes work/qa/speech/<scene>/ (log, shots) and with --sheets a contact sheet for each scene, sheet_<scene>.png. Reads
build/backguiner_service_en.cue (build.py first). Exit 1 names each subtitle that is late, missing or wrong.
"""
import argparse
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from functools import cache
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path += [str(ROOT), str(ROOT / "tools")]
import build  # noqa: E402
import engine  # noqa: E402
import font  # noqa: E402
import insert  # noqa: E402
import speech  # noqa: E402
from skill import SCRIPTS  # noqa: E402

CUE, OUT = ROOT / "build/backguiner_service_en.cue", ROOT / "work/qa/speech"
LATE = 20  # ticks between a subtitle's time and its appearance: some start with a new picture, which takes 10 to 18 to unpack
SCENES = [f"digest_{n:02x}" for n in range(1, 0x1E) if n not in (3, 4)] + [f"intro_{n:02x}" for n in range(1, 0x1B)]


@cache
def script(number: int) -> bytes:
    import bpe
    data = insert.talk({})
    at, size = bpe.entries(data)[number - 1]
    return bpe.decompress(data[at:at + size])


def clips_of(scene: str) -> list[tuple[int, int, float]]:
    """(file, channel, seconds) of the clips a scene plays, in order."""
    import tak
    number, entry = (speech.DIGEST if scene.startswith("digest") else speech.INTROS), int(scene.split("_")[1], 16)
    _count, slots, code = tak.parse(speech.split(script(number))[0])
    start = slots[entry]
    end = min(s for s in [*slots, 0xFFFF] if s > start)
    return [(i.args[0][1], i.args[1][1], i.args[4][1] + i.args[5][1] / 100) for i in code
            if start <= i.off < end and i.op == 0x4C and i.args]


def play(scene: str, on: int) -> str:
    out = OUT / scene
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("sub_*.png"):
        old.unlink()
    frames = 2600 + round(sum(s for _f, _c, s in clips_of(scene)) * 60 * 1.1) + 2000  # the run ends with the scene
    r = subprocess.run([sys.executable, "-X", "utf8", f"{SCRIPTS}/emu.py", str(CUE), "--out", str(out), "--script",
                        "tools/debug/warp.lua", "--script", "tools/debug/speechtour.lua", "--var", f"SCENE='{scene}'",
                        "--var", "NOSTOP=1", "--var", f"SPEECH_ON=0x{on:X}", "--frames", str(frames)],
                       cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    return "" if r.returncode == 0 else f"{scene}: emu.py exit {r.returncode}: {(r.stdout + r.stderr)[-300:]}"


def bitmap(en: str, number: int) -> tuple[np.ndarray, np.ndarray]:
    """(ink, edge) of a subtitle on the whole screen, drawn here from the font: what the engine has to match."""
    top, rows = speech.PLACES[number]
    ink = np.zeros((240, 320), bool)
    glyphs, lines = font.glyphs(), en.split("[n]")
    for y, line in zip(rows[len(lines)], lines):
        x = (320 - speech.width(line)) // 2
        for char in line:
            advance, bits = glyphs[char]
            for n, row in enumerate(bits):
                row |= row >> 1
                for i in range(16):
                    if row >> 15 - i & 1:
                        ink[top + y + n, x + i] = True
            x += advance + 1
    edge = np.zeros_like(ink)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            edge |= np.roll(ink, (dy, dx), (0, 1))
    return ink, edge & ~ink


def judge(scene: str) -> tuple[list[str], int]:
    number = speech.DIGEST if scene.startswith("digest") else speech.INTROS
    lines = [line for f, c, _s in clips_of(scene) for line in speech.clips(number).get((f, c), [])]
    log = (OUT / scene / "log.txt").read_text(encoding="utf-8", errors="replace")
    events = [line.split() for line in log.splitlines() if line.startswith(("SUB ", "GONE "))]
    came = [e for e in events if e[0] == "SUB"]
    bad = [] if "\nOVER " in log else [f"{scene}: the scene didn't end"]
    if len(came) != len(lines):
        bad.append(f"{scene}: {len(came)} subtitles seen, {len(lines)} wanted")
    for e, (first, _end, en) in zip(came, lines):
        name = f"{scene} at {first}: {en!r}"
        if int(e[3]) != first or not 0 <= int(e[2]) - first <= LATE:
            bad.append(f"{name}: appeared at tick {e[2]}")
        shot = OUT / scene / f"sub_{first:05d}_{e[4]}.png"
        if not shot.is_file():
            bad.append(f"{name}: no shot")
            continue
        im = np.asarray(Image.open(shot).convert("RGB")).astype(int)
        ink, edge = bitmap(en, number)
        if im[ink].min() < 200 or im[edge].max() > 60:
            bad.append(f"{name}: letters from {im[ink].min()}, edge up to {im[edge].max()}")
    for e, after in zip(events, [*events[1:], None]):
        if e[0] == "SUB":  # each one goes with the next one or on its own tick
            end = next(b for a, b, _t in lines if a == int(e[3])) if any(a == int(e[3]) for a, _b, _t in lines) else 0
            gone = int(after[2]) if after else -1
            if not 0 <= gone - end <= LATE and not (after and after[0] == "SUB" and int(after[3]) == end):
                bad.append(f"{scene} at {e[3]}: gone at tick {gone}, wanted {end}")
    return bad, len(lines)


def sheet(scene: str) -> None:
    shots = sorted((OUT / scene).glob("sub_*.png"), key=lambda p: p.name)
    if not shots:
        return
    im = Image.new("RGB", (5 * 324, -(-len(shots) // 5) * 244), (90, 0, 90))
    for k, p in enumerate(shots):
        im.paste(Image.open(p).convert("RGB"), (k % 5 * 324, k // 5 * 244))
    im.save(OUT / f"sheet_{scene}.png")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scenes", nargs="*", metavar="SCENE")
    ap.add_argument("--jobs", type=int, default=10)
    ap.add_argument("--sheets", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    scenes, began = args.scenes or SCENES, time.time()
    if unknown := set(scenes) - set(SCENES):
        ap.error(f"no such scene: {sorted(unknown)}")
    bad = []
    if not args.check:
        kept = ROOT / "work/build/en/DATA/TALK.BPE"
        if not kept.is_file() or kept.read_bytes() != build.files()["DATA/TALK.BPE"]:
            print("the built disc is not what script/ and movies/ say now: run build.py first")
            return 1
        on = engine.symbols()["speech_on"]
        longest = sorted(scenes, key=lambda s: -sum(c[2] for c in clips_of(s)))
        with ThreadPoolExecutor(args.jobs) as pool:
            bad += [r for r in pool.map(lambda s: play(s, on), longest) if r]
    seen = 0
    for scene in scenes:
        faults, n = judge(scene)
        bad, seen = bad + faults, seen + n
        if args.sheets:
            sheet(scene)
    print("\n".join(bad[:60]))
    print(f"{len(scenes)} scenes, {seen} subtitles, {len(bad)} faults, {time.time() - began:.0f} s")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
