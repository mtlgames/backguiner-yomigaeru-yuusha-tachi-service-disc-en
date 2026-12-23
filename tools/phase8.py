"""Phase 8 check: QA of the English disc in the emulator. The parts run side by side; exit 0 only if all hold.

    python -X utf8 tools/phase8.py [--no-smoke]

- tour: a shot of every scene, edited save, string, subtitle and stress save, the opening and the publisher card, all newer
  than the disc in build/
- verdicts: qa_gate.py check, a current ok or fixed for every review sheet (tools/debug/qasheets.py) on this build
- coverage: tools/debug/cover.py, every translated string drawn and nothing in the Japanese font
- subtitles, opening: speechtour.py and opentour.py --check, their last tours judged again
- centred: the skill's inkbox.py on the menus, page boxes and cards that the original centres (CENTRED)
- pictures: every row of the graphics survey that is redrawn has a scene in SHOWN, whose shot the reviewers saw
- story: tools/phase6.py, every chapter read again since its last change
- smoke: the disc boots
How to make the tour again after a change: docs/re/debug.md, QA tour.
"""
import argparse
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path += [str(ROOT / "tools"), str(ROOT / "tools/debug")]
import speechtour  # noqa: E402
import stress  # noqa: E402
from skill import SCRIPTS  # noqa: E402

BUILT = ROOT / "build/backguiner_service_en.bin"
STATES = ROOT / "work/states/en"
PY = [sys.executable, "-X", "utf8"]
WHITE = ["--ink", "248,248,248", "--diff", "40"]
CARD = (["0,60,320,24", "0,100,320,80"], ["--ink", "255,255,255", "--diff", "20"])
# {scene: (rectangles x,y,w,h inside the window, one per centred line; options)}
CENTRED = {
    "system": ([f"40,{y},72,14" for y in (89, 105, 121, 137, 153)], WHITE),  # not the lit line: its letters are yellow
    "config": ([f"70,{y},76,14" for y in (73, 89, 105, 121, 137)], WHITE),
    "options": ([f"124,{y},72,14" for y in (177, 193)], WHITE),
    "events": (["238,20,70,24"], WHITE),
    "songs": (["238,20,70,24"], WHITE),
    "intros": (["238,20,70,24"], WHITE),
    "title": (["58,170,200,30"], WHITE),  # the original's middle is 158 as well
    **{f"stage{n}": CARD for n in range(1, 10)},
    **{f"wall2_{n}": CARD for n in range(9, 18)},
}
# {row of docs/re/graphics.md: scenes that show it}; the opening's cards (G26, G27) are opentour.py's
SHOWN = {
    **{f"G{n}": [f"stage{n}"] for n in range(1, 10)},
    **{f"G{n}": [f"wall2_{n - 1}"] for n in range(10, 19)},
    "G19": [f"wall2_{n}" for n in range(18, 27)], "G20": ["wall2_27", "wall2_28"],
    "G21": ["wall1_89", "title"], "G22": ["wall1_94"], "G23": ["wall1_95", "title"], "G24": [], "G25": ["wall3_59", "upgrade_0b"],
    "G26": [], "G27": [], "G37": ["digest_0e"],
}


def scenes() -> list[str]:
    lines = (ROOT / "tools/debug/scenes.tsv").read_text(encoding="utf-8").splitlines()
    return [ln.split("\t")[0] for ln in lines if ln and not ln.startswith("#")]


def tour() -> tuple[bool, str]:
    built, shots = BUILT.stat().st_mtime, [STATES / f"{s}.png" for s in scenes()]
    shots += [STATES / f"_sav/chapter_{n}/final.png" for n in range(1, 10)]
    shots.append(ROOT / "work/states/en_battle/_sav/battle_turn7/final.png")
    shots += [ROOT / "work/qa/speech" / s / "final.png" for s in speechtour.SCENES]
    shots += [ROOT / "work/qa/stress/en" / c / f"{k:02d}_{s}.png" for c, (_e, steps) in stress.CASES.items()
              for k, s in enumerate((s for s in steps if isinstance(s, str)), 1)]
    shots += [ROOT / "work/qa/boot/en/f000840.png", ROOT / "work/qa/view_en/strings.tsv", ROOT / "work/qa/opening/en/log.txt"]
    bad = [p.relative_to(ROOT).as_posix() for p in shots if not p.is_file() or p.stat().st_mtime < built]
    return not bad, f"{len(shots)} shots" + (f", {len(bad)} missing or older than the build: {' '.join(bad[:8])}" if bad else "")


def command(*args: str) -> tuple[bool, str]:
    r = subprocess.run([*PY, *args], cwd=ROOT, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    return r.returncode == 0, "\n".join((r.stdout + r.stderr).strip().splitlines()[-1 if r.returncode == 0 else -25:])


def centred() -> tuple[bool, str]:
    def one(item):
        scene, (rects, options) = item
        ok, text = command(str(Path(SCRIPTS) / "inkbox.py"), f"work/states/en/{scene}.png", *rects, "--tol", "4", *options)
        return ok, f"{scene}: {text}"
    with ThreadPoolExecutor(4) as pool:
        got = list(pool.map(one, CENTRED.items()))
    return all(ok for ok, _t in got), "\n".join(t for ok, t in got if not ok) or f"{len(got)} shots"


def pictures() -> tuple[bool, str]:
    """The survey's rows with English drawn or composed against SHOWN."""
    rows, known = set(), set(scenes())
    for line in (ROOT / "docs/re/graphics.md").read_text(encoding="utf-8").splitlines():
        if (m := re.match(r"\| G(\d+)(?:-G(\d+))? \|", line)) and re.search(r"\| (drawn|composed):", line):
            rows |= {f"G{n}" for n in range(int(m[1]), int(m[2] or m[1]) + 1)}
    bad = [f"{r}: no scene in SHOWN" for r in sorted(rows - set(SHOWN))] + [f"{r}: not in the survey" for r in sorted(set(SHOWN) - rows)]
    bad += [f"{r}: scene {s} is not in scenes.tsv" for r, names in SHOWN.items() for s in names if s not in known]
    return not bad, "\n".join(bad) or f"{len(rows)} rows, each with its shot"


def smoke() -> tuple[bool, str]:
    return command(str(Path(SCRIPTS) / "emu.py"), "build/backguiner_service_en.cue", "--out", "work/qa/smoke",
                   "--route", "tools/routes/boot.txt", "--smoke")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--no-smoke", action="store_true")
    args = ap.parse_args()
    gate = str(Path(SCRIPTS) / "qa_gate.py")
    jobs = {
        "tour": tour,
        "verdicts": lambda: command(gate, "check", "work/qa/manifest.tsv", "work/qa/verdicts", "--polish", "docs/polish.md"),
        "coverage": lambda: command("tools/debug/cover.py"),
        "subtitles": lambda: command("tools/debug/speechtour.py", "--check"),
        "opening": lambda: command("tools/debug/opentour.py", "--check"),
        "centred": centred,
        "pictures": pictures,
        "story": lambda: command("tools/phase6.py"),
    }
    if not args.no_smoke:
        jobs["smoke"] = smoke

    def timed(job):
        start = time.time()
        return *job(), time.time() - start

    passed = True
    with ThreadPoolExecutor(len(jobs)) as pool:
        for name, (ok, text, secs) in zip(jobs, pool.map(timed, jobs.values())):
            passed &= ok
            print(f"{'ok  ' if ok else 'FAIL'} {name} ({secs:.0f}s): {text}", flush=True)
    print("phase 8 ok" if passed else "phase 8 NOT ok")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
