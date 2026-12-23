"""The English for the lettering inside the opening movie (movies/cards.tsv), G26 and G27 in docs/re/graphics.md.

    python -X utf8 tools/movtext.py            -> graphics/en/movies/*.png and a preview on the original frames, work/gfx/movie_cards.png
    python -X utf8 tools/movtext.py --measure  -> strength of the Japanese by frame, to check `first`, `last`, `in` and `out`

The movie is not re-encoded: the engine is to change the decoded picture before it is shown, as in the prequel. Its cards
stand on sky or black; these stand on moving pictures. So the Japanese is not covered by a band: only its strokes are
filled, each row straight from the pixel left of a stroke to the pixel right of it, and the English goes over that. While
the large logo is faint, in its fades, it is taken out of the picture instead (behind()).

cards.tsv, frames counted from 0 (15 a second), measured on the whole decoded movie:
  first, last  every frame with Japanese lettering on it, however faint
  in, out      frames the lettering takes to fade in and out
  boxes        where the Japanese is: x0-x1,y0-y1 ...
  layout       per line of `en`: size, x, baseline, l(eft) m(iddle) r(ight); "logo" = the picture redraw.py draws

Files, 320x240 each:
  MOV036_cN.png      grey mask of the English (drawn white over its own mask grown by a pixel, in dark blue); the logo in
                     colour with an alpha channel
  MOV036_cN_jp.png   the strokes to fill, black and white
"""
import subprocess
import sys
from functools import cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import movies  # noqa: E402
import redraw  # noqa: E402

OUT, WORK, MOV = ROOT / "graphics/en/movies", ROOT / "work/gfx", ROOT / "work/mov"
W, H, UP = 320, 240, 4
ANCHOR = {"l": "ls", "m": "ms", "r": "rs"}
EDGE = (16, 16, 40)
STILL = ("MOV036:c3", "MOV036:c11")  # cards over a shot that hardly moves
UNMIX = 0.35, 0.65 # strengths of the logo between which behind() goes from taking it out to filling it


def table(name: str) -> list[dict[str, str]]:
    head, *rows = [r.split("\t") for r in (ROOT / "movies" / name).read_text(encoding="utf-8").splitlines()]
    if bad := [r for r in rows if len(r) != len(head)]:
        raise ValueError(f"{name}: wrong column count in {bad[0]}")
    return [dict(zip(head, r)) for r in rows]


def cards() -> list[dict[str, str]]:
    """cards.tsv, its frame numbers checked against each other."""
    rows, before = table("cards.tsv"), -1
    for r in rows:
        first, last = int(r["first"]), int(r["last"])
        if not before < first < last or int(r["in"]) + int(r["out"]) > last - first:
            raise ValueError(f"{r['id']}: frames out of order")
        if r["layout"] != "logo" and len(r["layout"].split(";")) != len(r["en"].split("[n]")):
            raise ValueError(f"{r['id']}: a place for every line")
        before = last
    return rows


def path(row: dict[str, str], more: str = "") -> Path:
    return OUT / f"{row['id'].replace(':', '_')}{more}.png"


def picture(row: dict[str, str]) -> Image.Image:
    """The English of a card: a grey mask, or the logo in colour."""
    if row["layout"] == "logo":
        # Drawn on black and on white: how much of the ground shows through is the alpha
        look = [(121, (255, 214, 74)), (127, (255, 181, 49)), (134, (222, 90, 16))], (33, 8, 0)
        black, white = (np.asarray(redraw.logo(row["en"], *look, back)).astype(int) for back in (0, 255))
        alpha = (255 - (white - black).max(axis=2)).clip(0, 255)
        colour = (black * 255 / np.maximum(alpha, 1)[..., None]).round().clip(0, 255) * (alpha > 0)[..., None]
        return Image.fromarray(np.dstack([colour, alpha]).astype("uint8"), "RGBA")
    big = Image.new("L", (W * UP, H * UP))
    for text, place in zip(row["en"].split("[n]"), row["layout"].split(";")):
        size, x, y, side = place.split()
        face = ImageFont.truetype(str(ROOT / "fonts/LiberationSans-Bold.ttf"), int(size) * UP)
        box = ImageDraw.Draw(big).textbbox((int(x) * UP, int(y) * UP), text, face, anchor=ANCHOR[side])
        if box[0] < 12 * UP or box[2] > (W - 12) * UP:
            raise ValueError(f"{row['id']}: {text} runs from {box[0] // UP} to {box[2] // UP}")
        ImageDraw.Draw(big).text((int(x) * UP, int(y) * UP), text, 255, face, anchor=ANCHOR[side])
    return big.resize((W, H), Image.LANCZOS)


