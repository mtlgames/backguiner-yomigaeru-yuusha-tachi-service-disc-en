"""The English for the lettering inside the opening movie (movies/cards.tsv), G26 and G27 in docs/re/graphics.md.

    python -X utf8 tools/movtext.py            -> graphics/en/movies/*.png and a preview on the original frames, work/gfx/movie_cards.png
    python -X utf8 tools/movtext.py --measure  -> strength of the Japanese by frame, to check `first`, `last`, `in` and `out`

The movie is not re-encoded: the engine is to change the decoded picture before it is shown, as in the prequel. Its cards
stand on sky or black; these stand on moving pictures. So the Japanese is not covered by a band: only its strokes are
filled, each pixel of the staff's from the two nearest clean ones (near()), the logo row by row (filled()), and the English
goes over that. While lettering is faint, in the fades, it is taken out of the picture instead (behind()).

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
FAINT = 0.5  # the staff's lettering is taken out below this strength, filled from it on: the console has no time for both
FAR = 31  # near() looks no further along a row
WHITE = 253  # the staff's lettering, measured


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


def nearest(hidden: np.ndarray) -> tuple[np.ndarray, ...]:
    """For every hidden pixel, in the order of np.nonzero: (its y and x; y and x of the nearest clean pixel left, right,
    above or below and of the second nearest, 2 rows each; how much of 256 the second counts: by the squared distances)."""
    y, x = np.mgrid[:H, :W]
    none = 10 ** 6
    ways = np.stack([
        x - np.maximum.accumulate(np.where(hidden, -none, x), axis=1),
        np.minimum.accumulate(np.where(hidden, none, x)[:, ::-1], axis=1)[:, ::-1] - x,
        y - np.maximum.accumulate(np.where(hidden, -none, y), axis=0),
        np.minimum.accumulate(np.where(hidden, none, y)[::-1], axis=0)[::-1] - y])[:, hidden]
    ways[:2][ways[:2] > FAR] = none
    order = np.argsort(ways, axis=0, kind="stable")[:2]
    far = np.take_along_axis(ways, order, 0)
    if far.size and far.max() > max(H, W):
        raise ValueError("a pixel with less than two clean ones around it")
    ys, xs = np.nonzero(hidden)
    down, right = np.array([0, 0, -1, 1])[order] * far, np.array([-1, 1, 0, 0])[order] * far
    a, b = far ** 2
    return ys, xs, ys + down, xs + right, np.rint(256 * a / (a + b)).astype(int)


def near(frame: np.ndarray, hidden: np.ndarray) -> np.ndarray:
    """The staff's strokes filled. (Row by row, as filled() does it, faces get streaks: the mean error on frames without
    lettering is 17 to 22 levels there, 12 to 15 here, and no smaller with all four neighbours.)"""
    out = frame.astype(float)
    y, x, ys, xs, second = nearest(hidden)
    a, b = out[ys, xs]
    out[y, x] = a + (b - a) * second[:, None] / 256
    return out


def filled(frame: np.ndarray, hidden: np.ndarray) -> np.ndarray:
    """The logo's strokes filled, each row straight from the pixel left of a stroke to the one right of it."""
    out, x = frame.astype(float), np.arange(W)
    for y in np.nonzero(hidden.any(axis=1))[0]:
        ok = ~hidden[y]
        for c in range(3):
            out[y, ~ok, c] = np.interp(x[~ok], x[ok], out[y, ok, c])
    return out


