"""Phase 7 check: the English disc is built from what the repo has, and nothing on it changed that shouldn't.

    python -X utf8 tools/phase7.py      exit 0 only if all of this holds; about 1 min

- tools/check.py: every test (tests/test_build.py: writes in the executable by address with romdiff.py, scripts by instruction,
  archives by entry), batches.py lint (control codes among it), fit.py --text
- build.py makes the disc; unpacked again, its files are the original's but for those build.files() names, and these are
  what the build made
- docs/polish.md is ticked
"""
import re
import subprocess
import sys
import tempfile
from importlib.util import find_spec
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path += [str(ROOT), str(ROOT / "tools")]
import build  # noqa: E402
import disc  # noqa: E402


def run(*args: str) -> bool:
    print("$", *args, flush=True)
    return subprocess.run([sys.executable, "-X", "utf8", *args], cwd=ROOT, stdin=subprocess.DEVNULL).returncode == 0


def files(folder: Path) -> dict[str, Path]:
    return {p.relative_to(folder).as_posix(): p for p in folder.rglob("*") if p.is_file()}


def faults(image: Path, made: dict[str, bytes]) -> list[str]:
    """What is wrong with the files of the built image."""
    old, bad = files(disc.tree()), []
    with tempfile.TemporaryDirectory(prefix="phase7_", dir=ROOT / "work") as tmp:
        r = subprocess.run([str(disc.tool("dumpsxiso")), "-x", f"{tmp}/tree", "-s", f"{tmp}/layout.xml", str(image)], cwd=ROOT,
                           capture_output=True, text=True, errors="replace")
        if r.returncode:
            return [f"dumpsxiso failed: {r.stdout[-300:]}{r.stderr[-300:]}"]
        new = files(Path(tmp) / "tree")
        bad += [f"{name}: not on the disc" for name in {*old, *made} - set(new)]
        bad += [f"{name}: should not be on the disc" for name in set(new) - {*old, *made}]
        for name in sorted(set(new) & {*old, *made}):
            data = new[name].read_bytes()
            want = made[name] if name in made else old[name].read_bytes()
            if data[:len(want)] != want or any(data[len(want):]):
                bad.append(f"{name}: " + ("not what the build made" if name in made else "changed"))
        print(f"{len(new)} files on the disc, {len(made)} of them ours: {', '.join(sorted(made))}")
    return bad


def main() -> int:
    bad = [] if run("tools/check.py") else ["tools/check.py failed"]
    if find_spec("unicorn") is None:
        bad.append("no unicorn (pip install unicorn): the tests that run the engine's code were skipped")
    if run("build.py"):
        bad += faults(ROOT / "build/backguiner_service_en.bin", build.files())
    else:
        bad.append("build.py failed")
    bad += [f"docs/polish.md is not ticked: {line.strip()}" for line in
            re.findall(r"^\s*- \[ \].*", (ROOT / "docs/polish.md").read_text(encoding="utf-8"), re.M)]
    print("\n".join(bad))
    print("phase 7 FAILED" if bad else "phase 7 ok")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
