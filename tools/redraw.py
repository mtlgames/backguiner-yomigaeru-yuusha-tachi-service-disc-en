"""English versions of the images that hold Japanese text (docs/re/graphics.md, G1-G25 and G37), 320x240 each.

    python -X utf8 tools/redraw.py            -> graphics/en/*.png and work/gfx/en_sheet.png

Lettering only: the pictures under it (COMPOSED: publisher's plate, upgrade screen, digest picture) come from the player's
disc, so those are built from the disc and never committed. Fonts: docs/fonts.md.
Pixels that are exactly black are see-through in the game, as in the originals.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import bpe  # noqa: E402
import disc  # noqa: E402
import gfx  # noqa: E402

FONTS, OUT = ROOT / "fonts", ROOT / "graphics/en"
W, H = 320, 240
BIG = 4  # lettering is drawn this much larger, then shrunk
CARDS = ["The Rigolz Demons", "Death Dragon\nMasamitsu", "The Guiner Awakens", "Mobile Unit, Move Out!", "Juri's Revival",
         "The Ground Force's\nArmored Troopers", "Hidden Power", "Yata's Challenge", "Secret of the\nP-Weapons",
         "The Fall of an\nAir Base!", "Fierce\nAirport Battle!", "The Shadow of Segawa", "Mizuha Appears",
         "The Old Capital Burns", "Chemical Plant\nExplosion", "Into the Rigolz Base", "Battle in the Caverns",
         "Battlefield of Betrayal"]
UNTITLED = range(18, 27)  # "title undecided": the game's own placeholders
BOLD, TITLE = "LiberationSans-Bold.ttf", "AbrilFatface-Regular.ttf"


def font(name: str, size: float) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / name), round(size * BIG))


def original(archive: str, entry: int) -> Image.Image:
    data = dict(gfx.archive(disc.tree() / f"{archive}.BPE"))[entry]
    return gfx.images(bpe.decompress(data) if bpe.is_block(data) else data)[0].convert("RGB")


def mask(text: str, face: ImageFont.FreeTypeFont, x: float, y: float, slant: float = 0, spacing: float = 0) -> Image.Image:
    """One line, its middle at x and its baseline at y, as a screen-sized mask BIG times larger."""
    m = Image.new("L", (W * BIG, H * BIG))
    d = ImageDraw.Draw(m)
    width = sum(face.getlength(c) + spacing * BIG for c in text) - spacing * BIG
    at = x * BIG - width / 2
    for c in text:
        d.text((at, y * BIG), c, font=face, fill=255, anchor="ls")
        at += face.getlength(c) + spacing * BIG
    if slant:
        m = m.transform(m.size, Image.AFFINE, (1, slant, -slant * y * BIG, 0, 1, 0), Image.BICUBIC)
    return m


def small(m: Image.Image) -> Image.Image:
    return m.resize((W, H), Image.LANCZOS)


def gradient(stops: list[tuple[float, tuple[int, int, int]]]) -> Image.Image:
    """Colours by screen row, straight lines between the stops."""
    im = Image.new("RGB", (1, H))
    for y in range(H):
        lo = max((s for s in stops if s[0] <= y), default=stops[0])
        hi = min((s for s in stops if s[0] > y), default=stops[-1])
        k = (y - lo[0]) / (hi[0] - lo[0]) if hi[0] > lo[0] else 0
        im.putpixel((0, y), tuple(round(a + (b - a) * min(1, max(0, k))) for a, b in zip(lo[1], hi[1])))
    return im.resize((W, H))


def grow(m: Image.Image, px: float) -> Image.Image:
    return m.filter(ImageFilter.MaxFilter(2 * round(px * BIG) + 1))


def fitted(name: str, size: float, lines: list[str], most: float) -> ImageFont.FreeTypeFont:
    while max(font(name, size).getlength(t) for t in lines) > most * BIG:
        size -= 0.5
    return font(name, size)


def lettering(m: Image.Image) -> Image.Image:
    """White letters with the cards' dark blue shadow, on black."""
    im, text = Image.new("RGB", (W, H)), small(m)
    im.paste((24, 24, 41), mask=ImageChops.offset(text, 1, 2))
    im.paste((255, 255, 255), mask=text)
    return im


