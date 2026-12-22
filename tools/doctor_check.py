"""Phase 0 check: the skill's doctor with --guard and a smoke boot of the original disc.

`python -X utf8 tools/doctor_check.py`: no "$(...)" in the command itself, so a harness without a POSIX shell can
run it too. The boot follows tools/routes/boot.txt and must end on a drawn screen (the title menu). Exit 1 on a FAIL.
"""
import subprocess
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))
from disc import cue
from skill import SCRIPTS

REPO = Path(__file__).resolve().parents[1]

if __name__ == "__main__":
    image = cue()
    if image is None:
        sys.exit("the dump in rom/ is missing (see AGENTS.md)")
    smoke = [sys.executable, "-X", "utf8", (Path(SCRIPTS) / "emu.py").as_posix(), image.relative_to(REPO).as_posix(),
             "--out", "work/qa/smoke_jp", "--route", "tools/routes/boot.txt", "--smoke"]
    sys.exit(subprocess.run([sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "doctor.py"), str(REPO), "--guard",
                             "--smoke", " ".join(f'"{a}"' for a in smoke)], cwd=REPO).returncode)