def strength(row: dict[str, str], n: int) -> float:
    first, last = int(row["first"]), int(row["last"])
    return max(0.0, min(1.0, (n - first + 1) / int(row["in"]), (last + 1 - n) / int(row["out"])))


def decode(name: str) -> np.ndarray:
    if not (MOV / f"{name}.str").exists():
        movies.main()
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(MOV / f"{name}.str"), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True, stdin=subprocess.DEVNULL).stdout
    return np.frombuffer(raw, "uint8").reshape(-1, H, W, 3)


def inside(row: dict[str, str]) -> np.ndarray:
    area = np.zeros((H, W), bool)
    for box in row["boxes"].split():
        (x0, x1), (y0, y1) = (map(int, part.split("-")) for part in box.split(","))
        area[y0:y1 + 1, x0:x1 + 1] = True
    return area


def widen(m: np.ndarray) -> np.ndarray:
    return np.asarray(Image.fromarray(m.astype("uint8") * 255).filter(ImageFilter.MaxFilter(3))) > 0


@cache
def outline() -> np.ndarray:
    """The pixels of the title still WALL1 95, which the opening's logo stands on."""
    return np.asarray(redraw.original("DATA/WALL1", 95)).any(axis=2)


def strokes(row: dict[str, str], film: np.ndarray) -> np.ndarray:
    """The lettering and the pixels around it, which the movie's compression has mixed with it.

    The logo is the title picture WALL1 95, pixel on pixel. The staff's is what stays bright while the card stands at full
    strength. In a STILL shot skin and hair stay bright too, but not white: there it must also touch a nearly white pixel."""
    if row["layout"] == "logo":
        return widen(widen(outline()))
    least = np.percentile(standing(row, film).min(axis=3), 6, axis=0) * inside(row)
    lasting = (least > 128) & widen(least > 170) if row["id"] in STILL else least > 100
    return widen(lasting) & widen(inside(row))


def standing(row: dict[str, str], film: np.ndarray) -> np.ndarray:
    """The frames with the card at full strength."""
    return film[int(row["first"]) + int(row["in"]):int(row["last"]) + 1 - int(row["out"])]


def left(row: dict[str, str], film: np.ndarray, hidden: np.ndarray) -> int:
    """Pixels of the logo card outside the English that stay orange once `hidden` is filled: the lower lines of the Japanese
    are orange, the picture behind them only for moments. (The staff's white can't be told from a white drawing this way.)"""
    seen = [filled(frame, hidden) for frame in standing(row, film)[::5]]
    orange = np.mean([(a[..., 0] - a[..., 2] > 60) & (a[..., 0] > 120) for a in seen], axis=0) > 0.7
    return int((orange & (np.asarray(picture(row))[..., 3] == 0)).sum())


def filled(frame: np.ndarray, hidden: np.ndarray) -> np.ndarray:
    out, x = frame.astype(float), np.arange(W)
    for y in np.nonzero(hidden.any(axis=1))[0]:
        ok = ~hidden[y]
        for c in range(3):
            out[y, ~ok, c] = np.interp(x[~ok], x[ok], out[y, ok, c])
    return out


def look(row: dict[str, str], film: np.ndarray) -> np.ndarray:
    """The Japanese logo as the movie shows it: its mean over the frames at full strength. (The still WALL1 95 has other
    levels and sharper colour edges: taken out of a frame, it leaves coloured outlines.)"""
    return standing(row, film).mean(axis=0)


def behind(row: dict[str, str], frame: np.ndarray, hidden: np.ndarray, n: int, logo: np.ndarray | None = None) -> np.ndarray:
    """A frame without the Japanese, before the English goes on.

    The staff's strokes are filled. The logo is too large for that while the English is too faint to cover the fill: below
    a strength of UNMIX[0] it is taken out of the mixture instead, from UNMIX[1] on it is filled, between them the two blend."""
    k = strength(row, n)
    if not k:
        return frame.astype(float)
    fill = 1.0 if row["layout"] != "logo" else min(1.0, max(0.0, (k - UNMIX[0]) / (UNMIX[1] - UNMIX[0])))
    if fill == 1:
        return filled(frame, hidden)
    out, on = frame.astype(float), outline()
    out[on] = ((out[on] - k * logo[on]) / (1 - k)).clip(0, 255)
    return out + fill * (filled(frame, hidden) - out) if fill else out


