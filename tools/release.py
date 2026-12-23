"""Build, gate and package one release: release/BackGuiner_Service_EN_vX.Y.zip (the patch and the README). Never publishes.

    python -X utf8 tools/release.py --version 1.0 [--force] [--gates-only]

1. build.py. It keeps the image's time when the disc comes out the same, so the QA tour stays current.
2. The gates, side by side; every one must hold:
     tests     tools/check.py: tests, lint, nothing changed on the disc outside the listed files
     phase8    tools/phase8.py: QA tour newer than the build, verdicts, docs/polish.md ticked, story pass, every string drawn and
               nothing in the game's Japanese font, subtitles, opening, centring, the disc boots
     boxes     tools/fit.py: every English string fits its measured box
     manifests qa_gate.py check on every work/qa/**/manifest.tsv, also ones phase8 doesn't know
     bugs      docs/bugs.md: every playtest report fixed or ruled on
     readme    README.md and docs/release_readme.txt have no template placeholder left
   There is no "debug tool off" gate: the debug tool is Lua that changes RAM in the emulator (docs/re/debug.md), nothing of it
   is in the build, and the tests prove that the EXE differs from the original only at the engine's own hooks and strings.
3. xdelta patch, applied again to the clean dump and compared with the build, and patchaudit.py (no original data in the patch).
4. The zip: patch and docs/release_readme.txt as README.txt, with {VERSION}, {BASE} and {PATCHED} filled in.
The prequel's release.py for one disc.
"""
import argparse
import filecmp
import re
import subprocess
import sys
import tempfile
import time
import zipfile
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import check_rom  # noqa: E402
from skill import SCRIPTS  # noqa: E402

PY = [sys.executable, "-X", "utf8"]
GAME = "BackGuiner_Service_EN"
README = ROOT / "docs/release_readme.txt"
ORIGINAL = ROOT / "rom/BackGuiner - Yomigaeru Yuusha-tachi - Service Disc (Japan).bin"
BUILT = ROOT / "build/backguiner_service_en.bin"
OUT = ROOT / "release"
MAX_CARRY_MB = 16  # what a patch may carry of its own; raising it needs a ruling in docs/decisions.md


