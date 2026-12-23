"""Take over the prequel's finished English (Kakusei-hen repo) for every string with the same Japanese.

    python -X utf8 tools/carry.py [--write] [--overwrite] [--from DIR]

Matched by the `jp` column, never by id. Where one Japanese text has several English ones there, the row whose box, speaker
and neighbours agree best wins; those rows are listed. Rows that already have other English are listed and kept, unless
--overwrite is given. Without --write nothing is changed.
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SISTER = ROOT.parent / "backguiner-yomigaeru-yuusha-tachi-kakusei-hen-guiner-tensei-en"


def load(path: Path) -> tuple[list[str], list[dict]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    head = lines[0].split("\t")
    rows = [dict(zip(head, line.split("\t"), strict=True)) for line in lines[1:]]
    return head, rows


def tables(script: Path):
    for path in sorted(script.rglob("*.tsv")):
        yield path, *load(path)


def around(rows: list[dict], n: int) -> list[str]:
    return [rows[i]["jp"] if 0 <= i < len(rows) else "" for i in (n - 3, n - 2, n - 1, n + 1, n + 2, n + 3)]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--overwrite", action="store_true")
    ap.add_argument("--from", dest="source", type=Path, default=SISTER)
    args = ap.parse_args()
    known: dict[str, list[tuple]] = {}
    for path, _, rows in tables(args.source / "script"):
        for n, r in enumerate(rows):
            if r["en"]:
                known.setdefault(r["jp"], []).append((r["en"], r.get("box", ""), r.get("speaker", ""), path.name, around(rows, n)))
    taken = same = kept = 0
    for path, head, rows in tables(ROOT / "script"):
        changed = False
        for n, r in enumerate(rows):
            if not (found := known.get(r["jp"])):
                continue
            near = around(rows, n)

            def score(f):
                return (sum(a == b != "" for a, b in zip(near, f[4])), f[1] == r.get("box", ""), f[2] == r.get("speaker", ""), f[3] == path.name)
            best = max(found, key=score)
            if len({f[0] for f in found}) > 1:
                print(f"several\t{r['id']}\t{r['jp']}\t{best[0]!r} of {sorted({f[0] for f in found})}")
            if r["en"] == best[0]:
                same += 1
            elif r["en"] and not args.overwrite:
                kept += 1
                print(f"kept\t{r['id']}\t{r['en']!r}, there {best[0]!r}")
            else:
                r["en"], changed = best[0], True
                taken += 1
        if changed and args.write:
            path.write_text("".join("\t".join(x) + "\n" for x in [head, *([r[h] for h in head] for r in rows)]), encoding="utf-8", newline="\n")
    print(f"{taken} {'taken over' if args.write else 'to take over'}, {same} already the same, {kept} different and kept")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
