"""movies/subs.tsv: the digest's subtitles, taken over from the finished prequel, and our own of the introductions.

    python -X utf8 tools/digestsubs.py PREQUEL_REPO      rewrites the CV033/CV034 rows, keeps every other row

The clips are the sound of the prequel's movies (docs/re/voices.md), so its subtitle times hold; ids become CLIP:NN.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import voices  # noqa: E402

SUBS = ROOT / "movies/subs.tsv"
HEAD = ["id", "box", "speaker", "en", "jp", "start", "end"]
SPLIT = 160.73  # CV033/3 is MOV003 from here on
CLIPS = {"CV033_00": 1, "CV033_01": 2, "CV033_02": 3, "CV033_03": 3} | {f"CV033_{n:02d}": n + 1 for n in range(4, 16)} | {
    f"CV034_{n:02d}": n + 17 for n in range(13)}


def rows(path: Path) -> list[list[str]]:
    return [r.split("\t") for r in path.read_text(encoding="utf-8").splitlines()[1:]]


def main() -> int:
    theirs, out = rows(Path(sys.argv[1]) / "movies/subs.tsv"), []
    length = {f"CV{xa:03d}_{ch:02d}": end for xa, ch, _s, end in voices.played(voices.DIGEST)}
    used = 0
    for clip, movie in CLIPS.items():
        n = 0
        for r in theirs:
            start, end = float(r[5]), float(r[6])
            if not r[0].startswith(f"MOV{movie:03d}:") or movie == 3 and (start >= SPLIT) != (clip == "CV033_03"):
                continue
            n, used = n + 1, used + 1
            shift = SPLIT if clip == "CV033_03" else 0
            if end - shift > length[clip] + 0.3:
                print(f"{r[0]} ends at {end - shift:.1f} s, {clip} at {length[clip]:.1f} s")
            out.append([f"{clip}:{n:02d}", *r[1:5], f"{start - shift:.1f}", f"{min(end - shift, length[clip]):.1f}"])
    ours = [r for r in rows(SUBS) if r[0][:5] not in ("CV033", "CV034")] if SUBS.exists() else []
    SUBS.write_text("".join("\t".join(r) + "\n" for r in [HEAD, *out, *ours]), encoding="utf-8", newline="\n")
    print(f"{used} of the prequel's {len(theirs)} lines, {len(ours)} of ours")
    return 0


if __name__ == "__main__":
    sys.exit(main())
