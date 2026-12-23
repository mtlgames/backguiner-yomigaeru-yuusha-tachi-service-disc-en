"""Does the opening movie start at once, whatever the size of its card file? The time the read ends decides if the drive is ready.

    python -X utf8 tools/debug/moviestart.py        after build.py; about 1 min, exit 1 if a start took a second try

Builds the disc again with ZMOV/CARDS.BIN made longer by some sectors, and without it, boots each and notes when frame 1 comes.
"""
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path += [str(ROOT), str(ROOT / "tools")]
import build  # noqa: E402
import disc  # noqa: E402
import opening  # noqa: E402
from skill import SKILL  # noqa: E402

PADS = (None, 0, 1, 2, 3, 4)  # sectors; None = no such file
LATEST = 1290  # vblank of frame 1; a second try comes 180 later. The original starts at 1069
LOG = """local mem, done = PCSX.getMemPtr(), false
L.on_frame(function(n)
  if not done and n > 1000 and mem[0x6CC6C] == 1 and mem[0x6CC6D] == 0 then done = true; L.log("START " .. n) end
end)
"""


def start(pad: int | None, folder: Path, files: dict[str, bytes]) -> int:
    """Packs and boots one disc; the vblank the movie starts at, 0 = not at all."""
    changed, out = dict(files), folder / f"out_{pad}"
    card = changed.pop(opening.PATH)
    if pad is not None:
        changed[opening.PATH] = card + bytes(0x800 * pad)
    disc.pack(changed, folder / f"{pad}.bin")
    r = subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/emu.py"), str(folder / f"{pad}.cue"), "--out", str(out),
                        "--script", str(folder / "log.lua"), "--frames", "1700"], cwd=ROOT, capture_output=True, stdin=subprocess.DEVNULL)
    found = re.search(r"START (\d+)", (out / "log.txt").read_text(encoding="utf-8", errors="replace")) if r.returncode == 0 else None
    return int(found[1]) if found else 0


def main() -> int:
    files = build.files()
    with tempfile.TemporaryDirectory(prefix="start_", dir=ROOT / "work") as tmp:
        folder = Path(tmp)
        (folder / "log.lua").write_text(LOG, encoding="utf-8")
        with ThreadPoolExecutor(3) as pool:
            starts = list(pool.map(lambda pad: start(pad, folder, files), PADS))
    print("sectors added (None: no file) and the vblank of frame 1:", dict(zip(PADS, starts)))
    bad = [pad for pad, n in zip(PADS, starts) if not 0 < n <= LATEST]
    print(f"late or never: {bad}" if bad else "ok")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
