"""The English cards of the opening movie MOV036 as data for the engine (tools/asm/opening.asm): the new file ZMOV/CARDS.BIN.

    python -X utf8 tools/opening.py     -> work/gfx/opening.png: frames as the engine draws them beside movtext.shown()

movtext.py says what a card is to look like; draw() here is the same in the integers of the console, and the tests hold the
assembler to draw() byte by byte. The movie itself stays as it is: while a card is on, the engine changes the decoded picture.

That picture is 20 strips, 16 pixels wide and 240 high, 3 bytes a pixel: pixel (x, y) is at at(x, y). All words are u32,
little-endian, offsets count from the start of the file:
  "CARD", number of cards, then for each WORDS words, named in FIELDS (0 = no such list)
  *_spans    stretches of a strip's row: at() | pixels << 24; 0 ends the list
  *_index    one byte a pixel, in the order of the spans: its colour in *_colours
  soft       pixels the English covers in part: r, g, b (times alpha), alpha. A second list follows the first one's 0, its
             index bytes the first one's: solid pixels beside the Japanese, needed only while the card fades
  japanese   the Japanese, to be taken out of the mixture while the card fades: r, g, b (times opacity), opacity
The staff cards:
  near       lettering to fill, spans the same as japanese_spans; its index has a u16 a pixel: the number of its record in
             near_ways, which all cards share. A record: s16 distance in bytes to each of two pixels, u16 how much of 256 the
             second counts, 0
The logo card:
  runs       lettering to fill, for each stretch of a row: at() of the pixel left of it | number of its pieces << 24, at() of the
             pixel right of it, 65536 / their distance, and for each piece at() | pixels << 24, distance from the left pixel
  solid      the pixels the English covers wholly, for the card at full strength: r, g, b, 0
  change     those of them where the Japanese stands: English - Japanese, 3 s16 and 0. A mixture with the Japanese becomes one
             with the English by adding that times the strength. (japanese: only the others)
"""
import hashlib
import inspect
import struct
import sys
from functools import cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import movtext  # noqa: E402

PATH, MOVIE = "ZMOV/CARDS.BIN", 36
W, H, STRIP = movtext.W, movtext.H, 48 * movtext.H
PICTURE = STRIP * W // 16
FIELDS = ("first", "last", "in", "out", "runs", "soft_spans", "soft_index", "soft_colours", "soft_count",
          "solid_spans", "solid_index", "solid_colours", "change_spans", "change_index", "change_colours", "change_count",
          "japanese_spans", "japanese_index", "japanese_colours", "japanese_count", "near_spans", "near_index", "near_ways")
WORDS = len(FIELDS)
FAINT, SOLID = 4, 250  # alphas below and from here on count as nothing and as all
UNMIX = 90, 862  # the logo's fill starts at strength 90 of 256 and rises by 862/256 a step: movtext.UNMIX
HALF = 128  # the staff's lettering is filled from this strength on: movtext.FAINT
MOST = 0x7A800 - PICTURE - 0x800  # the pool chunks 2 and 3 less PICTURE and COLOURS of tools/asm/opening.asm


def at(x: int, y: int) -> int:
    return x // 16 * STRIP + y * 48 + x % 16 * 3


def quantize(values: np.ndarray, most: int = 256) -> tuple[np.ndarray, np.ndarray]:
    """(index of each row, table of at most `most` rows): median cut, on any number of columns."""
    boxes = [np.arange(len(values))]
    while len(boxes) < most:
        spread = [np.ptp(values[b], axis=0).max() * len(b) ** 0.5 for b in boxes]
        n = int(np.argmax(spread))
        if not spread[n]:
            break
        box = boxes.pop(n)
        column = values[box][:, np.ptp(values[box], axis=0).argmax()]
        low = column <= np.median(column)
        if low.all():
            low = column < column.max()
        boxes += [box[low], box[~low]]
    index = np.zeros(len(values), int)
    for n, box in enumerate(boxes):
        index[box] = n
    return index, np.array([np.rint(values[b].mean(axis=0)) for b in boxes]).astype(int)


def spans(mask: np.ndarray) -> list[tuple[int, int, int]]:
    """(x, y, pixels), cut where a strip ends, row by row."""
    out = []
    for y in np.nonzero(mask.any(axis=1))[0]:
        for x in np.nonzero(mask[y])[0]:
            if out and x % 16 and out[-1][1] == y and out[-1][0] + out[-1][2] == x:
                out[-1] = (out[-1][0], y, out[-1][2] + 1)
            else:
                out.append((int(x), int(y), 1))
    return out


@cache
def looks() -> np.ndarray:
    """movtext.look() of every card, kept in work/ (they are the movie's own pictures) until the table or the code changes."""
    rows = movtext.cards()
    made_by = repr(rows) + inspect.getsource(movtext)
    kept = ROOT / f"work/gfx/opening_looks_{hashlib.sha1(made_by.encode()).hexdigest()[:12]}.npy"
    if not kept.is_file():
        kept.parent.mkdir(parents=True, exist_ok=True)
        for old in kept.parent.glob("opening_look*.npy"):
            old.unlink()
        film = movtext.decode("MOV036")
        np.save(kept, np.stack([movtext.look(row, film).round().astype("uint8") for row in rows]))
    return np.load(kept)


