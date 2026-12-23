"""Build the English disc: build/backguiner_service_en.bin and .cue.

    python -X utf8 build.py

Checks the dump against rom.sha1 first. files() collects every changed file; while it returns nothing, the build is
the identity build and its image equals the dump.
"""
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.append(str(ROOT / "tools"))

import check_rom  # noqa: E402
import disc  # noqa: E402


def files() -> dict[str, bytes]:
    """{path on the disc: new bytes}. Phases 5-7 add the script, the executable and the graphics here."""
    return {}


def main() -> int:
    check_rom.check()
    image = ROOT / "build/backguiner_service_en.bin"
    disc.pack(files(), image)
    print(f"{image.relative_to(ROOT).as_posix()}  sha1 {check_rom.sha1(image)}  {time.strftime('%Y-%m-%d %H:%M:%S')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
