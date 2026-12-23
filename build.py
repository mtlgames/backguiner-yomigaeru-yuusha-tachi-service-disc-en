"""Build the English disc: build/backguiner_service_en.bin and .cue.

    python -X utf8 build.py [--marker] [--qa ID=text ...]

    --marker   every line shows its own id instead (tools/marker.py): build/backguiner_service_marker
    --qa       one line replaced for a test, over script/ or the markers: build/backguiner_service_qa

Checks the dump against rom.sha1 first. files() collects every changed file; an image packed with none equals the dump
(tests/test_identity_disc.py). Changed files are kept in work/build/<name>/ too, for tools/debug/view.py ("EXE" is the executable).
"""
import argparse
import os
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.append(str(ROOT / "tools"))

import check_rom  # noqa: E402
import disc  # noqa: E402
import extract  # noqa: E402
import insert  # noqa: E402
import opening  # noqa: E402
import pictures  # noqa: E402


def files(marker: bool = False, qa: dict[str, str] | None = None) -> dict[str, bytes]:
    """{path on the disc: new bytes}"""
    if marker:
        import marker as marker_text
        return insert.files(marker_text.texts() | (qa or {}))
    texts = {name: row["en"] for name, row in extract.load().items() if row["en"]}
    return insert.files(texts | (qa or {})) | pictures.files() | {opening.PATH: opening.build()}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--marker", action="store_true")
    ap.add_argument("--qa", action="append", default=[], metavar="ID=TEXT")
    args = ap.parse_args()
    check_rom.check()
    name = "qa" if args.qa else "marker" if args.marker else "en"
    changed = files(args.marker, dict(q.split("=", 1) for q in args.qa))
    kept = ROOT / "work/build" / name
    shutil.rmtree(kept, ignore_errors=True)
    for path, data in changed.items():
        at = kept / ("EXE" if path == disc.EXE else path)
        at.parent.mkdir(parents=True, exist_ok=True)
        at.write_bytes(data)
    image = ROOT / f"build/backguiner_service_{name}.bin"
    before = (check_rom.sha1(image), image.stat()) if image.is_file() else None
    disc.pack(changed, image)
    if before and before[0] == check_rom.sha1(image):  # the same disc: shots made of it stay valid (tools/phase8.py goes by time)
        os.utime(image, ns=(before[1].st_atime_ns, before[1].st_mtime_ns))
    print(f"{image.relative_to(ROOT).as_posix()}  sha1 {check_rom.sha1(image)}  {time.strftime('%Y-%m-%d %H:%M:%S')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
