"""Cuts a piece out of a sheet, makes it fit LPC people, and shows it beside one.

    python3 fit.py cut SHEET --from X,Y,W,H --tall PIXELS --tiles WxH --to PIECE.png [--colors 24]
                   [--like PICTURE [--strength 0.6]] [--shadow] [--no-outline]
    python3 fit.py look PIECE.png ... --to LOOK.png [--ground RRGGBB]
    python3 fit.py heights SHEET [--tile 48] --to LOOK.png --from X,Y,W,H [--from ...] [--tall 20,30,40]

cut      Takes a piece from a sheet, given in pixels there, and makes it --tall pixels high from its own top to its own
         foot. It gets hard edges, fewer colors and the dark line that LPC art has round each thing. It stands at the foot
         of --tiles, in the middle. --like moves its colors toward those of another piece of the same material. --shadow
         adds the flat shadow.
look     Draws pieces beside a person and a door of two tiles, as large as in the game and three times as large, on grass
         by day and in the dark. Prints what can be measured: size, soft edges, black, colors, where the light comes from.
heights  Draws each piece at several heights beside a person, to choose --tall by eye. Without --tall it takes two thirds
         of its size, which is what tiles of 48 come to, and less.

Needs Python with Pillow, and no engine. Nothing is written but --to.
"""
import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw

TILE = 32
# How people are drawn in LPC art, in pixels: how tall with their hair, how wide with their arms, and how wide the head is.
TALL, WIDE, HEAD = 49, 30, 22
SHADOW = (42, 23, 34, 120)
GRASS = (92, 112, 66)
NIGHT = (0.32, 0.36, 0.55)


def numbers(text, apart=","):
    return tuple(int(part) for part in text.lower().split(apart))


def opened(file):
    with Image.open(file) as picture:
        return picture.convert("RGBA")


def body(picture):
    """What is really there: the faint edge of a piece and its shadow don't count."""
    return picture.getchannel("A").point(lambda v: 255 if v > 130 else 0).getbbox()


def alone(piece):
    """Without the slivers of its neighbors on the sheet: small parts that touch the edge of what was cut out."""
    pixels, (w, h) = piece.load(), piece.size
    left = {(x, y) for x in range(w) for y in range(h) if pixels[x, y][3] > 0}
    parts = []
    while left:
        todo, part = [left.pop()], []
        while todo:
            x, y = todo.pop()
            part.append((x, y))
            for spot in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if spot in left:
                    left.remove(spot)
                    todo.append(spot)
        parts.append(part)
    largest = max(map(len, parts), default=0)
    for part in parts:
        edge = any(x in (0, w - 1) or y in (0, h - 1) for x, y in part)
        if edge and len(part) < largest * 0.15:
            for spot in part:
                pixels[spot] = (0, 0, 0, 0)
        elif edge and len(parts) > 1 and len(part) < largest:
            print("a large part touches the edge of what was cut out: is it a neighbor?")
    return piece


# ---- making it fit ----


def shrunk(piece, tall):
    """Made smaller in one step, with colors weighed by how solid they are, so that no pale rim comes along."""
    size = (max(1, round(piece.width * tall / piece.height)), tall)
    if tall > piece.height:
        print(f"it is only {piece.height} tall, and is made larger: look for a larger copy of the pack")
    return piece.convert("RGBa").resize(size, Image.Resampling.LANCZOS).convert("RGBA")


def to_lab(color):
    """OKLab, in which equal steps look equal."""
    r, g, b = ((v / 255 / 12.92) if v <= 10 else ((v / 255 + 0.055) / 1.055) ** 2.4 for v in color[:3])
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    return (
        0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
        1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
        0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s,
    )


def to_color(lab):
    x, y, z = lab
    l = (x + 0.3963377774 * y + 0.2158037573 * z) ** 3
    m = (x - 0.1055613458 * y - 0.0638541728 * z) ** 3
    s = (x - 0.0894841775 * y - 1.2914855480 * z) ** 3
    linear = (
        4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
        -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
        -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s,
    )
    return tuple(
        round(255 * min(1, max(0, 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055))) for v in linear
    )


def colors_of(picture):
    """Each color that is really there, and how many dots have it."""
    return [(n, c) for n, c in picture.getcolors(picture.width * picture.height) if c[3] > 130]


def middle(picture):
    """The middle of its colors, and how far they are apart in brightness."""
    found = [(n, to_lab(c)) for n, c in colors_of(picture)]
    whole = sum(n for n, _ in found)
    mean = [sum(n * lab[i] for n, lab in found) / whole for i in range(3)]
    return mean, (sum(n * (lab[0] - mean[0]) ** 2 for n, lab in found) / whole) ** 0.5