def command(*args: str) -> str:
    """Runs a repo or skill script; "" if it passed, else the end of its output."""
    r = subprocess.run([*PY, *args], cwd=ROOT, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    return "" if r.returncode == 0 else f"exit {r.returncode}\n" + "\n".join((r.stdout + r.stderr).strip().splitlines()[-30:])


def manifests() -> str:
    found = sorted((ROOT / "work/qa").rglob("manifest.tsv"))
    if not found:
        return "no work/qa/**/manifest.tsv: run the QA tour first (docs/re/debug.md)"
    bad = [str(m.relative_to(ROOT)) for m in found
           if command(str(Path(SCRIPTS) / "qa_gate.py"), "check", str(m), str(m.parent / "verdicts"))]
    return bad and "qa_gate.py check fails on " + ", ".join(bad) or ""


def bugs() -> str:
    path = ROOT / "docs/bugs.md"
    if not path.is_file():
        return "no docs/bugs.md: the release candidate was not playtested"
    open_ = re.findall(r"(?m)^\s*[-*]\s*\[ \].*$", path.read_text(encoding="utf-8"))
    return open_ and f"{len(open_)} open in docs/bugs.md, first: {open_[0].strip()}" or ""


def readme() -> str:
    for path in (ROOT / "README.md", README):
        if not path.is_file():
            return f"no {path.name}"
        left = re.findall(r"<[A-Za-z][^<>\n]*>", path.read_text(encoding="utf-8"))
        if left:
            return f"{path.name} still has template placeholders: {' '.join(left[:8])}"
    return ""


def gates() -> bool:
    jobs = {
        "tests": lambda: command("tools/check.py"),
        "phase8": lambda: command("tools/phase8.py"),
        "boxes": lambda: command("tools/fit.py"),
        "manifests": manifests,
        "bugs": bugs,
        "readme": readme,
    }

    def timed(job):
        start = time.time()
        return job(), time.time() - start

    passed = True
    with ThreadPoolExecutor(len(jobs)) as pool:
        for name, (error, secs) in zip(jobs, pool.map(timed, jobs.values())):
            passed &= not error
            print(f"{'FAIL' if error else 'ok  '} {name} ({secs:.0f}s){': ' + error if error else ''}", flush=True)
    return passed


def sums(path: Path) -> str:
    crc = 0
    with open(path, "rb") as f:
        while chunk := f.read(1 << 24):
            crc = zlib.crc32(chunk, crc)
    return f"  {path.name}\n    {path.stat().st_size:,} bytes, CRC32 {crc:08X}\n    SHA-1 {check_rom.sha1(path)}"


def make_patch(patch: Path) -> str:
    """Makes the patch, applies it to the clean dump, compares, audits. "" if all is well."""
    found = sorted((ROOT / "tools/xdelta3").glob("xdelta3*"))
    if not found:
        return "no tools/xdelta3: run the skill's fetch_emu.py xdelta3"
    exe = str(found[0])
    # -B: by default xdelta only finds what moved less than 64 MB. -C: the skill's search (8,1,4,65536,8192,1024,1024) takes
    # 6.4 GB of memory on a disc of this size; these settings take about 1.5 GB and seconds (prequel's D31).
    size = str(ORIGINAL.stat().st_size)
    if subprocess.run([exe, "-f", "-e", "-9", "-B", size, "-C", "16,16,4,64,16,64,64", "-s", str(ORIGINAL), str(BUILT),
                       str(patch)], cwd=ROOT).returncode:
        return "xdelta3 could not make the patch"
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        out = Path(tmp) / "out.bin"
        if subprocess.run([exe, "-f", "-d", "-B", size, "-s", str(ORIGINAL), str(patch), str(out)], cwd=ROOT).returncode:
            return "applying the patch failed"
        if not filecmp.cmp(out, BUILT, shallow=False):
            return "the patch applied to the clean dump does not give the build"
    return command(str(Path(SCRIPTS) / "patchaudit.py"), str(ORIGINAL), str(patch), "--built", str(BUILT), "--max-carry",
                   str(MAX_CARRY_MB), "--xdelta", exe)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", required=True, help="X.Y, used in the file names")
    ap.add_argument("--force", action="store_true", help="overwrite this version's files")
    ap.add_argument("--gates-only", action="store_true", help="build and gates, no patch")
    args = ap.parse_args()
    if not re.fullmatch(r"\d+\.\d+(\.\d+)?", args.version):
        ap.error("--version: X.Y")
    stem = f"{GAME}_v{args.version}"
    if (there := sorted(p.name for p in OUT.glob(f"{stem}.*"))) and not args.force and not args.gates_only:
        sys.exit(f"{', '.join(there)} already there: pick a new --version, or --force to overwrite")

    start = time.time()
    if error := command("build.py"):
        sys.exit(f"release stopped at build: {error}")
    gated = check_rom.sha1(BUILT)
    print(f"ok   build ({time.time() - start:.0f}s) sha1 {gated}", flush=True)
    if not gates():
        sys.exit("release stopped: a gate failed")
    if args.gates_only:
        print("gates ok; no patch made")
        return 0

    start = time.time()
    OUT.mkdir(exist_ok=True)
    patch = OUT / f"{stem}.xdelta"
    if error := make_patch(patch):
        sys.exit(f"release stopped at the patch: {error}")
    print(f"ok   {patch.name}: {patch.stat().st_size:,} bytes, applied again, compared, audited ({time.time() - start:.0f}s)", flush=True)

    with ThreadPoolExecutor(2) as pool:
        base, patched = pool.map(sums, [ORIGINAL, BUILT])
    if gated not in patched:
        sys.exit("release stopped at zip: the build changed after the gates")
    text = README.read_text(encoding="utf-8").replace("{VERSION}", args.version).replace("{BASE}", base).replace("{PATCHED}", patched)
    if left := re.findall(r"\{[A-Z][A-Z0-9_]*\}", text):
        sys.exit(f"release stopped at zip: {README.name} has {' '.join(left)}")
    target = OUT / f"{stem}.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(patch, patch.name)
        z.writestr("README.txt", text.replace("\n", "\r\n").encode("utf-8-sig"))
    with zipfile.ZipFile(target) as z:
        if z.testzip() or len(z.namelist()) != 2:
            sys.exit("release stopped at zip: it does not read back")
    print(f"release ok: {target.relative_to(ROOT).as_posix()}, {target.stat().st_size:,} bytes: {patch.name}, README.txt")
    return 0


if __name__ == "__main__":
    sys.exit(main())