def look(number: int) -> np.ndarray:
    return looks()[number].astype(int)


@cache
def layers(number: int) -> dict[str, np.ndarray]:
    """What a card is made of: `hidden` (Japanese to fill), `on` (Japanese to take out), `colour` (times alpha), `alpha`."""
    row = movtext.cards()[number]
    hidden = np.asarray(Image.open(movtext.path(row, "_jp")).convert("L")) > 0
    if hidden[:, [0, -1]].any():
        raise ValueError(f"{row['id']}: lettering at the edge of the picture")
    im = Image.open(movtext.path(row))
    colour, alpha = movtext.layer(row, im)
    alpha = np.rint(alpha * 255).astype(int)
    alpha[alpha < FAINT] = 0
    logo = row["layout"] == "logo"
    if logo:
        alpha[alpha >= SOLID] = 255
    colour = np.minimum(np.rint(colour), alpha[..., None]).astype(int)
    return {"hidden": hidden, "colour": colour, "alpha": alpha, "on": movtext.outline() if logo else hidden}


@cache
def build() -> bytes:
    rows, blob = movtext.cards(), bytearray()
    base = 8 + 4 * WORDS * len(rows)
    records, ways = [], {}

    def add(data: bytes) -> int:
        blob.extend(bytes(-len(blob) % 4))
        blob.extend(data)
        return base + len(blob) - len(data)

    def words(values) -> int:
        return add(struct.pack(f"<{len(values)}I", *values))

    for number, row in enumerate(rows):
        card, logo = layers(number), row["layout"] == "logo"
        solid = (card["alpha"] == 255) if logo else np.zeros_like(card["hidden"])
        record = dict.fromkeys(FIELDS, 0) | {k: int(row[k]) for k in ("first", "last", "in", "out")}

        runs = []
        for y in np.nonzero(card["hidden"].any(axis=1))[0] if logo else ():
            edge = np.flatnonzero(np.diff(card["hidden"][y].astype(int)))
            for left, last in zip(edge[::2], edge[1::2]):  # the pixels left of the stretch and its last one
                part = np.zeros_like(solid)
                part[y, left + 1:last + 1] = ~solid[y, left + 1:last + 1]
                if pieces := spans(part):
                    runs += [at(left, y) | len(pieces) << 24, at(last + 1, y), 65536 // (last + 1 - left)]
                    for x, _y, n in pieces:
                        runs += [at(x, y) | n << 24, x - left]
        record["runs"] = words([int(v) for v in [*runs, 0]])

        def put(name, masks, values, form, most=256):
            pixels = np.concatenate([values[m] for m in masks])
            index, table = quantize(pixels, most)
            record[f"{name}_spans"] = words([v for m in masks for v in [*(at(x, y) | n << 24 for x, y, n in spans(m)), 0]])
            record[f"{name}_index"] = add(index.astype("uint8").tobytes())
            record[f"{name}_colours"] = add(b"".join(struct.pack(form, *map(int, c)) for c in table))
            if f"{name}_count" in record:
                record[f"{name}_count"] = len(table)

        soft = (card["alpha"] > 0) & ~solid
        full = np.dstack([card["colour"], card["alpha"]])
        put("soft", [soft, solid & ~card["on"]], full, "<4B")
        if logo:
            put("solid", [solid], card["colour"], "<3Bx")
            put("change", [solid & card["on"]], card["colour"] - look(number)[..., :3], "<3h2x")
        put("japanese", [card["on"] & ~solid], look(number), "<4B", 256 if logo else 64)
        if not logo:
            y, x, ys, xs, second = movtext.nearest(card["hidden"])
            here, (a, b) = at(x, y), at(xs, ys)
            index = [ways.setdefault(way, len(ways)) for way in zip((a - here).tolist(), (b - here).tolist(), second.tolist())]
            record["near_spans"], record["near_index"] = record["japanese_spans"], add(struct.pack(f"<{len(index)}H", *index))
        records.append(record)
    shared = add(b"".join(struct.pack("<2h2H", *way, 0) for way in ways))
    for record in records:
        record["near_ways"] = shared if record["near_spans"] else 0
    out = b"CARD" + struct.pack("<I", len(rows)) + b"".join(struct.pack(f"<{WORDS}I", *r.values()) for r in records) + blob
    if len(out) > MOST:
        raise ValueError(f"{PATH}: {len(out):#x} bytes, more than {MOST:#x}")
    return bytes(out)


def strength(record: dict[str, int], n: int) -> int:
    """0 to 256."""
    return max(0, min(256, (n - record["first"] + 1) * 256 // record["in"], (record["last"] + 1 - n) * 256 // record["out"]))


def draw(data: bytes, n: int, picture: bytes) -> bytes:
    """What the engine makes of frame n (from 0, as in cards.tsv), both as strips."""
    records = [dict(zip(FIELDS, struct.unpack_from(f"<{WORDS}I", data, 8 + 4 * WORDS * c)))
               for c in range(struct.unpack_from("<I", data, 4)[0])]
    r = next((r for r in records if r["first"] <= n <= r["last"]), None)
    if r is None:
        return picture
    k, p = strength(r, n), np.frombuffer(picture, "uint8").astype(np.int64)

    def pixels(name, lists=1):
        """(address of the red byte, colour number) of every pixel in a layer's first lists."""
        where, o = [], r[f"{name}_spans"]
        while lists:
            v, = struct.unpack_from("<I", data, o)
            o += 4
            where += [(v & 0xFFFFFF) + 3 * i for i in range(v >> 24)]
            lists -= not v
        return np.array(where, int), np.frombuffer(data, "uint8", len(where), r[f"{name}_index"]).astype(int)

    def colours(name, count, form="<4B"):
        return np.array([struct.unpack_from(form, data, r[f"{name}_colours"] + struct.calcsize(form) * c) for c in range(count)])

    logo = r["solid_spans"] > 0
    fill = min(256, max(0, (k - UNMIX[0]) * UNMIX[1] >> 8)) if logo else 256 * (k >= HALF)
    if fill < 256:
        where, index = pixels("japanese")
        table = colours("japanese", r["japanese_count"])
        gone, more = table * k >> 8, 65536 // (256 - ((table[:, 3] + (table[:, 3] >> 7)) * k >> 8))
        for c in range(3):
            p[where + c] = ((p[where + c] - gone[index, c]) * more[index] >> 8).clip(0, 255)
    if fill and not logo:
        where, _ = pixels("near")
        index = np.frombuffer(data, "<u2", len(where), r["near_index"])
        way = np.frombuffer(data, "<i2", 4 * (int(index.max()) + 1), r["near_ways"]).reshape(-1, 4)[index].astype(int)
        for c in range(3):
            a, b = p[where + way[:, 0] + c], p[where + way[:, 1] + c]
            p[where + c] = a + ((b - a) * way[:, 2] >> 8)
    o = r["runs"]
    while fill and logo:
        left, right, part = struct.unpack_from("<3I", data, o)
        if not left:
            break
        o += 12
        for _ in range(left >> 24):
            v, far = struct.unpack_from("<2I", data, o)
            o += 8
            for c in range(3):
                a, b = int(p[(left & 0xFFFFFF) + c]), int(p[right + c])
                for i in range(v >> 24):
                    value, q = (a << 16) + 0x8000 + (b - a) * part * (far + i) >> 16, (v & 0xFFFFFF) + 3 * i + c
                    p[q] = value if fill == 256 else int(p[q]) * (256 - fill) + value * fill >> 8
    if logo and k == 256:
        where, index = pixels("solid")
        table = colours("solid", int(index.max()) + 1)
        for c in range(3):
            p[where + c] = table[index, c]
    elif logo:
        where, index = pixels("change")
        table = colours("change", r["change_count"], "<4h") * k >> 8
        for c in range(3):
            p[where + c] = (p[where + c] + table[index, c]).clip(0, 255)
    where, index = pixels("soft", 1 if k == 256 else 2)
    table = colours("soft", r["soft_count"])
    keep = 256 - np.maximum(1, (table[:, 3] + (table[:, 3] >> 7)) * k >> 8)
    for c in range(3):
        p[where + c] = (p[where + c] * keep[index] >> 8) + (table[index, c] * k >> 8)
    return p.astype("uint8").tobytes()


def strips(frame: np.ndarray) -> bytes:
    return b"".join(frame[:, x:x + 16].tobytes() for x in range(0, W, 16))


def joined(data: bytes) -> np.ndarray:
    return np.hstack([np.frombuffer(data, "uint8", STRIP, n * STRIP).reshape(H, 16, 3) for n in range(W // 16)])


def main() -> int:
    data, film, rows = build(), movtext.decode("MOV036"), movtext.cards()
    print(f"{PATH}: {len(data)} bytes")
    sheet = Image.new("RGB", (6 * (W + 4), 5 * (H + 4)), (0, 90, 0))
    todo = [225, 230, 237, 243, 248, 290, 305, 318, 326, 335] + [int(r["first"]) + d for r in rows[1:4] for d in (7, 40)][:5]
    for k, n in enumerate(todo):
        number = next(i for i, r in enumerate(rows) if int(r["first"]) <= n <= int(r["last"]))
        hidden = layers(number)["hidden"]
        want = movtext.shown(rows[number], film[n], hidden, n, look(number).astype(float))
        got = joined(draw(data, n, strips(film[n])))
        off = np.abs(got.astype(int) - np.asarray(want).astype(int)).max(axis=2)
        print(n, "levels off, mean and 99.9%:", round(float(off.mean()), 2), int(np.percentile(off, 99.9)))
        sheet.paste(want, (k % 3 * 2 * (W + 4), k // 3 * (H + 4)))
        sheet.paste(Image.fromarray(got), ((k % 3 * 2 + 1) * (W + 4), k // 3 * (H + 4)))
    sheet.save(ROOT / "work/gfx/opening.png")
    print("work/gfx/opening.png: movtext.shown() left, the engine's integers right")
    return 0


if __name__ == "__main__":
    sys.exit(main())