def like(piece, model, strength):
    """Its colors moved toward those of `model`. What is different within it stays different."""
    (here, wide), (there, wider) = middle(piece), middle(model)
    stretch = 1 + strength * (min(1.5, max(0.67, wider / max(0.01, wide))) - 1)
    moved = {}
    pixels = piece.load()
    for y in range(piece.height):
        for x in range(piece.width):
            r, g, b, a = pixels[x, y]
            if (r, g, b) not in moved:
                lab = to_lab((r, g, b))
                light = (lab[0] - here[0]) * stretch + here[0]
                near = (light, *lab[1:])
                moved[r, g, b] = to_color([v + strength * (to - at) for v, to, at in zip(near, there, here)])
            pixels[x, y] = (*moved[r, g, b], a)
    return piece


def crisp(piece, colors, outline):
    """No half-clear edges, few colors, and a line round it in a dark shade of what it goes round."""
    solid = piece.getchannel("A").point(lambda v: 255 if v > 130 else 0)
    flat = piece.convert("RGB").quantize(colors, kmeans=2, dither=Image.Dither.NONE).convert("RGB")
    out = Image.merge("RGBA", (*flat.split(), solid))
    if not outline:
        return out
    pixels, inside, (w, h) = out.load(), solid.load(), out.size
    for y in range(h):
        for x in range(w):
            if not inside[x, y]:
                pixels[x, y] = (0, 0, 0, 0)
                continue
            beside = ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))
            if any(not (0 <= a < w and 0 <= b < h) or not inside[a, b] for a, b in beside):
                r, g, b, _ = pixels[x, y]
                if max(r, g, b) > 200 and r > b + 60:  # a flame has none
                    continue
                pixels[x, y] = (r * 45 // 100, g * 42 // 100, b * 48 // 100, 255)
    return out


def with_shadow(frame, foot):
    """A flat patch below it and to the right."""
    left, _, right, bottom = foot
    under = Image.new("RGBA", frame.size)
    pen = ImageDraw.Draw(under)
    pen.ellipse((left + 1, bottom - 7, min(frame.width - 1, right + 3), min(frame.height - 1, bottom + 2)), fill=SHADOW)
    return Image.alpha_composite(under, frame)


def cut(asked):
    left, top, wide, high = numbers(asked.spots[0])
    piece = alone(opened(asked.pictures[0]).crop((left, top, left + wide, top + high)))
    box = body(piece)
    if not box:
        sys.exit("nothing is there")
    piece = piece.crop(box)
    piece = shrunk(piece, numbers(asked.tall)[0])
    if asked.like:
        piece = like(piece, opened(asked.like), asked.strength)
    piece = crisp(piece, asked.colors, not asked.no_outline)
    across, down = numbers(asked.tiles, "x")
    frame = Image.new("RGBA", (across * TILE, down * TILE))
    if piece.width > frame.width or piece.height > frame.height:
        sys.exit(f"it is {piece.width} by {piece.height}, and {asked.tiles} tiles are {frame.width} by {frame.height}")
    at = ((frame.width - piece.width) // 2, frame.height - piece.height - (2 if asked.shadow else 0))
    frame.paste(piece, at)
    if asked.shadow:
        frame = with_shadow(frame, (at[0], at[1], at[0] + piece.width, at[1] + piece.height))
    frame.save(asked.to)
    print(f"{asked.to}: {piece.width} by {piece.height} in {asked.tiles} tiles")


# ---- looking at it ----


def person(tall=TALL):
    """A figure as tall as people are."""
    figure = Image.new("RGBA", (TILE, 2 * TILE))
    pen = ImageDraw.Draw(figure)
    left, top = (TILE - WIDE) // 2, 2 * TILE - tall
    look = {"fill": "#d8d8e8", "outline": "#2a1722"}
    pen.rounded_rectangle((left + 6, top + 34, left + WIDE - 7, top + tall - 1), 2, **look)
    pen.rounded_rectangle((left, top + 19, left + WIDE - 1, top + 37), 5, **look)
    pen.ellipse((left + (WIDE - HEAD) // 2, top, left + (WIDE + HEAD) // 2 - 1, top + 21), **look)
    return figure


def door():
    way = Image.new("RGBA", (TILE, 2 * TILE))
    pen = ImageDraw.Draw(way)
    pen.rectangle((3, 4, 28, 63), fill="#603429", outline="#2e1f1c")
    pen.ellipse((22, 34, 25, 37), fill="#d19428")
    return way


def dark(picture):
    return Image.merge("RGB", [band.point(lambda v, k=k: round(v * k)) for band, k in zip(picture.split(), NIGHT)])


def row(pieces, ground):
    """Each beside a person, all standing on one line."""
    figures = [door(), person()]
    for piece in pieces:
        figures += [piece, person()]
    high = max(figure.height for figure in figures) + TILE // 2
    strip = Image.new("RGB", (sum(figure.width + 6 for figure in figures) + 6, high + 8), ground)
    x = 6
    for figure in figures:
        strip.paste(figure, (x, high - figure.height), figure)
        x += figure.width + 6
    return strip


def stacked(strips, gap=8):
    whole = Image.new("RGB", (max(s.width for s in strips), sum(s.height + gap for s in strips)), "black")
    y = 0
    for strip in strips:
        whole.paste(strip, (0, y))
        y += strip.height + gap
    return whole


def bright(pixels):
    return sum(0.3 * r + 0.59 * g + 0.11 * b for r, g, b in pixels) / max(1, len(pixels))


def measured(name, picture):
    box = body(picture)
    if not box:
        return [name, "empty"]
    piece = picture.crop(box)
    pixels = [piece.getpixel((x, y)) for y in range(piece.height) for x in range(piece.width)]
    solid = [p[:3] for p in pixels if p[3] > 250]
    soft = [p for p in pixels if 0 < p[3] <= 250 and p != SHADOW]
    black = sum(max(p) < 12 for p in solid)
    w, h = piece.size
    part = lambda keep: [p[:3] for i, p in enumerate(pixels) if p[3] > 250 and keep(i % w, i // w)]
    top, foot = bright(part(lambda x, y: y < h / 3)), bright(part(lambda x, y: y > 2 * h / 3))
    west, east = bright(part(lambda x, y: x < w / 3)), bright(part(lambda x, y: x > 2 * w / 3))
    light = ["left" if west > east + 6 else "right" if east > west + 6 else "", "above" if top > foot + 6 else "below" if foot > top + 6 else ""]
    return [
        name, f"{w} by {h}", f"{h / TALL:.2f}", f"{len(soft)}", f"{100 * black // max(1, len(solid))}%",
        f"{len(set(solid))}", " and ".join(filter(None, light)) or "even",
    ]  # fmt: skip


def look(asked):
    pieces = [opened(file) for file in asked.pictures]
    lines = [["piece", "size", "of a person", "soft pixels", "black", "colors", "brighter side"]]
    lines += [measured(Path(file).stem, piece) for file, piece in zip(asked.pictures, pieces)]
    wide = [max(len(line[i]) for line in lines if i < len(line)) for i in range(len(lines[0]))]
    for line in lines:
        print("  ".join(cell.ljust(w) for cell, w in zip(line, wide)).rstrip())
    strip = row(pieces, asked.ground)
    large = strip.resize((strip.width * 3, strip.height * 3), Image.Resampling.NEAREST)
    stacked([strip, dark(strip), large, dark(large)]).save(asked.to)


def heights(asked):
    sheet = opened(asked.pictures[0])
    strips = []
    for spot in asked.spots:
        left, top, wide, high = numbers(spot)
        piece = alone(sheet.crop((left, top, left + wide, top + high)))
        piece = piece.crop(body(piece))
        start = piece.height * TILE / asked.tile
        tall = numbers(asked.tall) if asked.tall else [round(start * k) for k in (1, 0.85, 0.7, 0.55)]
        print(f"{spot}: {', '.join(map(str, tall))} pixels tall")
        strips.append(row([crisp(shrunk(piece, t), asked.colors, True) for t in tall], asked.ground))
    whole = stacked(strips)
    whole.resize((whole.width * 2, whole.height * 2), Image.Resampling.NEAREST).save(asked.to)


def main():
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ask.add_argument("what", choices=("cut", "look", "heights"))
    ask.add_argument("pictures", nargs="+")
    ask.add_argument("--to", required=True)
    ask.add_argument("--from", dest="spots", action="append", default=[])
    ask.add_argument("--tall")
    ask.add_argument("--tiles", default="1x1")
    ask.add_argument("--tile", type=int, default=48)
    ask.add_argument("--colors", type=int, default=24)
    ask.add_argument("--like")
    ask.add_argument("--strength", type=float, default=0.6)
    ask.add_argument("--shadow", action="store_true")
    ask.add_argument("--no-outline", action="store_true")
    ask.add_argument("--ground", type=lambda v: "#" + v.lstrip("#"), default=GRASS)
    asked = ask.parse_args()
    if asked.what != "look" and not asked.spots:
        ask.error("say where the piece is, with --from X,Y,W,H")
    if asked.what == "cut" and not asked.tall:
        ask.error("say how --tall it should be")
    {"cut": cut, "look": look, "heights": heights}[asked.what](asked)


if __name__ == "__main__":
    main()
