"""One labelled contact sheet per movie, for the survey of Japanese lettering (docs/re/graphics.md).

    python -X utf8 tools/moviesheets.py [NAME ...]     work/mov/sheets/NAME_N.png, a frame every STEP seconds

A cell's time is its number (from 0, left to right, COLS a row) times STEP. Text on screen for less than STEP seconds can
fall between two cells: look at those moments with `movies.py --frames`. BTL.STR has 1000+ cells: name it to get it.
"""
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import movies  # noqa: E402

STEP, COLS, ROWS = 2, 10, 8
OUT = ROOT / "work/mov/sheets"
WORKERS = max(2, min(6, (os.cpu_count() or 4) // 2))


def sheet(name: str) -> str:
    source = movies.raw(name)
    for old in OUT.glob(f"{name}_*.png"):
        old.unlink()
    movies.ffmpeg("-threads", "2", "-f", "psxstr", "-i", str(source), "-an", "-vf",
                  f"fps=1/{STEP}:round=up,scale=192:144,tile={COLS}x{ROWS}:padding=2", str(OUT / f"{name}_%d.png"))
    return f"{name}: {len(list(OUT.glob(f'{name}_*.png')))} sheet(s)"


def main() -> int:
    names = sys.argv[1:] or [n for n in movies.sources() if n != "BTL"]
    if missing := set(names) - set(movies.sources()):
        print(f"no such movie: {sorted(missing)}")
        return 1
    OUT.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(WORKERS) as pool:
        for line in pool.map(sheet, names):
            print(line, flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
