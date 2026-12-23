"""Starts for the agent playtests: one play.py session per chapter on a frozen copy of the disc, its save loaded.

    python -X utf8 tools/debug/playstart.py [--round rc1] [--jobs 5] [1 2 ... 9 digest]

Copies build/backguiner_service_en to work/playtest/<round>/ (a later build doesn't disturb the playtesters), then makes the sessions
work/playtest/<round>/c<N>: cold boot with work/saves_en/chapter_<N>.mcd, title menu, load. The last step's shot must show the
chapter's first story picture or line. `digest`: no save, new game, third line. cheat.lua is on in every session.
Prints each session's last shot; a playtester goes on from there (docs/playtester-brief.md).
"""
import argparse
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "tools"))
from skill import SCRIPTS  # noqa: E402

NAME = "backguiner_service_en"
MENU = [["--wait", "1500"], ["start", "--wait", "500"], ["start", "--wait", "400"]]
LOAD = [["circle", "--wait", "500"], ["circle", "--wait", "300"], ["circle", "--wait", "900"]]
DIGEST = [["up", "--wait", "60"], ["circle", "--wait", "400"], ["down", "down", "--wait", "60"], ["circle", "--wait", "900"]]


def play(session: Path, *args: str) -> str:
    r = subprocess.run([sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "play.py"), str(session), *args], cwd=ROOT,
                       stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        raise RuntimeError(f"{session.name}: {' '.join(args)}: exit {r.returncode}\n{(r.stdout + r.stderr)[-1500:]}")
    return r.stdout.strip().splitlines()[-1]


def start(folder: Path, chapter: str) -> str:
    session = folder / f"c{chapter}"
    shutil.rmtree(session, ignore_errors=True)
    first = ["--rom", str(folder / f"{NAME}.cue"), "--script", "tools/debug/cheat.lua"]
    if chapter != "digest":
        first += ["--sav", str(ROOT / f"work/saves_en/chapter_{chapter}.mcd")]
    last = play(session, *first, *MENU[0])
    for step in MENU[1:] + (DIGEST if chapter == "digest" else LOAD):
        last = play(session, *step)
    return last


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("chapters", nargs="*", default=[*"123456789", "digest"])
    ap.add_argument("--round", default="rc1")
    ap.add_argument("--jobs", type=int, default=5)
    args = ap.parse_args()
    folder = ROOT / "work/playtest" / args.round
    folder.mkdir(parents=True, exist_ok=True)
    for ext in (".bin", ".cue"):
        source, copy = ROOT / f"build/{NAME}{ext}", folder / f"{NAME}{ext}"
        if not copy.is_file() or copy.stat().st_mtime < source.stat().st_mtime:
            shutil.copy2(source, copy)
    failed = False
    with ThreadPoolExecutor(args.jobs) as pool:
        for chapter, job in [(c, pool.submit(start, folder, c)) for c in args.chapters]:
            try:
                print(chapter, job.result(), flush=True)
            except RuntimeError as e:
                failed = True
                print(chapter, "FAILED", e, flush=True)
    return failed


if __name__ == "__main__":
    sys.exit(main())
