"""Unpack the original disc with dumpsxiso into work/disc/ (tree/ and layout.xml), once; pack() rebuilds an image.

    python -X utf8 tools/disc.py
"""
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXE = "SLPS_014.48"
NEW = {"ZMOV/CARDS.BIN"}  # files the original disc doesn't have (tools/opening.py)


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


def pack(files: dict[str, bytes], image: Path) -> None:
    """Write image (.bin) and its .cue: the original disc with `files` ({"DATA/TALK.BPE": bytes}) replaced, those in NEW added.

    The unpacked tree is never touched: replaced files go to a temporary folder that the layout names one by one.
    """
    source = tree()
    image.parent.mkdir(parents=True, exist_ok=True)
    layout = ET.parse(source.parent / "layout.xml")
    root = layout.getroot().find("track/directory_tree")
    with tempfile.TemporaryDirectory(prefix="pack_", dir=ROOT / "work") as tmp:
        root.set("source", "../disc/tree")
        layout.getroot().find("track/license").set("file", "../disc/tree/license_data.dat")
        for n, (path, data) in enumerate(files.items()):
            *dirs, name = path.split("/")
            folder = root
            for d in dirs:
                folder = folder.find(f"dir[@name='{d}']") if folder is not None else None
            node = folder.find(f"file[@name='{name}']") if folder is not None else None
            if node is None and path in NEW:
                last = folder.findall("file")[-1]
                node = ET.Element("file", {"name": name, "type": "data", "date": last.get("date")})
                folder.insert(list(folder).index(last) + 1, node)
            if node is None:
                raise KeyError(f"the disc has no file {path}")
            new = Path(tmp) / f"{n:03d}.bin"
            new.write_bytes(data)
            node.set("source", new.as_posix())
        xml = Path(tmp) / "layout.xml"
        layout.write(xml, encoding="utf-8")
        r = subprocess.run([str(tool("mkpsxiso")), "-y", "-o", str(image), "-c", str(image.with_suffix(".cue")), str(xml)],
                           cwd=ROOT, capture_output=True, text=True, errors="replace")
        if r.returncode:
            raise RuntimeError(f"mkpsxiso failed:\n{r.stdout[-1500:]}{r.stderr[-500:]}")


if __name__ == "__main__":
    print(tree())