def card(n: int) -> Image.Image:
    lines = CARDS[n].split("\n")
    head = f"Chapter {n + 1}"
    face = font(BOLD, 25)
    m = mask(head, face, W / 2, 81)
    half = face.getlength(head) / 2 / BIG + 2
    ImageDraw.Draw(m).rectangle([round((W / 2 - half) * BIG), 85 * BIG, round((W / 2 + half) * BIG), 86 * BIG - 1], fill=255)
    face = fitted(TITLE, 35 if len(lines) == 1 else 32, lines, 286)
    for k, line in enumerate(lines):
        m = ImageChops.lighter(m, mask(line, face, W / 2, (148 if len(lines) == 1 else 132) + 34 * k))
    return lettering(m)


def untitled() -> Image.Image:
    face = font(TITLE, 33)
    m = mask("Title Undecided", face, 154, 121)
    half = face.getlength("Title Undecided") / 2 / BIG
    ImageDraw.Draw(m).rectangle([round((154 - half) * BIG), 127 * BIG, round((154 + half) * BIG), 129 * BIG - 1], fill=255)
    return lettering(m)


def preparation(right: bool) -> Image.Image:
    """作戦準備 stands on rows 42-78, from 21 to 169 or from 146 to 294: the English in the same place."""
    face, x = fitted(TITLE, 30, ["Preparation"], 148), 220 if right else 95
    return lettering(ImageChops.lighter(mask("Mission", face, x, 57), mask("Preparation", face, x, 82)))


def logo(line: str, colours: list[tuple[float, tuple[int, int, int]]], edge_of_line: tuple[int, int, int], back: int = 0) -> Image.Image:
    im = Image.new("RGB", (W, H), (back, back, back))
    face = font("RussoOne-Regular.ttf", 47)
    m = mask("BACK GUINER", face, 157, 84, slant=0.22, spacing=-1)
    box = m.getbbox()
    want = (22 * BIG, 45 * BIG, 299 * BIG, 85 * BIG)
    m2 = Image.new("L", m.size)
    m2.paste(m.crop(box).resize((want[2] - want[0], want[3] - want[1]), Image.LANCZOS), want[:2])
    edge, fill = small(grow(m2, 1.5)), small(m2)
    im.paste((40, 40, 48), mask=ImageChops.offset(edge, 2, 2))
    im.paste((222, 214, 206), mask=edge)
    blue = gradient([(45, (16, 24, 99)), (62, (41, 57, 148)), (63, (90, 107, 198)), (64, (33, 41, 132)), (85, (8, 8, 66))])
    im.paste(blue, mask=fill)
    pill = Image.new("L", (W * BIG, H * BIG))
    ImageDraw.Draw(pill).rounded_rectangle([133 * BIG, 94 * BIG, 273 * BIG, 110 * BIG], 8 * BIG, fill=255)
    im.paste((74, 74, 90), mask=ImageChops.offset(small(pill), 0, 1))
    im.paste(gradient([(94, (132, 132, 165)), (100, (198, 198, 222)), (110, (99, 99, 132))]), mask=small(pill))
    t = small(mask("The Heroes Reborn", font(BOLD, 13), 203, 106.5, spacing=0.4))
    im.paste((74, 49, 33), mask=ImageChops.offset(t, 1, 1))
    im.paste(gradient([(96, (255, 198, 33)), (107, (222, 132, 0))]), mask=t)
    if line:
        # Brighter than the original's and outlined: the letters are smaller, on a coloured sky and on black
        big = mask(line, font(BOLD, 14), W / 2, 133, slant=0.12)
        im.paste(edge_of_line, mask=small(grow(big, 1.5)))
        im.paste(gradient(colours), mask=small(big))
    return im