def look(row: dict[str, str], film: np.ndarray) -> np.ndarray:
    """The Japanese as the movie shows it: colour times opacity, and opacity from 0 to 255.

    The logo: opaque, its mean over the frames at full strength. (The still WALL1 95 has other levels and sharper colour
    edges: taken out of a frame, it leaves coloured outlines.) The staff's lettering is white and its edges are half
    see-through: how much, the frames at full strength tell, compared with near(). Taken out as if opaque, its outlines stay.
    In a STILL shot skin and hair can pass for lettering all the time: there the fade in, over another shot, has a say too."""
    if row["layout"] == "logo":
        return np.dstack([standing(row, film).mean(axis=0), np.full((H, W), 255.0)])
    hidden, first, start = strokes(row, film), int(row["first"]), int(row["in"])

    def opacity(numbers):
        over = under = 0
        for n in numbers:
            k, back = strength(row, n), near(film[n], hidden)[hidden]
            over = over + k * ((film[n][hidden] - back) * (WHITE - back)).sum(axis=1)
            under = under + ((k * (WHITE - back)) ** 2).sum(axis=1)
        return over / np.maximum(under, 1)

    seen = opacity(range(first + start, int(row["last"]) + 1 - int(row["out"]), 2))
    if row["id"] in STILL:
        seen = np.minimum(seen, opacity(range(first, first + start // 2)) + 0.05)
    out = np.zeros((H, W, 4))
    out[hidden] = seen.clip(0, 1)[:, None] * np.array([WHITE, WHITE, WHITE, 255])
    return out


def behind(row: dict[str, str], frame: np.ndarray, hidden: np.ndarray, n: int, japanese: np.ndarray) -> np.ndarray:
    """A frame without the Japanese, before the English goes on; japanese = look().

    While the lettering is faint, the English is too faint to cover a fill: there it is taken out of the mixture instead.
    The logo below a strength of UNMIX[0]; from UNMIX[1] on it is filled, between them the two blend. The staff's below FAINT."""
    k, logo = strength(row, n), row["layout"] == "logo"
    if not k:
        return frame.astype(float)
    fill = min(1.0, max(0.0, (k - UNMIX[0]) / (UNMIX[1] - UNMIX[0]))) if logo else float(k >= FAINT)
    fills = filled if logo else near
    if fill == 1:
        return fills(frame, hidden)
    out, on = frame.astype(float), outline() if logo else hidden
    out[on] = ((out[on] - k * japanese[on, :3]) / (1 - k * japanese[on, 3:] / 255)).clip(0, 255)
    return out + fill * (fills(frame, hidden) - out) if fill else out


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
        out.append((n, print_left(back, logo[..., :3]), int((moved > 255 * k).sum())))
    return out


def shown(row: dict[str, str], frame: np.ndarray, hidden: np.ndarray, n: int, japanese: np.ndarray) -> Image.Image:
    """A frame as the game is to show it; japanese = look()."""
    k, (colour, alpha) = strength(row, n), layer(row, picture(row))
    back = behind(row, frame, hidden, n, japanese)
    return Image.fromarray((back * (1 - k * alpha[..., None]) + k * colour).round().clip(0, 255).astype("uint8"))


def layer(row: dict[str, str], ink: Image.Image) -> tuple[np.ndarray, np.ndarray]:
    """(colour times alpha, alpha from 0 to 1) of picture(row): the letters of the staff cards get their edge here."""
    if row["layout"] == "logo":
        both = np.asarray(ink).astype(float)
        return both[..., :3] * both[..., 3:] / 255, both[..., 3] / 255
    edge, letter = (np.asarray(m).astype(float) / 255 for m in (ink.filter(ImageFilter.MaxFilter(3)), ink))
    edge = 0.7 * edge * (1 - letter)
    return edge[..., None] * np.array(EDGE) + letter[..., None] * 255, edge + letter


def measure(row: dict[str, str], film: np.ndarray) -> str:
    m, out = strokes(row, film), []
    hidden, logo = widen(m), look(row, film)[..., :3] if row["layout"] == "logo" else None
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
        step, japanese = (last - first) // 4, look(row, film)
        for x, n in enumerate((first + step, first + 6, first + step + 1, first + 2 * step, first + 3 * step, last - 6)):
            im = Image.fromarray(film[n]) if x == 0 else shown(row, film[n], hidden, n, japanese)
            sheet.paste(im, (x * (W + 4), y * (H + 4)))
    sheet.save(WORK / "movie_cards.png")
    print(f"{len(rows)} cards, work/gfx/movie_cards.png (first column: the original)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
