"""Puts names on pictures, and pictures side by side. The other scripts call this one.

    python3 pictures.py label <picture> '<[{"name": ..., "x": ..., "y": ...}]>'
    python3 pictures.py sheet <picture to make> <scale> '<[{"name": ..., "file": ..., "row": <starts one>}]>'
"""
import json
import re
import sys

from PIL import Image, ImageDraw

TILE = 32
LINE = 11
# How tall and wide people are drawn in LPC art, in pixels.
TALL, WIDE = 49, 22


def lines_of(name, longest=22):
    """A long name takes several lines, parted at its dashes."""
    lines, line = [], ""
    for word in re.findall("^[^_-]+|[_-][^_-]*", name):
        if line and len(line) + len(word) > longest:
            lines.append(line)
            line = ""
        line += word
    return [*lines, line]


def write(pen, name, x, y):
    for i, text in enumerate(lines_of(name)):
        at = (x, y + i * LINE)
        pen.rectangle(pen.textbbox(at, text), fill="black")
        pen.text(at, text, fill="white")


def person(pen, x, y):
    """A figure as tall as people are, to compare pieces with. Its feet are at the bottom of the tile."""
    left, top = x * TILE + (TILE - WIDE) // 2, (y + 1) * TILE - TALL
    look = {"fill": "#d8d8e8", "outline": "black"}
    pen.rounded_rectangle((left + 5, top + 34, left + WIDE - 6, top + TALL - 1), 2, **look)
    pen.rounded_rectangle((left, top + 19, left + WIDE - 1, top + 37), 5, **look)
    pen.ellipse((left + 1, top, left + WIDE - 2, top + 21), **look)


def label(file, spots):
    """Writes each name below its spot, given in tiles. A spot without a name gets a person."""
    picture = Image.open(file).convert("RGB")
    pen = ImageDraw.Draw(picture)
    for spot in spots:
        if spot.get("name"):
            write(pen, spot["name"], spot["x"] * TILE, spot["y"] * TILE + 2)
        else:
            person(pen, spot["x"], spot["y"])
    picture.save(file)


def sheet(to, scale, rooms, wide=1900, gap=12):
    """All pictures at one scale, in rows, each with its name below."""
    spots, (x, y, deep) = [], (0, 0, 0)
    for room in rooms:
        picture = Image.open(room["file"]).convert("RGB")
        if scale != 1:
            size = (round(picture.width * scale), round(picture.height * scale))
            picture = picture.resize(size, Image.Resampling.LANCZOS)
        if x and (room.get("row") or x + picture.width > wide):
            x, y, deep = 0, y + deep + gap, 0
        spots.append((picture, room["name"], x, y))
        x += picture.width + gap
        deep = max(deep, picture.height + LINE * len(lines_of(room["name"])) + 4)
    whole = Image.new("RGB", (max(x + p.width for p, _, x, _ in spots), y + deep))
    pen = ImageDraw.Draw(whole)
    for picture, name, x, y in spots:
        whole.paste(picture, (x, y))
        write(pen, name, x, y + picture.height + 2)
    whole.save(to)


if __name__ == "__main__":
    what, file, *given = sys.argv[1:]
    if what == "label":
        label(file, json.loads(given[0]))
    else:
        sheet(file, float(given[0]), json.loads(given[1]))