def print_left(back: np.ndarray, logo: np.ndarray) -> float:
    """How strongly the Japanese logo still stands in a picture, 1 = fully: its edges fitted to the picture's edges."""
    on = outline()
    across, down = on[:, 1:] & on[:, :-1], on[1:] & on[:-1]
    a, b = (np.concatenate([np.diff(p, axis=1)[across].ravel(), np.diff(p, axis=0)[down].ravel()]) for p in (logo, back))
    return float((a * b).sum() / (a * a).sum())


def fades(row: dict[str, str], film: np.ndarray, hidden: np.ndarray) -> list[tuple[int, float, int]]:
    """Every frame of the logo's fades: (frame, Japanese left as print_left() has it, pixels changed by more than taking a
    logo of that strength out can change them, plus 40 levels: the picture is torn there)."""
    logo, out = look(row, film), []
    first, last = int(row["first"]), int(row["last"])
    for n in [*range(first, first + int(row["in"])), *range(last + 1 - int(row["out"]), last + 1)]:
        k, back = strength(row, n), behind(row, film[n], hidden, n, logo)
        moved = np.abs(back - film[n]).max(axis=2) - 40
        out.append((n, print_left(back, logo), int((moved > 255 * k).sum())))
    return out


def shown(row: dict[str, str], frame: np.ndarray, hidden: np.ndarray, n: int, logo: np.ndarray | None = None) -> Image.Image:
    """A frame as the game is to show it. The logo card needs look()."""
    k, ink = strength(row, n), picture(row)
    im = Image.fromarray(behind(row, frame, hidden, n, logo).round().astype("uint8"))
    if row["layout"] == "logo":
        im.paste(ink.convert("RGB"), mask=ink.getchannel("A").point(lambda v: round(v * k)))
        return im
    im.paste(EDGE, mask=ink.filter(ImageFilter.MaxFilter(3)).point(lambda v: round(v * k * 0.7)))
    im.paste((255, 255, 255), mask=ink.point(lambda v: round(v * k)))
    return im


def measure(row: dict[str, str], film: np.ndarray) -> str:
    m, out = strokes(row, film), []
    hidden, logo = widen(m), look(row, film) if row["layout"] == "logo" else None
    first, last = int(row["first"]), int(row["last"])
    for n in [*range(first - 4, first + int(row["in"]) + 3), *range(last - int(row["out"]) - 2, last + 5)]:
        if logo is not None:  # measured / as strength() has it
            out.append(f"{n}:{100 * print_left(film[n].astype(float), logo):.0f}/{100 * strength(row, n):.0f}")
            continue
        under = filled(film[n], hidden)[m].mean(axis=1)
        there, use = film[n][m].mean(axis=1), under < 150
        out.append(f"{n}:{100 * np.percentile((there[use] - under[use]) / (240 - under[use]), 80):.0f}" if use.sum() > 30 else f"{n}:?")
    return f"{row['id']} " + " ".join(out)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)
    rows, film = cards(), decode("MOV036")
    if "--measure" in sys.argv:
        print("\n".join(measure(r, film) for r in rows))
        return 0
    sheet = Image.new("RGB", (6 * (W + 4), len(rows) * (H + 4)), (0, 90, 0))
    for y, row in enumerate(rows):
        hidden = strokes(row, film)
        picture(row).save(path(row))
        Image.fromarray(hidden).save(path(row, "_jp"))
        first, last = int(row["first"]), int(row["last"])
        step, logo = (last - first) // 4, look(row, film) if row["layout"] == "logo" else None
        for x, n in enumerate((first + step, first + 6, first + step + 1, first + 2 * step, first + 3 * step, last - 6)):
            im = Image.fromarray(film[n]) if x == 0 else shown(row, film[n], hidden, n, logo)
            sheet.paste(im, (x * (W + 4), y * (H + 4)))
    sheet.save(WORK / "movie_cards.png")
    print(f"{len(rows)} cards, work/gfx/movie_cards.png (first column: the original)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
