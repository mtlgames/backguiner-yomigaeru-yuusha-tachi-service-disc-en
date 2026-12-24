"""Human QA: the user plays the English disc and presses Page Down on each problem (skill, references/human-qa.md).

    python -X utf8 tools/debug/humanqa.py             the session tab in Orca, http://127.0.0.1:8787/ (run it in the background)
    python -X utf8 tools/debug/humanqa.py --prepare   only write its files; needed after each build, for the text ids

Writes build/strings.tsv (string id, number: cover.py), build/strings.lua (where the build has each script line: they
move when the English is longer) and work/saves_en/human.mcd: saves 1-9 load the start of that chapter, 10 and 11 are
battles, the last four places are free. Every session starts from a fresh copy of that card.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "tools"))
sys.path.append(str(Path(__file__).resolve().parent))
import disc  # noqa: E402
import extract  # noqa: E402
import gametext  # noqa: E402
import insert  # noqa: E402
import tak  # noqa: E402
from cover import number  # noqa: E402
from save import BLOCK, NAME, Save  # noqa: E402
from skill import SCRIPTS  # noqa: E402
from view import entries  # noqa: E402

SAVES, BUILD = ROOT / "work/saves_en", ROOT / "build"
CARD, STRINGS, CUE = SAVES / "human.mcd", BUILD / "strings.tsv", BUILD / "backguiner_service_en.cue"
PLACES = [*(f"chapter_{n}" for n in range(1, 10)), "base_battle", "battle_turn7"]


def moved(script: dict) -> dict[int, int]:
    """Each script string as the build has it (script << 16 | offset of its text) -> its number in cover.py."""
    speakers = {row["jp"]: number(sid) for sid, row in script.items() if sid.startswith("spk:")}
    build, original = (entries(root / "DATA/TALK.BPE") for root in (ROOT / "work/build/en", disc.tree()))
    out = {}
    for n, (data, old) in enumerate(zip(build, original, strict=True), 1):
        if not data:
            continue
        for ins, was in insert.paired(n, data, old):
            if was is None or ins.op not in (*tak.TEXT_OPS, 0x59):
                continue
            text = ins.args[-1][1]
            at = ins.off + ins.length - len(text)
            if data[at:at + len(text)] != text:
                raise ValueError(f"{n:03d}:{ins.off:04x}: its text is not its last argument")
            to = speakers.get(gametext.decode(was.args[-1][1][:-1])) if ins.op == 0x59 else n << 16 | was.off
            if to is not None:
                out[n << 16 | at] = to
    return out


def write_card() -> None:
    card = bytearray(Save(SAVES / f"{PLACES[0]}.mcd").card)
    for k, name in enumerate(PLACES, 1):
        save = Save(SAVES / f"{name}.mcd")
        at = save.at // BLOCK * 128
        frame = save.card[at:at + 128]
        digits = 10 + len(NAME + b"BG")
        frame[digits:digits + 2] = f"{k - 1:02d}".encode()
        frame[127] = 0
        for v in frame[:127]:
            frame[127] ^= v
        card[128 * k:128 * (k + 1)] = frame
        card[BLOCK * k:BLOCK * (k + 1)] = save.block(0, BLOCK)
    CARD.write_bytes(card)


def main() -> int:
    script = extract.load()
    rows = [f"{sid}\t{number(sid):X}\n" for sid, row in script.items() if row["en"]]
    STRINGS.write_text("".join(rows), encoding="ascii", newline="\n")
    lines = [f"[{at}]={to},\n" for at, to in moved(script).items()]
    (BUILD / "strings.lua").write_text("return {\n" + "".join(lines) + "}\n", encoding="ascii", newline="\n")
    write_card()
    print(f"{len(rows)} strings, {len(lines)} places in scripts; {len(PLACES)} saves on {CARD}", flush=True)
    if "--prepare" in sys.argv[1:]:
        return 0
    play = [f"--strings={STRINGS}", f"--sav={CARD}", f"--hook={ROOT / 'tools/debug/humantext.lua'}"]
    return subprocess.run([sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "humanqa.py"), "serve", "--orca", "--rom", str(CUE),
                           "--strings", str(STRINGS), *(f"--play-arg={p}" for p in play)], cwd=ROOT).returncode


if __name__ == "__main__":
    sys.exit(main())