def awakening() -> Image.Image:
    return logo('Awakening Chapter: "Guiner Reincarnation"', [(121, (255, 99, 99)), (127, (255, 189, 189)), (134, (255, 74, 82))], (41, 0, 8))


def soaring() -> Image.Image:
    return logo('Soaring Chapter: "Battlefield of Betrayal"', [(121, (255, 247, 66)), (127, (255, 255, 189)), (134, (222, 198, 0))], (41, 33, 0))


def publisher() -> Image.Image:
    """ビング株式会社 off the brushed plate, "Ving Co., Ltd." in its place.

    Only the strokes are filled, each pixel with the mean of the metal around it and the grain of the plate 33 rows
    below, so the patch has no outline."""
    im = original("DATA/WALL3", 0)
    x0, y0, x1, y1 = 82, 150, 250, 181
    src, grain = im.load(), im.filter(ImageFilter.GaussianBlur(4)).load()
    strokes = Image.new("L", (W, H))
    for y in range(y0, y1):
        for x in range(x0, x1):
            if min(src[x, y]) > 175 - 65 * (x - x0) / (x1 - x0):  # the plate and the lettering get darker to the right
                strokes.putpixel((x, y), 255)
    hidden, far = strokes.filter(ImageFilter.MaxFilter(3)).load(), 14
    out = im.copy()
    px = out.load()
    for y in range(y0 - 2, y1 + 2):
        for x in range(x0 - 2, x1 + 2):
            if not hidden[x, y]:
                continue
            total, weight = [0.0, 0.0, 0.0], 0.0
            for v in range(max(y - far, y0 - 2), y + far + 1):  # not up into the black sides of the logo
                for u in range(x - far, x + far + 1):
                    if not hidden[u, v]:
                        w = 1 / ((u - x) ** 2 + (v - y) ** 2)
                        weight += w
                        total = [t + w * c for t, c in zip(total, src[u, v])]
            px[x, y] = tuple(max(0, min(255, round(t / weight + s - g))) for t, s, g in zip(total, src[x, y + 33], grain[x, y + 33]))
    t = small(mask("Ving Co., Ltd.", font(BOLD, 23), 166, 173, spacing=0.6))
    out.paste((20, 24, 30), mask=ImageChops.offset(t, 1, 1).point(lambda v: v * 3 // 4))
    shade = Image.new("RGB", (W, 1))
    for x in range(W):
        v = round(255 - 90 * min(1, max(0, (x - 130) / 120)))
        shade.putpixel((x, 0), (v, v, min(255, v + 4)))
    out.paste(shade.resize((W, H)), mask=t)
    return out


def across(im: Image.Image, box: tuple[int, int, int, int]) -> None:
    """Fill the box row by row, from the three pixels left of it to the three right of it: for brushed plates."""
    x0, y0, x1, y1 = box
    px = np.asarray(im).astype(float)
    left, right = px[y0:y1, x0 - 3:x0].mean(axis=1), px[y0:y1, x1:x1 + 3].mean(axis=1)
    k = np.linspace(0, 1, x1 - x0)[None, :, None]
    px[y0:y1, x0:x1] = left[:, None] * (1 - k) + right[:, None] * k
    im.paste(Image.fromarray(px.round().astype("uint8")))


def upgrades() -> Image.Image:
    """The upgrade screen with its heading and three labels in English."""
    im = original("DATA/WALL3", 59)
    for box in ((52, 59, 128, 87), (43, 167, 129, 195)):  # 機体, 搭乗者
        across(im, box)
    # the plates of 機体改造 and 強化項目 are covered by their characters: drawn anew, silver and light green
    plate = Image.new("L", (W, H))
    ImageDraw.Draw(plate).rectangle([18, 21, 153, 52], fill=255)
    im.paste(gradient([(21, (112, 104, 120)), (33, (168, 160, 172)), (44, (222, 212, 216)), (52, (150, 142, 150))]), mask=plate)
    plate = Image.new("L", (W, H))
    ImageDraw.Draw(plate).rectangle([183, 49, 297, 75], fill=255)
    im.paste(gradient([(49, (152, 186, 186)), (62, (206, 214, 222)), (75, (146, 176, 176))]), mask=plate)
    for text, x, y, size, most, colour in (("Machine Upgrade", 86, 43, 22, 126, None), ("Machine", 87, 80, 22, 96, (0, 16, 24)),
                                           ("Pilot", 87, 188, 22, 96, (0, 16, 24)), ("Upgrades", 240, 69, 22, 104, (24, 8, 0))):
        m = small(mask(text, fitted(TITLE, size, [text], most), x, y))
        im.paste((232, 240, 240), mask=ImageChops.offset(m, 1, 1))
        im.paste(colour or gradient([(26, (156, 120, 16)), (36, (74, 56, 8)), (42, (0, 0, 0))]), mask=m)
    return im


def galderant() -> Image.Image:
    """ガルデラント off the clouds, "Galderant" in the same hand; RE-99 stays as it is."""
    im = original("EV_ACT1/EV12A", 1)
    px = np.asarray(im).astype(float)
    x0, y0, x1, y1 = 6, 195, 168, 226
    part = px[y0:y1, x0:x1]
    ink = np.zeros((y1 - y0, x1 - x0), bool)
    ink |= part[..., 0] > 95  # white letters and their violet edge: the sky behind has less red
    hidden = np.asarray(Image.fromarray(ink.astype("uint8") * 255).filter(ImageFilter.MaxFilter(5))) > 0
    clean = np.argwhere(~hidden)
    colours = part[~hidden]
    for y, x in np.argwhere(hidden):
        w = 1 / (((clean - (y, x)) ** 2).sum(axis=1) ** 1.5)
        part[y, x] = (colours * w[:, None]).sum(axis=0) / w.sum()
    im = Image.fromarray(px.round().astype("uint8"))
    m = mask("Galderant", font("LiberationSans-Regular.ttf", 25), 113, 220)  # RE-99 stands on row 219
    im.paste((140, 90, 214), mask=small(grow(m, 0.75)).point(lambda v: v * 3 // 5))
    im.paste((248, 240, 255), mask=small(m))
    return im


COMPOSED = {"WALL3_0": publisher, "WALL3_59": upgrades, "EV12A_1": galderant}


def drawn() -> dict[str, Image.Image]:
    images = {f"WALL2_{n}": card(n) for n in range(len(CARDS))} | {f"WALL2_{n}": untitled() for n in UNTITLED}
    return images | {"WALL2_27": preparation(False), "WALL2_28": preparation(True), "WALL1_89": logo("", [], (0, 0, 0)),
                     "WALL1_94": awakening(), "WALL1_95": soaring()}


def main() -> int:
    images = drawn()
    OUT.mkdir(parents=True, exist_ok=True)
    for name, im in images.items():
        im.save(OUT / f"{name}.png")
    images |= {name: draw() for name, draw in COMPOSED.items()}
    shown = {k: v for k, v in images.items() if k not in {f"WALL2_{n}" for n in UNTITLED[1:]}}
    sheet = Image.new("RGB", (6 * (W + 4), (len(shown) + 5) // 6 * (H + 4)), (90, 0, 90))
    for k, im in enumerate(shown.values()):
        sheet.paste(im, (k % 6 * (W + 4), k // 6 * (H + 4)))
    (ROOT / "work/gfx").mkdir(parents=True, exist_ok=True)
    sheet.save(ROOT / "work/gfx/en_sheet.png")
    print(f"{len(images)} images, work/gfx/en_sheet.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
