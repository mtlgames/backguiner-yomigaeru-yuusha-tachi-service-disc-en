"""Unpack the original disc with dumpsxiso into work/disc/ (tree/ and layout.xml), once.

    python -X utf8 tools/disc.py
"""
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXE = "SLPS_014.48"


def cue() -> Path | None:
    return next((ROOT / "rom").glob("*.cue"), None)


def tool(name: str) -> Path:
    found = next((p for p in (ROOT / "tools" / "mkpsxiso").rglob(f"{name}*") if p.stem == name and p.is_file()), None)
    if found is None:
        raise FileNotFoundError(f"tools/mkpsxiso has no {name} (see AGENTS.md)")
    return found


def tree() -> Path:
    """work/disc/tree, unpacking it first when it isn't there. Paths in layout.xml stay relative."""
    out = ROOT / "work" / "disc"
    done = out / "layout.xml"
    if not done.is_file():
        image = cue()
        if image is None:
            raise FileNotFoundError("the dump in rom/ is missing (see AGENTS.md)")
        out.mkdir(parents=True, exist_ok=True)
        part = "work/disc/layout.part.xml"
        r = subprocess.run([str(tool("dumpsxiso")), "-x", "work/disc/tree", "-s", part, str(image)], cwd=ROOT,
                           capture_output=True, text=True, errors="replace")
        if r.returncode:
            raise RuntimeError(f"dumpsxiso failed:\n{r.stdout[-1500:]}{r.stderr[-500:]}")
        (ROOT / part).replace(done)
    return out / "tree"


if __name__ == "__main__":
    print(tree())
