"""Phase 6 check: the whole script passes batches.py lint, every story chapter has a current verdict, the redraws exist.

    python -X utf8 tools/phase6.py      exit 0 only if all three hold; short or fast subtitles are only a warning

The chapters are cut again from script/ and docs/synopsis.md first, so a verdict on older text no longer counts.
"""
import hashlib
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import movtext  # noqa: E402
import redraw  # noqa: E402
import voices  # noqa: E402
from skill import SKILL  # noqa: E402

STORY = "work/qa/story"
SURVEY = ROOT / "docs/re/graphics.md"


def run(*args: str) -> bool:
    print("$", " ".join(Path(a).name if a.endswith(".py") else a for a in args), flush=True)
    return subprocess.run([sys.executable, "-X", "utf8", *args], cwd=ROOT, stdin=subprocess.DEVNULL).returncode == 0


def stale() -> list[str]:
    """Chapters whose text differs from the one in the manifest."""
    rows = [r.split("\t") for r in (ROOT / STORY / "manifest.tsv").read_text(encoding="utf-8").splitlines() if r]
    known = {Path(r[1]).name: r[2] for r in rows if len(r) > 2}
    return [p.name for p in sorted((ROOT / STORY / "chapters").glob("*.txt"))
            if known.get(p.name) != hashlib.sha1(p.read_bytes()).hexdigest()]


def survey() -> list[str]:
    """Rows of the graphics survey that name neither a redraw nor the reason to keep the Japanese (last column)."""
    rows = [r for r in SURVEY.read_text(encoding="utf-8").splitlines() if re.match(r"\| G\d", r)]
    return [r.split("|")[1].strip() for r in rows if not re.search(r"\| (drawn|composed|kept): [^|]+\|$", r)] if rows else ["survey"]


def pictures() -> list[str]:
    """Redraws that are missing, older than tools/redraw.py or no different from the disc's picture."""
    bad = [name for name, im in redraw.drawn().items()
           if not (p := redraw.OUT / f"{name}.png").exists() or Image.open(p).tobytes() != im.tobytes()]
    for name, draw in redraw.COMPOSED.items():
        archive, _, entry = name.rpartition("_")
        before = redraw.original(("EV_ACT1/" if archive.startswith("EV") else "DATA/") + archive, int(entry))
        if draw().tobytes() == before.tobytes():
            bad.append(name)
    return bad


def cards() -> list[str]:
    """Movie cards whose lettering or strokes to fill are missing or older than movies/cards.tsv and tools/movtext.py (cards()
    checks the frame numbers), and the logo card if Japanese shows past the strokes and the English, or if a frame of its
    fades still has the Japanese or a torn picture (filling there tore 590 to 6700 pixels; now it is 21 at most)."""
    bad, film = [], movtext.decode("MOV036")
    for r in movtext.cards():
        ink, jp = movtext.path(r), movtext.path(r, "_jp")
        if not ink.exists() or not jp.exists() or Image.open(ink).tobytes() != movtext.picture(r).tobytes():
            bad.append(r["id"])
            continue
        hidden = np.asarray(Image.open(jp).convert("L")) > 0
        if (hidden != movtext.strokes(r, film)).any():
            bad.append(f"{r['id']} (_jp)")
        if r["layout"] != "logo":
            continue
        if n := movtext.left(r, film, hidden):
            bad.append(f"{r['id']} ({n} pixels of the Japanese left)")
        if frames := [str(n) for n, japanese, torn in movtext.fades(r, film, hidden) if abs(japanese) > 0.06 or torn > 100]:
            bad.append(f"{r['id']} (picture torn or Japanese left in the fades: frames {' '.join(frames)})")
    return bad


def speech() -> tuple[list[str], list[str]]:
    """(voice clips of the digest and the introductions without a subtitle, or with one past their end; subtitles under
    1 s on the screen or over 17 characters a second)."""
    ends, quick = {}, []
    for r in movtext.table("subs.tsv"):
        seconds = round(float(r["end"]) - float(r["start"]), 1)
        ends[r["id"].split(":")[0]] = float(r["end"])
        if seconds < 1 or len(r["en"].replace("[n]", " ")) / seconds > 17:
            quick.append(r["id"])
    clips = {f"CV{xa:03d}_{ch:02d}": end for entry in (voices.DIGEST, voices.INTROS) for xa, ch, _s, end in voices.played(entry)}
    del clips["CV033_13"]  # the plane takes off: no words (the prequel's MOV014)
    return [c for c, end in clips.items() if not 0 < ends.get(c, 0) <= end + 0.5], quick


def main() -> int:
    silent, quick = speech()
    if quick:
        print(f"warning: {len(quick)} subtitles are short or fast: {', '.join(quick)}")
    ok = run("tools/batches.py", "lint") & run("tools/batches.py", "chapters")
    ok &= run(str(Path(SKILL) / "scripts/qa_gate.py"), "check", f"{STORY}/manifest.tsv", f"{STORY}/verdicts")
    for what, names in (("survey rows without a redraw", survey()), ("graphics missing or old", pictures() + cards()),
                        ("clips without subtitles", silent), ("chapters changed since their verdict", stale())):
        if names:
            ok = False
            print(f"{what}: {', '.join(names)}")
    print("phase 6 ok" if ok else "phase 6 NOT ok")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
