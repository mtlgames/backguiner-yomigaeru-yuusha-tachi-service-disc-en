"""Plays the opening movie of the English disc from a cold boot, beside the original's, and proves the cards in it.

    python -X utf8 tools/debug/opentour.py [--every 6] [--check]     about 1 min; --check only judges the last tour again

It passes if the English movie is as long as the original and drops no more frames than MORE, and if every shot is the movie's
frame as opening.draw() has it. Writes work/qa/opening/en and jp (logs, shots) and sheet_1.png...: all the shots with a card.
Reads build/backguiner_service_en.cue (build.py first).
"""
import argparse
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "tools"))
import disc  # noqa: E402
import movtext  # noqa: E402
import opening  # noqa: E402
from skill import SCRIPTS  # noqa: E402

OUT = ROOT / "work/qa/opening"
FRAMES = 10500  # vblanks: the movie starts at about 1100 and has 2110 frames, 4 each
MORE = 20  # frames the cards may cost: the logo's fades (66 frames) take 5 or 6 vblanks a frame, not 4; all others keep the pace
OFF = 9  # mean levels a shot may be off: ffmpeg and the emulator don't decode a movie to the same colours


def play(which: str, every: int) -> str:
    out = OUT / which
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("m*.png"):
        old.unlink()
    cue = disc.cue() if which == "jp" else ROOT / "build/backguiner_service_en.cue"
    r = subprocess.run([sys.executable, "-X", "utf8", f"{SCRIPTS}/emu.py", str(cue), "--out", str(out), "--script",
                        "tools/debug/opentour.lua", "--var", f"TOUR_EVERY={every if which == 'en' else 200}", "--frames", str(FRAMES)],
                       cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    return "" if r.returncode == 0 else f"{which}: emu.py exit {r.returncode}: {(r.stdout + r.stderr)[-300:]}"


def pace(which: str) -> tuple[list[int], int, list[int]]:
    """(movie frames that were read, vblanks from the first to the last, vblanks between them)"""
    rows = [list(map(int, line.split()[1:])) for line in (OUT / which / "log.txt").read_text(encoding="utf-8").splitlines()
            if line.startswith("F ")]
    return [f for _n, f in rows], rows[-1][0] - rows[0][0], [b[0] - a[0] for a, b in zip(rows, rows[1:])]


def judge() -> list[str]:
    bad, (jp, jp_long, _), (en, en_long, waits) = [], pace("jp"), pace("en")
    lost = sorted(set(range(jp[0], jp[-1])) - set(en)), sorted(set(range(jp[0], jp[-1])) - set(jp))
    print(f"original: {len(jp)} frames in {jp_long} vblanks, {len(lost[1])} dropped; English: {len(en)} in {en_long}, "
          f"{len(lost[0])} dropped {lost[0][:40]}, longest wait {max(waits)}")
    if abs(en_long - jp_long) > 8 or len(lost[0]) - len(lost[1]) > MORE:
        bad.append("the English movie runs at another pace")
    film, data, cards, shown = movtext.decode("MOV036"), opening.build(), movtext.cards(), []
    for shot in sorted((OUT / "en").glob("m*.png")):
        f, im = int(shot.stem[1:]), Image.open(shot).convert("RGB")
        got = np.asarray(im).astype(int)
        # number f has just been read: on the screen is one of those read before it
        off = {n: float(np.abs(opening.joined(opening.draw(data, n, opening.strips(film[n]))) - got).mean())
               for n in [e - 1 for e in en if e <= f][-3:]}
        n = min(off, key=off.get)
        if off[n] > OFF:
            bad.append(f"{shot.name}: {off[n]:.1f} levels off frame {n}")
        if any(int(r["first"]) <= n <= int(r["last"]) for r in cards):
            shown.append(im)
    for page in range(0, len(shown), 48):
        sheet = Image.new("RGB", (6 * 324, 8 * 244), (90, 0, 90))
        for k, im in enumerate(shown[page:page + 48]):
            sheet.paste(im, (k % 6 * 324, k // 6 * 244))
        sheet.save(OUT / f"sheet_{page // 48 + 1}.png")
    print(f"{len(shown)} shots with a card, work/qa/opening/sheet_*.png")
    if len(shown) < 12:
        bad.append("too few shots with a card")
    return bad


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--every", type=int, default=6)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    bad, began = [], time.time()
    if not args.check:
        with ThreadPoolExecutor(2) as pool:
            bad += [r for r in pool.map(lambda w: play(w, args.every), ("en", "jp")) if r]
    bad = bad or judge()
    print("\n".join(bad[:40]))
    print(f"{len(bad)} faults, {time.time() - began:.0f} s")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
