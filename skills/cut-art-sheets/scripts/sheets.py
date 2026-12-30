"""Turns a sheet of art into pieces for a map: finds what is on it, names and groups that, and tests how grounds join.

    python3 sheets.py look  SHEET ... --to FOLDER                what kind of sheet it is, and the sheet enlarged with its grid
    python3 sheets.py find  SHEET --list LIST.json [--id NAME]   where each thing is, and a picture with their numbers
    python3 sheets.py find  SHEET --list LIST.json --ground      only starts the list, for a sheet with nothing but ground
    python3 sheets.py name  LIST.json NAMES.txt                  puts names, looks and facings from a text into the list
    python3 sheets.py check LIST.json --to FOLDER                what is wrong with the list, and all of it by name
    python3 sheets.py join  SHEET --to FOLDER [--a2 X,Y] [--wall X,Y] [--outer X,Y --inner X,Y] [--plain X,Y,W,H]
    python3 sheets.py cut   LIST.json --to FOLDER                a picture for each thing

look     Guesses how large a tile is, and says whether dots are enlarged, soft or on a colored background. Where the guess is
         wrong, give look, find and join the right one: --tile 48.
find     Puts a box round each thing and says which are the same, mirrored, or one shape in other colors. What the list has
         already keeps its number and its name: only what is new is added.
name     The text has a line for each thing, with its number from the picture. It can be read again after every change.
             kind Seats/Sofa               the shelf for all that come after it
             3 Sofa / red / front          its name, its look, which way it faces. What has one name is one group
             3+4 Sofa / red / front        two boxes that are one thing
             6 -                           leave it out. Also many at once: 98-112 -
             7 = 5                         looks the same as 5: kept, but not listed
             8 Poster ; wall               how it stands: floor, small (walked over), flat or wall. More after a comma:
                                           tall=31 (its height on a map, with tiles of 32), mirror, stretch=across,
                                           hangs=door, solid=##/.#
             10 @ 96,0,48,96 Door / shut   its box by hand: left, top, width, height
             + @ 0,96,48,48 Stool          one that was not found
             59 Parquet ; ground           ground in whole tiles
             a2 96,144 Concrete            ground that joins up, a block of 2 by 3 tiles: its top left
             wall 0,480 Brick              a wall, 2 by 2 tiles
             edges 0,0 corners 0,192 plain 96,32 128,32 Grass
                                           3 by 3 tiles with the outer edge, 2 by 2 with the inner corners, plain middles
             # a note
check    Boxes that cut something off, names that come twice, looks and facings that don't go together, middles that show when
         they repeat. Draws everything by its name beside a person. Red below a thing is where nobody can walk.
join     Lays ground out in a pattern with every corner and edge, and marks where tiles don't meet. Without any place, all
         blocks of an A2 sheet.

Needs Python with Pillow, and no engine. Writes only what --to and --list name. Never changes a sheet.
"""
import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from itertools import groupby
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageStat

FORM = "art-sheet@1"
# Dots clearer than FAINT are nothing. Those up to FIRM are shadow, glow or glass.
FAINT = 40
FIRM = 140
BACK = (122, 126, 134)
# On how much of the line between two neighbors the drawing has to go on, for them to be one thing. See joined().
HALF = 0.6
INKS = ("#ff3b30", "#0a5cff", "#ffd60a", "#00c853", "#ff2dff", "#00e5ff", "#ff9500", "#ffffff")
FACINGS = (
    "front", "back", "left", "right", "front-left", "front-right", "back-left", "back-right", "angle", "turned", "upright",
)  # fmt: skip
STANDS = ("floor", "small", "flat", "wall")
RPG_MAKER = {
    (768, 576): "A1 (moving water) or A2 (ground) of RPG Maker",
    (768, 384): "A3 (outsides of buildings) of RPG Maker",
    (768, 720): "A4 (walls) of RPG Maker",
    (384, 768): "A5 (plain ground) of RPG Maker",
    (768, 768): "B to E (things) of RPG Maker",
}


SAID = []


def say(text):
    """Kept until the end: the pictures are saved by then, also for somebody who reads only the first lines."""
    SAID.append(str(text))


def numbers(text):
    return [int(part) for part in text.replace(" ", "").split(",")]


def font(size):
    try:
        return ImageFont.load_default(size=size)
    except (TypeError, OSError):  # an older Pillow has one size only
        return ImageFont.load_default()


# ---- the sheet ----


class Sheet:
    def __init__(self, file, tile=None):
        self.file = Path(file)
        content = self.file.read_bytes()
        self.hash = hashlib.sha256(content).hexdigest()
        with Image.open(self.file) as picture:
            self.mode = picture.format
            self.image = picture.convert("RGBA")
        self.painted = self._take_out_background()
        self.solid = self.image.getchannel("A").point(lambda v: 255 if v >= FAINT else 0)
        self.scores = {}
        self.tile = tile or self._tile()

    def _take_out_background(self):
        """Old sheets have a color where nothing is. It becomes clear here, and the file stays as it is."""
        if self.image.getchannel("A").getextrema()[0] < 255:
            return None
        w, h = self.image.size
        rim = [self.image.getpixel((x, y)) for x in range(w) for y in (0, h - 1)]
        rim += [self.image.getpixel((x, y)) for y in range(h) for x in (0, w - 1)]
        color, times = Counter(rim).most_common(1)[0]
        if times < len(rim) * 0.4:
            return None
        far = ImageChops.difference(self.image.convert("RGB"), Image.new("RGB", (w, h), color[:3]))
        r, g, b = far.split()
        self.image.putalpha(ImageChops.lighter(ImageChops.lighter(r, g), b).point(lambda v: 255 if v > 3 else 0))
        return "#%02x%02x%02x" % color[:3]

    def goes_on(self):
        """For each line between two columns, and between two rows, on how much of it the drawing goes on."""
        out = []
        for across in (True, False):
            w, h = self.image.size
            one = (0, 0, w - 1, h) if across else (0, 0, w, h - 1)
            two = (1, 0, w, h) if across else (0, 1, w, h)
            r, g, b = ImageChops.difference(self.image.crop(one).convert("RGB"), self.image.crop(two).convert("RGB")).split()
            near = ImageChops.lighter(ImageChops.lighter(r, g), b).point(lambda v: 255 if v < 28 else 0)
            both = ImageChops.multiply(self.solid.crop(one), self.solid.crop(two))
            line = ImageChops.multiply(near, both)
            line = line.resize((line.width, 1) if across else (1, line.height), Image.Resampling.BOX)
            out.append([v / 255 for v in line.tobytes()])
        return out

    def _tile(self):
        said = re.search(r"(?<!\d)(16|24|32|48|64)(?:x\1|px)?(?!\d)", self.file.stem)
        w, h = self.image.size
        if said and w % int(said[1]) == 0:
            self.why = "its name says so"
            return int(said[1])
        if (w, h) in RPG_MAKER:
            self.why = f"it is as large as {RPG_MAKER[w, h]}"
            return 48
        # Things end on the lines of the grid, so there the drawing goes on less than on the lines between them. Tiles of 64
        # are rare, and things twice as large as a tile of 32 are not: only you can say which it is.
        lines = self.goes_on()
        for size in (32, 48, 16, 24):
            if w % size or h % size or w == h == size:
                continue
            on, between = [], []
            for line in lines:
                usual = sum(line) / max(1, len(line))
                for at in range(8, len(line) + 1, 8) if usual else ():
                    (between if at % size else on).append(min(1.5, line[at - 1] / usual))
            if on and between:
                self.scores[size] = (sum(between) / len(between) - sum(on) / len(on)) * (1 if size in (32, 48) else 0.8)
        if not self.scores:
            self.why = f"nothing says so: {w} by {h} pixels"
            return 32
        size, *others = sorted(self.scores, key=self.scores.get, reverse=True)
        self.why = f"drawings end on lines {size} apart"
        near = [str(other) for other in others if self.scores[other] > 0.6 * self.scores[size]]
        if near or self.scores[size] < 0.25:
            self.why += f". That isn't sure{', ' + ' or '.join(near) + ' is close' if near else ''}: look at the lines"
        return size

    def enlarged(self):
        """How many pixels one dot is, where the sheet was made larger by a whole number."""
        for times in (8, 6, 5, 4, 3, 2):
            w, h = self.image.size
            if w % times or h % times:
                continue
            small = self.image.resize((w // times, h // times), Image.Resampling.NEAREST)
            off = ImageChops.difference(small.resize((w, h), Image.Resampling.NEAREST), self.image).convert("RGB")
            if sum(ImageStat.Stat(off).mean) < 0.6:
                return times
        return 1


def on_gray(image):
    flat = Image.new("RGBA", image.size, (*BACK, 255))
    flat.alpha_composite(image)
    return flat.convert("RGB")


def label(pen, at, text, ink="white", ground="black", size=13):
    letters = font(size)
    box = pen.textbbox(at, text, font=letters)
    pen.rectangle((box[0] - 2, box[1] - 1, box[2] + 1, box[3] + 1), fill=ground)
    pen.text(at, text, fill=ink, font=letters)


def in_parts(sheet, grid=True):
    """The sheet enlarged, in parts of a size one can look at: (picture, left, top, times)."""
    w, h = sheet.image.size
    tile = sheet.tile
    times = 3 if tile <= 24 else 2
    most = 1536 // times // tile * tile
    across, down = -(-w // most), -(-h // most)
    wide, high = (-(-w // tile // across) or 1) * tile, (-(-h // tile // down) or 1) * tile
    parts = []
    for top in range(0, h, high):
        for left in range(0, w, wide):
            part = on_gray(sheet.image.crop((left, top, min(w, left + wide), min(h, top + high))))
            part = part.resize((part.width * times, part.height * times), Image.Resampling.NEAREST)
            whole = Image.new("RGB", (part.width + 34, part.height + 18), "black")
            whole.paste(part, (34, 18))
            pen = ImageDraw.Draw(whole, "RGBA")
            every = max(1, round(48 / (tile * times))) * tile
            for x in range(0, part.width // times, tile):
                if grid:
                    pen.line((34 + x * times, 18, 34 + x * times, whole.height), fill=(255, 255, 255, 70))
                if x % every == 0:
                    pen.text((36 + x * times, 3), str(left + x), fill="white", font=font(11))
            for y in range(0, part.height // times, tile):
                if grid:
                    pen.line((34, 18 + y * times, whole.width, 18 + y * times), fill=(255, 255, 255, 70))
                pen.text((3, 20 + y * times), str(top + y), fill="white", font=font(11))
            parts.append((whole, left, top, times))
    return parts


def look(asked):
    folder = Path(asked.to)
    folder.mkdir(parents=True, exist_ok=True)
    for file in asked.files:
        sheet = Sheet(file, asked.tile)
        w, h = sheet.image.size
        whole = w * h
        alpha = sheet.image.getchannel("A").histogram()
        soft = sum(alpha[1:250])
        colors = sheet.image.getcolors(whole)
        say(f"{sheet.file.name}: {w} by {h}")
        why = "" if asked.tile else f", because {sheet.why}"
        say(f"  tiles of {sheet.tile}: {w / sheet.tile:g} across, {h / sheet.tile:g} down{why}")
        if (w, h) in RPG_MAKER and not asked.tile:
            say(f"  read it as {RPG_MAKER[w, h]}, if its look agrees")
        times = sheet.enlarged()
        if times > 1:
            say(f"  one dot is {times} by {times} pixels: shrink it to a {times}th without smoothing first")
        if sheet.painted:
            say(f"  the background is the color {sheet.painted}, and is taken as clear")
        elif alpha[0] == 0:
            say("  nothing is clear on it: ground or walls, or a background with a pattern")
        else:
            say(f"  {100 * alpha[0] // whole}% is empty, and {100 * soft / whole:.1f}% half clear: shadows, glow or soft edges")
        say(f"  {len(colors)} colors" + (", so it was resized, painted softly, or was a JPEG" if len(colors) > 2000 else ""))
        for number, (part, *_) in enumerate(in_parts(sheet), 1):
            to = folder / f"{sheet.file.stem}-{number}.png"
            part.save(to)
            say(f"  {to}")


# ---- finding things ----


def runs(row):
    at = 0
    for on, same in groupby(row):
        length = len(list(same))
        if on:
            yield at, at + length
        at += length


def patches(mask):
    """Every run of dots, with the number of the patch it hangs together with, also over a corner."""
    w, h = mask.size
    data = mask.tobytes()
    root, found, before = [], [], []

    def first(one):
        while root[one] != one:
            root[one] = root[root[one]]
            one = root[one]
        return one

    for y in range(h):
        now = []
        for left, right in runs(data[y * w : (y + 1) * w]):
            this = len(root)
            root.append(this)
            for other in before:
                if found[other][0] <= right and left <= found[other][2]:
                    root[first(this)] = first(other)
            found.append((left, y, right))
            now.append(this)
        before = now
    return [(first(this), *run) for this, run in enumerate(found)]


def brightness(dot):
    return 0.3 * dot[0] + 0.59 * dot[1] + 0.11 * dot[2]


def far(one, two):
    return max(abs(a - b) for a, b in zip(one[:3], two[:3]))


def meeting(pixels, x, y, across):
    """Whether the drawing goes on over the line before this dot: 0 for no, 1 for yes."""
    step = (lambda n: pixels[x + n, y]) if across else (lambda n: pixels[x, y + n])
    here, there = step(-1), step(0)
    jump = far(here, there)
    inside = (far(step(-2), here) + far(there, step(1))) / 2
    if jump > max(26, 1.6 * inside):
        return 0
    # Two dark outlines that lie against each other look alike, and are the ends of two things.
    dark = max(brightness(here), brightness(there))
    if dark < 70 and dark < 0.62 * min(brightness(step(-3)), brightness(step(2))):
        return 0
    return 1


def same_outline(mask, left, y, tile):
    """Whether the outline comes in at the same places above this line and below it, within one tile. Then it is one thing,
    whatever its colors do. Side by side that says nothing, since two of a kind are equally high."""
    above, below = (mask.crop((left, row, left + tile, row + 1)).getbbox() for row in (y - 1, y))
    if not above or not below or above[2] - above[0] == tile:
        return False
    return abs(above[0] - below[0]) + abs(above[2] - below[2]) <= 3


def things_on(sheet, taken=()):
    """Where each thing is: [left, top, width, height], in rows from the top.

    Every patch of dots is cut where the grid is. Then two neighbors become one again if the drawing goes on over at least
    half of the line between them. So things that only stand side by side come apart, and one that is larger stays whole.
    """
    tile, (w, h) = sheet.tile, sheet.image.size
    mask = sheet.solid.copy()
    for left, top, wide, high in taken:
        mask.paste(0, (left, top, left + wide, top + high))
    flat = on_gray(sheet.image)
    pixels = flat.load()
    parts, owner = [], {}
    for cy in range(0, h, tile):
        for cx in range(0, w, tile):
            cell = mask.crop((cx, cy, min(w, cx + tile), min(h, cy + tile)))
            if not cell.getbbox():
                continue
            at = {}
            for name, left, y, right in patches(cell):
                box = [cx + left, cy + y, cx + right, cy + y + 1, right - left]
                if name in at:
                    parts[at[name]] = around([parts[at[name]], box])
                else:
                    at[name] = len(parts)
                    parts.append(box)
                rim = y in (0, cell.height - 1)
                for x in range(left, right) if rim else {left, right - 1} & {0, cell.width - 1}:
                    owner[cx + x, cy + y] = at[name]
    clear = sheet.image.getchannel("A")
    alpha = clear.load()
    # Glass and smoke are half clear all over. Elsewhere half-clear dots are shadow, and don't make two things one.
    glass = [clear.crop(box[:4]).point(lambda v: 255 if v >= FIRM else 0).histogram()[255] < 0.3 * box[4] for box in parts]
    lines = {}
    for (x, y), one in owner.items():
        for across, other in ((True, owner.get((x - 1, y))), (False, owner.get((x, y - 1)))):
            room = 3 <= x < w - 3 if across else 3 <= y < h - 3
            if other is None or not room or (x if across else y) % tile:
                continue
            if min(alpha[x, y], alpha[(x - 1, y) if across else (x, y - 1)]) < FIRM and not (glass[one] and glass[other]):
                continue
            pair = lines.setdefault((min(one, other), max(one, other)), [0, 0, {}])
            goes = meeting(pixels, x, y, across)
            pair[0] += goes
            pair[1] += 1
            if not across:
                pair[2][x] = goes
                if same_outline(mask, x - x % tile, y, tile):
                    pair[0] += 0.6
    return in_rows(tidied(joined(parts, lines, flat.convert("L"), mask), tile), tile)


def side_by_side(flat, mask, a, b):
    """1 for two halves of one thing, such as a cabinet with a line down its middle. -1 for two of a kind. Else 0."""
    a, b = sorted((a, b))
    if a[2] == b[0] and min(a[2] - a[0], b[2] - b[0]) > 8:
        # A gable or an arch is highest where its halves meet.
        tops = [mask.crop((x, min(a[1], b[1]), x + 1, max(a[3], b[3]))).getbbox() for x in (a[2] - 8, a[2] - 1, b[0], b[0] + 7)]
        if all(tops):
            left, middle, other, right = (box[1] for box in tops)
            if abs(middle - other) <= 1 and left >= middle + 3 and right >= other + 3:
                return 1
    if a[2] != b[0] or max(abs(a[1] - b[1]), abs(a[3] - b[3]), abs(a[2] - a[0] - b[2] + b[0])) > 2:
        return 0
    wide, top, foot = min(a[2] - a[0], b[2] - b[0]), max(a[1], b[1]), min(a[3], b[3])
    left, right = flat.crop((a[2] - wide, top, a[2], foot)), flat.crop((b[0], top, b[0] + wide, foot))
    apart = lambda one, two: ImageStat.Stat(ImageChops.difference(one, two)).mean[0]
    mirrored = apart(left, turn(right))
    own = apart(left, turn(left)), apart(right, turn(right))
    if mirrored < 0.7 * min(*own, apart(left, right)):
        return 1
    # Each looks the same from left to right by itself, so each is whole.
    whole = max(own) < 0.3 * ImageStat.Stat(left).stddev[0] or max(own) < 0.8 * mirrored
    return -1 if whole else 0


def one_above_other(a, b, line):
    """Whether two boxes as wide as each other are one thing: what is at both their ends goes on from one to the other."""
    if max(abs(a[0] - b[0]), abs(a[2] - b[2])) > 2 or len(line) < 0.9 * (a[2] - a[0]):
        return False
    row = [line[x] for x in sorted(line)]
    return sum(row[1:5]) >= 3 and sum(row[-5:-1]) >= 3


def joined(parts, lines, flat, mask):
    """Neighbors that are one thing put together, the surest first, each time weighing all of the line between them."""
    box = dict(enumerate(parts))
    made_of = {i: [part] for i, part in box.items()}
    beside = {i: {} for i in box}
    for (a, b), line in lines.items():
        beside[a][b] = beside[b][a] = line

    def sure(line):
        goes, length, _ = line
        return (goes - 1.5) / length - HALF  # a short line says little

    def join(a, b):
        box[a] = around([box[a], box.pop(b)])
        made_of[a] += made_of.pop(b)
        for other, (goes, length, dots) in beside.pop(b).items():
            del beside[other][b]
            if other != a:
                was = beside[a].get(other, (0, 0, {}))
                beside[a][other] = beside[other][a] = (was[0] + goes, was[1] + length, {**was[2], **dots})

    while True:
        best, a, b = max(((sure(line), a, b) for a in beside for b, line in beside[a].items() if a < b), default=(-1, 0, 0))
        if best < 0:
            break
        goes, length, _ = beside[a][b]
        high = min(box[one][3] - box[one][1] for one in (a, b))
        filled = min(box[one][4] / ((box[one][2] - box[one][0]) * (box[one][3] - box[one][1])) for one in (a, b))
        # Panels of one wall are of a kind as well, but they fill their boxes.
        if (goes < 0.9 * length or length < 0.8 * high or filled < 0.96) and side_by_side(flat, mask, box[a], box[b]) < 0:
            del beside[a][b], beside[b][a]
        else:
            join(a, b)
    for a, b in [(a, b) for a in beside for b in beside[a] if a < b]:
        if b not in beside.get(a, {}):
            continue
        _, length, dots = beside[a][b]
        high = min(box[one][3] - box[one][1] for one in (a, b))
        halves = length > 0.6 * high and side_by_side(flat, mask, box[a], box[b]) > 0
        if halves or dots and one_above_other(box[a], box[b], dots):
            join(a, b)
    out = []
    for name, whole in box.items():
        # Two of a kind that lean on each other with all of their sides, such as benches with high ends.
        half = (whole[0] + whole[2]) / 2
        left = [part for part in made_of[name] if (part[0] + part[2]) / 2 < half]
        right = [part for part in made_of[name] if (part[0] + part[2]) / 2 >= half]
        filled = whole[4] / ((whole[2] - whole[0]) * (whole[3] - whole[1]))
        two = left and right and filled < 0.96 and side_by_side(flat, mask, around(left), around(right)) < 0
        out += [left, right] if two else [made_of[name]]
    return out


def around(boxes):
    return [
        min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes),
        sum(b[4] for b in boxes),
    ]  # fmt: skip


def gap(a, b):
    return max(a[0] - b[2], b[0] - a[2], a[1] - b[3], b[1] - a[3], 0)


def tidied(things, tile):
    """Puts small patches to what they belong to, and gives each thing its box. A thing is a list of parts here."""

    def cells(thing):
        across = lambda box: range(box[0] // tile, (box[2] - 1) // tile + 1)
        down = lambda box: range(box[1] // tile, (box[3] - 1) // tile + 1)
        return {(x, y) for box in thing for x in across(box) for y in down(box)}

    def one_thing(one, two):
        a, b = around(one), around(two)
        if (a[2] - a[0]) * (a[3] - a[1]) < (b[2] - b[0]) * (b[3] - b[1]):
            one, two, a, b = two, one, b, a
        # Within the larger one, such as a light in its frame. Within the bend of a path it is only beside it.
        over = sum(
            max(0, min(p[2], b[2]) - max(p[0], b[0])) * max(0, min(p[3], b[3]) - max(p[1], b[1])) for p in one
        )
        if over > 0.6 * (b[2] - b[0]) * (b[3] - b[1]):
            return True
        # Small things in one tile are one: a few cups, some shells. Two bottles are two.
        little = min(max(c[2] - c[0], c[3] - c[1]) for c in (a, b)) <= tile / 2
        if little and len(cells(one) | cells(two)) == 1:
            return True
        crumb = b[4] < (tile / 3) ** 2
        return crumb and (gap(a, b) <= 1 or gap(a, b) <= tile / 6 and cells(two) <= cells(one))

    things = sorted(things, key=lambda thing: -around(thing)[4])
    again = True
    while again:
        again = False
        for j in range(len(things) - 1, 0, -1):
            apart = [gap(around(things[i]), around(things[j])) for i in range(j)]
            fits = [i for i in range(j) if apart[i] <= tile and one_thing(things[i], things[j])]
            if fits:
                near = min(fits, key=lambda i: apart[i])
                things[near] = things[near] + things.pop(j)
                again = True
    return [box for box in map(around, things) if box[4] >= 6]


def in_rows(boxes, tile):
    boxes = [[l, t, r - l, b - t] for l, t, r, b, _ in boxes]
    return sorted(boxes, key=lambda b: ((b[1] + b[3] - 1) // tile, b[0], b[1]))


# ---- the list ----


def sheet_id(stem):
    name = "_".join(re.findall(r"[A-Z0-9]+", stem.upper())) or "SHEET"
    return name if len(name) > 3 else f"SHEET_{name}"


def number(thing):
    return int(thing["id"].rsplit("_", 1)[1])


def read(file):
    file = Path(file)
    listed = json.loads(file.read_text("utf-8"))
    if listed.get("schemaVersion") != FORM:
        sys.exit(f"{file}: it has no \"schemaVersion\": \"{FORM}\"")
    return listed


def write(file, listed):
    """One line for each thing, so that a change shows."""
    lines = []
    for key, value in listed.items():
        if isinstance(value, list):
            rows = ",\n".join("    " + json.dumps(one, ensure_ascii=False) for one in value)
            lines.append(f"  {json.dumps(key)}: [" + (f"\n{rows}\n  ]" if value else "]"))
        else:
            lines.append(f"  {json.dumps(key)}: {json.dumps(value, ensure_ascii=False)}")
    Path(file).write_text("{\n" + ",\n".join(lines) + "\n}\n", "utf-8")


def sheet_of(asked_list, listed):
    """The sheet a list is about: the one beside it that has the same content."""
    file = Path(asked_list)
    named = file.with_name(listed.get("file") or file.name.split(".")[0] + ".png")
    for picture in [named, *sorted(file.parent.glob("*.png"))]:
        if picture.is_file() and hashlib.sha256(picture.read_bytes()).hexdigest() == listed["picture"]:
            return Sheet(picture, listed["tile"])
    if named.is_file():
        say(f"{named.name} has changed since the list was made")
        return Sheet(named, listed["tile"])
    sys.exit(f"{file}: put the sheet it is about beside it")


def shape(sheet, at):
    left, top, wide, high = at
    return sheet.image.crop((left, top, left + wide, top + high))


def tight(sheet, at):
    """The box drawn in to what is there."""
    left, top, wide, high = at
    inside = sheet.solid.crop((left, top, left + wide, top + high)).getbbox()
    if not inside:
        return None
    return [left + inside[0], top + inside[1], inside[2] - inside[0], inside[3] - inside[1]]


def turn(picture):
    return picture.transpose(Image.Transpose.FLIP_LEFT_RIGHT)


def same_drawing(one, two):
    """How far light and dark lie in the same places, whatever the colors: 1 for all of it, 0 for none."""
    a, b = on_gray(one).convert("L"), on_gray(two).convert("L")
    (p,), (q,) = ImageStat.Stat(a).mean, ImageStat.Stat(b).mean
    apart = ImageStat.Stat(a).stddev[0] * ImageStat.Stat(b).stddev[0]
    return (255 * ImageStat.Stat(ImageChops.multiply(a, b)).mean[0] - p * q) / apart if apart else 1


def alike(sheet, things):
    """Pairs that are the same, mirrored, or one shape in other colors: (what, one, other)."""
    seen = []
    for thing in things:
        picture = shape(sheet, thing["at"])
        mask = picture.getchannel("A").point(lambda v: 255 if v >= FAINT else 0)
        clean = Image.composite(picture, Image.new("RGBA", picture.size), mask)
        seen.append((thing, clean, mask, turn(clean)))
    differ = lambda a, b: sum(ImageStat.Stat(ImageChops.difference(a, b)).mean) / len(a.getbands())
    out = []
    for i, (one, clean, mask, _) in enumerate(seen):
        for two, other, its, turned in seen[:i]:
            if abs(clean.width - other.width) > 1 or abs(clean.height - other.height) > 1:
                continue
            if clean.size != other.size:
                size = (max(clean.width, other.width), max(clean.height, other.height))
                clean_, other_, mask_, its_, turned_ = (p.crop((0, 0, *size)) for p in (clean, other, mask, its, turned))
            else:
                clean_, other_, mask_, its_, turned_ = clean, other, mask, its, turned
            here = max(0.01, ImageStat.Stat(mask_).mean[0])
            if differ(clean_, other_) < 1:
                out.append(("same", one, two))
            elif differ(clean_, turned_) < 1:
                out.append(("mirrored", one, two))
            elif differ(mask_, its_) < 0.06 * here and same_drawing(clean_, other_) > 0.6:
                out.append(("other colors", one, two))
            elif differ(mask_, turn(its_)) < 0.06 * here and same_drawing(clean_, turned_) > 0.6:
                out.append(("mirrored, in other colors", one, two))
            else:
                continue
            break
    return out


def whole_tiles(sheet, at):
    """Whether it fills whole tiles without a gap, as ground, walls and panels do."""
    if any(v % sheet.tile for v in at):
        return False
    left, top, wide, high = at
    return sheet.solid.crop((left, top, left + wide, top + high)).getextrema()[0] == 255


def find(asked):
    sheet = Sheet(asked.files[0], asked.tile)
    to = Path(asked.list)
    to.parent.mkdir(parents=True, exist_ok=True)
    if to.exists():
        listed = read(to)
        sheet = Sheet(asked.files[0], asked.tile or listed["tile"])
        if listed["picture"] != sheet.hash:
            say("the sheet has changed: what the list has keeps its place, so look whether it is still there")
            listed["picture"] = sheet.hash
    else:
        name = asked.id or sheet_id(sheet.file.stem)
        listed = {
            "schemaVersion": FORM, "id": name, "picture": sheet.hash, "file": sheet.file.name, "tile": sheet.tile,
            "things": [], "grounds": [], "joining": [],
        }  # fmt: skip
        say(f"tiles of {sheet.tile}" + ("" if asked.tile else f", because {sheet.why}"))
    taken = [one["at"] for kind in ("things", "grounds") for one in listed.get(kind, [])]
    taken += [box for one in listed.get("joining", []) for box in boxes_of(one, sheet.tile)]
    last = max([number(one) for kind in ("things", "grounds", "joining") for one in listed.get(kind, [])], default=0)
    boxes = [] if asked.ground else things_on(sheet, taken)
    fresh = [{"id": f"{listed['id']}_{last + i}", "at": at} for i, at in enumerate(boxes, 1)]
    old = len(listed["things"])
    listed["things"] += fresh
    write(to, listed)
    if asked.ground:
        say(f"{to} is ready for the names of its grounds")
        return
    say(f"{len(fresh)} things found" + (f", beside the {old} it had" if old else ""))
    for what, one, two in alike(sheet, listed["things"]):
        if what == "same" and "like" not in one and one in fresh:
            say(f"  {number(one)} is the same as {number(two)}: write {number(one)} = {number(two)}")
        elif what != "same" and one in fresh:
            say(f"  {number(one)} is {number(two)} {'' if what.startswith('mirrored') else 'in '}{what}")
    solid = [number(one) for one in fresh if whole_tiles(sheet, one["at"])]
    if solid:
        say(f"  fill whole tiles, so ground, wall or a panel: {' '.join(map(str, solid))}")
    for part, picture in enumerate(numbered(sheet, listed), 1):
        file = to.with_name(f"{to.name.split('.')[0]}-numbers-{part}.png")
        picture.save(file)
        say(f"  {file}")


def numbered(sheet, listed):
    out = []
    for whole, left, top, times in in_parts(sheet, grid=False):
        pen = ImageDraw.Draw(whole)
        spots = []
        for one in listed["things"]:
            x, y, w, h = one["at"]
            x, y = 34 + (x - left) * times, 18 + (y - top) * times
            if x + w * times <= 34 or y + h * times <= 18 or x >= whole.width or y >= whole.height or one.get("skip"):
                continue
            ink = INKS[number(one) % len(INKS)]
            pen.rectangle((x, y, x + w * times - 1, y + h * times - 1), outline=ink)
            spots.append((max(35, x + 2), max(19, y + 1), str(number(one)), ink))
        for x, y, text, ink in spots:
            label(pen, (x, y), text, ink)
        out.append(whole)
    return out


def boxes_of(one, tile):
    """The places on the sheet that a ground which joins up is made of."""
    if "block" in one:
        return [[*one["block"], 2 * tile, 3 * tile]]
    if "face" in one:
        return [[*one["face"], 2 * tile, 2 * tile]]
    return [[*at, tile, tile] for places in one["tiles"].values() for at in places]


# ---- names ----

ORDER = (
    "id", "name", "at", "stands", "kind", "group", "look", "facing", "like", "mirror", "hangs", "solid", "stretch", "tile",
)  # fmt: skip
JOINS = re.compile(r"(a2|wall|edges)\s+(\d+,\d+)(?:\s+corners\s+(\d+,\d+))?(?:\s+plain((?:\s+\d+,\d+)+))?\s+(.+)")
MANY = re.compile(r"(\d+)-(\d+)\s+-")
LINE = re.compile(r"(?P<which>\d+(?:\s*\+\s*\d+)*|\+)\s*(?:@\s*(?P<at>\d+\s*,\s*\d+\s*,\s*\d+\s*,\s*\d+))?\s*(?P<rest>.*)")


def words(text, where):
    """What a line says about a thing: its name, look and facing before the ";", and settings after it."""
    said, _, more = text.partition(";")
    parts = [part.strip() for part in said.split("/")]
    out = {}
    if len(parts) > 1 and parts[-1] in FACINGS:
        out["facing"] = parts.pop()
    if len(parts) > 2:
        sys.exit(f"{where}: a line is name / look / facing, and {parts[-1]} is none of: {', '.join(FACINGS)}")
    out["name"] = parts[0]
    if len(parts) == 2 and parts[1]:
        out["look"] = parts[1]
    for setting in filter(None, (one.strip() for one in more.split(","))):
        key, _, value = (one.strip() for one in setting.partition("="))
        if key in STANDS:
            out["stands"] = key
        elif key == "mirror":
            out["mirror"] = True
        elif key == "ground":
            out["ground"] = True
        elif key == "stretch" and value in ("across", "down", "both"):
            out["stretch"] = {way: {} for way in (("across", "down") if value == "both" else (value,))}
        elif key == "hangs" and value in ("door", "window"):
            out.update(hangs=value, stands="wall")
        elif key == "solid":
            out["solid"] = value.split("/")
        elif key in ("tile", "tall") and value.isdigit() and int(value):
            out[key] = int(value)
        else:
            sys.exit(f"{where}: {setting} is no setting")
    return out


def overlap(a, b):
    """How many dots two boxes share."""
    across, down = (min(a[i] + a[i + 2], b[i] + b[i + 2]) - max(a[i], b[i]) for i in (0, 1))
    return max(0, across) * max(0, down)


def whole(at, tile):
    """The box in whole tiles."""
    left, top = at[0] // tile * tile, at[1] // tile * tile
    return [left, top, -(-(at[0] + at[2] - left) // tile) * tile, -(-(at[1] + at[3] - top) // tile) * tile]


def name(asked):
    file, text = Path(asked.files[0]), Path(asked.files[1])
    listed = read(file)
    sheet = sheet_of(file, listed)
    tile = listed["tile"]
    things = {number(one): one for one in listed["things"]}
    grounds, joining = listed.setdefault("grounds", []), listed.setdefault("joining", [])
    last = max([*things, *(number(one) for one in (*grounds, *joining))], default=0)
    kind, count = None, 0
    # The text can be read again after a change in it: what a line has done before is only named anew.
    for row, line in enumerate(text.read_text("utf-8").splitlines(), 1):
        where = f"{text.name}, line {row}"
        line = re.sub(r"(^|\s)#(\s.*|$)", "", line).strip()
        if not line:
            continue
        if line.startswith("kind "):
            kind = line[5:].strip()
            continue
        count += 1
        if joins := JOINS.fullmatch(line):
            how, at, inner, plain, title = joins.groups()
            if how == "edges" and not inner:
                sys.exit(f"{where}: say where its corners are: edges X,Y corners X,Y Name")
            if how == "edges":
                spots = [numbers(spot) for spot in (plain or "").split()]
                place = {"tiles": by_corners(numbers(at), numbers(inner), spots, tile)}
            else:
                place = {"block" if how == "a2" else "face": numbers(at)}
            had = next((one for one in joining if all(one.get(key) == value for key, value in place.items())), None)
            if had:
                had["name"] = title
            else:
                last += 1
                joining.append({"id": f"{listed['id']}_{last}", "name": title, **place})
            continue
        if many := MANY.fullmatch(line):
            for n in range(int(many[1]), int(many[2]) + 1):
                if n in things:
                    things[n]["skip"] = True
            continue
        found = LINE.fullmatch(line)
        if not found:
            sys.exit(f"{where}: it starts with no number: {line}")
        rest, at = found["rest"].strip(), found["at"] and numbers(found["at"])
        if found["which"] == "+":
            if not at:
                sys.exit(f"{where}: say where it is: + @ left,top,width,height Name")
            here = tight(sheet, at) or sys.exit(f"{where}: nothing is there")
            places = {number(one): one["at"] for one in (*things.values(), *grounds)}
            had = next((n for n, place in places.items() if place in (at, here, whole(at, tile))), None)
            if not had:
                had = last = last + 1
                things[had] = {"id": f"{listed['id']}_{had}"}
            which = [had]
        else:
            which = [int(n) for n in re.findall(r"\d+", found["which"])]
        ground = next((one for one in grounds if number(one) == which[0]), None)
        if ground and which[0] not in things:
            ground["name"] = rest.split(";")[0].strip()
            continue
        there = [n for n in which if n in things]
        if which[0] not in there:
            sys.exit(f"{where}: there is no {which[0]}")
        thing = things[which[0]]
        if len(there) > 1:
            boxes = [[x, y, x + w, y + h, 0] for x, y, w, h in (things[n]["at"] for n in there)]
            left, top, right, foot, _ = around(boxes)
            thing["at"] = [left, top, right - left, foot - top]
            for n in there[1:]:
                del things[n]
        thing["at"] = at or thing["at"]
        for key in ("look", "facing", "like", "skip", "tile", "solid", "mirror", "hangs", "stretch", "stands"):
            thing.pop(key, None)  # the line says all of it
        if rest == "-":
            thing["skip"] = True
            continue
        if same := re.fullmatch(r"=\s*(\d+)", rest):
            other = things.get(int(same[1])) or sys.exit(f"{where}: there is no {same[1]}")
            shared = ("name", "kind", "look", "facing", "stands", "tile", "solid")
            thing.update({key: other[key] for key in shared if key in other})
            thing["like"] = other["id"]
            continue
        settings = words(rest, where)
        if settings.pop("ground", False):
            grounds.append({"id": thing["id"], "name": settings["name"], "at": whole(thing["at"], tile)})
            del things[number(thing)]
            continue
        tall = settings.pop("tall", None)
        thing.update(settings)
        if kind:
            thing["kind"] = kind
        if "stretch" in thing:
            if tall:
                sys.exit(f"{where}: what is dragged to size has to be in whole tiles. Change its height in a copy of the sheet")
            thing["at"] = whole(thing["at"], thing.get("tile", tile))
        elif at:
            thing["at"] = tight(sheet, at) or sys.exit(f"{where}: nothing is there")
        if tall:
            thing["tile"] = min(256, max(8, round(thing["at"][3] * 32 / tall)))
        thing.setdefault("stands", "floor")
    # What was found inside a ground is a part of it.
    ground = [one["at"] for one in grounds] + [box for one in joining for box in boxes_of(one, tile)]
    for n, one in list(things.items()):
        if "name" not in one and sum(overlap(one["at"], box) for box in ground) > 0.6 * one["at"][2] * one["at"][3]:
            del things[n]
    # Things with one name are looks or facings of it. One alone is a group as well: only groups have a shelf of their own.
    for one in things.values():
        if "name" in one and not one.get("skip"):
            one["group"] = one["name"]
    in_order = lambda one: {key: one[key] for key in (*ORDER, *(k for k in one if k not in ORDER)) if key in one}
    listed["things"] = [in_order(one) for _, one in sorted(things.items())]
    write(file, listed)
    unnamed = [n for n, one in sorted(things.items()) if "name" not in one and not one.get("skip")]
    say(f"{count} lines read. " + (f"No name yet: {' '.join(map(str, unnamed))}" if unnamed else "Everything has a name."))


# ---- ground that joins ----

# Which corners of a tile have the ground, clockwise from the top left, for the 3 by 3 with the outer edge and for the 2 by 2
# round a hole in it.
OUTER = (("0010", "0011", "0001"), ("0110", "1111", "1001"), ("0100", "1100", "1000"))
INNER = (("1101", "1110"), ("1011", "0111"))
# A piece of land with a hole, a bay, a neck and an islet: every corner and edge there is, but none where two pieces only
# touch at a corner, since most sheets have no tile for that.
LAND = (
    "...........",
    ".####...##.",
    ".#####.###.",
    ".##.#####..",
    ".#######...",
    "..###....#.",
    "...#..##.#.",
    "...........",
)
# The same for ground that is laid in whole tiles. Here pieces may touch at a corner.
FIELD = ("##.###..", "#..####.", ".#.##.##", "##.#..#.", "########", ".#..###.")


def by_corners(outer, inner, plain, tile):
    tiles = {}
    for (left, top), rows in ((outer, OUTER), (inner, INNER)):
        for y, row in enumerate(rows):
            for x, corners in enumerate(row):
                tiles.setdefault(corners, []).append([left + x * tile, top + y * tile])
    if plain:
        tiles["1111"] = plain
    return tiles


def quarter(block, tile, low, right, beside, above, corner):
    """A quarter of a tile of an A2 block: which one it is, and whether the ground is beside it, above or below it, and at
    its corner. Each quarter of the block is only ever used in the same quarter of a tile."""
    half = tile // 2
    middle, edge = 1 if right else 2, 3 if right else 0
    if beside and above:
        x, y = (middle, 3 if low else 4) if corner else (2 + right, low)
    elif beside:
        x, y = middle, 5 if low else 2
    elif above:
        x, y = edge, 3 if low else 4
    else:
        x, y = edge, 5 if low else 2
    return block.crop((x * half, y * half, (x + 1) * half, (y + 1) * half))


def laid_a2(sheet, at):
    """A field of the ground of a block of 2 by 3 tiles."""
    tile = sheet.tile
    block = sheet.image.crop((at[0], at[1], at[0] + 2 * tile, at[1] + 3 * tile))
    there = lambda x, y: 0 <= y < len(FIELD) and 0 <= x < len(FIELD[0]) and FIELD[y][x] == "#"
    out = Image.new("RGBA", (len(FIELD[0]) * tile, len(FIELD) * tile))
    for y, row in enumerate(FIELD):
        for x, one in enumerate(row):
            for low in (0, 1) if one == "#" else ():
                for right in (0, 1):
                    dx, dy = (1 if right else -1), (1 if low else -1)
                    part = quarter(block, tile, low, right, there(x + dx, y), there(x, y + dy), there(x + dx, y + dy))
                    out.paste(part, (x * tile + right * tile // 2, y * tile + low * tile // 2))
    return out, tile // 2


def laid_wall(sheet, at):
    """A wall 5 tiles wide and 4 high of the 2 by 2 tiles of its face, as RPG Maker lays it: edges stay, the middle repeats."""
    tile, half = sheet.tile, sheet.tile // 2
    face = sheet.image.crop((at[0], at[1], at[0] + 2 * tile, at[1] + 2 * tile))
    out = Image.new("RGBA", (5 * tile, 4 * tile))
    wide, high = 10, 8
    for y in range(high):
        for x in range(wide):
            qx = x if x == 0 else 3 if x == wide - 1 else 2 if x % 2 == 0 else 1
            qy = y if y == 0 else 3 if y == high - 1 else 2 if y % 2 == 0 else 1
            out.paste(face.crop((qx * half, qy * half, (qx + 1) * half, (qy + 1) * half)), (x * half, y * half))
    return out, half


def laid_corners(sheet, tiles):
    """The piece of land of LAND, whose dots are the corners of tiles."""
    tile = sheet.tile
    out = Image.new("RGBA", ((len(LAND[0]) - 1) * tile, (len(LAND) - 1) * tile))
    for y in range(len(LAND) - 1):
        for x in range(len(LAND[0]) - 1):
            corners = "".join("1" if LAND[b][a] == "#" else "0" for a, b in ((x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)))
            if places := tiles.get(corners):
                left, top = places[(x * 7 + y * 3) % len(places)]
                out.paste(sheet.image.crop((left, top, left + tile, top + tile)), (x * tile, y * tile))
    return out, tile


def laid_plain(sheet, at):
    left, top, wide, high = at
    piece = sheet.image.crop((left, top, left + wide, top + high))
    times = (max(3, 6 * sheet.tile // wide), max(3, 5 * sheet.tile // high))
    out = Image.new("RGBA", (wide * times[0], high * times[1]))
    for y in range(times[1]):
        for x in range(times[0]):
            out.paste(piece, (x * wide, y * high))
    return out, (wide, high)


def seams(picture, step):
    """Lines between tiles where the colors jump more than on any other line near them: (x, y, across, how much, others).
    So the gaps between planks and stones are none, unless they come where the pattern has no gap."""
    flat, alpha = on_gray(picture), picture.getchannel("A").point(lambda v: 255 if v >= 250 else 0)
    out = []
    for across in (True, False):
        move = (1, 0) if across else (0, 1)
        jumps = ImageChops.difference(flat, ImageChops.offset(flat, *move)).split()
        both = ImageChops.multiply(alpha, ImageChops.offset(alpha, *move))
        jumps = ImageChops.multiply(ImageChops.lighter(ImageChops.lighter(*jumps[:2]), jumps[2]), both)
        if not across:
            jumps, both = (one.transpose(Image.Transpose.TRANSPOSE) for one in (jumps, both))
        wide, long = step if across else step[::-1]
        reach = min(wide, 24) - 1
        for x in range(wide, jumps.width, wide):
            for y in range(0, jumps.height, long):
                box = (x - reach, y, x + reach + 1, y + long)
                size = (2 * reach + 1, 1)
                lines = jumps.crop(box).resize(size, Image.Resampling.BOX).tobytes()
                there = both.crop(box).resize(size, Image.Resampling.BOX).tobytes()
                mean = [255 * a / b if b > 85 else 0 for a, b in zip(lines, there)]
                here = mean.pop(reach)
                usual = max(mean)
                if here > 14 and here > 1.3 * usual + 3:
                    out.append((x, y, True, here, usual) if across else (y, x, False, here, usual))
    return out


def tried(sheet, title, laid):
    """A pattern of ground with its name, the seams marked beside it: (picture, how many seams)."""
    picture, step = laid
    wide, high = step = step if isinstance(step, tuple) else (step, step)
    faults = seams(picture, step)
    flat = on_gray(picture)
    times = 2 if sheet.tile <= 32 else 1
    flat = flat.resize((flat.width * times, flat.height * times), Image.Resampling.NEAREST)
    out = Image.new("RGB", (flat.width, flat.height + 18), "black")
    out.paste(flat, (0, 18))
    pen = ImageDraw.Draw(out)
    result, ink = (f"{len(faults)} seams", "#ff9500") if faults else ("joins", "white")
    pen.text((3, 3), f"{title}: {result}", fill=ink, font=font(12))
    for x, y, across, *_ in faults:
        # A mark at each end, so that the seam itself can be seen.
        a, b = x * times, y * times + 18
        for c, d in ((a, b), (a, b + high * times) if across else (a + wide * times, b)):
            pen.rectangle((c - 2, d - 2, c + 1, d + 1), fill="#ff2dff")
    return out, faults


def of_list(sheet, one):
    if "block" in one:
        return laid_a2(sheet, one["block"])
    if "face" in one:
        return laid_wall(sheet, one["face"])
    if "tiles" in one:
        return laid_corners(sheet, one["tiles"])
    return laid_plain(sheet, one["at"])


def in_rows_of(pictures, most=1540):
    """As many side by side as there is room for."""
    rows, wide = [[]], 0
    for picture in pictures:
        if rows[-1] and wide + picture.width > most:
            rows.append([])
            wide = 0
        rows[-1].append(picture)
        wide += picture.width + 8
    return rows


def beside(pictures):
    out = Image.new("RGB", (sum(p.width + 8 for p in pictures), max(p.height for p in pictures) + 8), "black")
    x = 0
    for picture in pictures:
        out.paste(picture, (x, 0))
        x += picture.width + 8
    return out


def below(pictures):
    out = Image.new("RGB", (max(p.width for p in pictures), sum(p.height for p in pictures)), "black")
    y = 0
    for picture in pictures:
        out.paste(picture, (0, y))
        y += picture.height
    return out


def pages(pictures, high=1500):
    """One below the other, in pictures of a size one can look at."""
    out, tall = [[]], 0
    for picture in pictures:
        if out[-1] and tall + picture.height > high:
            out.append([])
            tall = 0
        out[-1].append(picture)
        tall += picture.height
    return [below(page) for page in out if page]


def save(pages_, folder, stem):
    for at, page in enumerate(pages_, 1):
        page.save(folder / f"{stem}-{at}.png")
        say(folder / f"{stem}-{at}.png")


def join(asked):
    folder = Path(asked.to)
    folder.mkdir(parents=True, exist_ok=True)
    sheet = Sheet(asked.files[0], asked.tile)
    tile = sheet.tile
    tests = [(f"a2 {at}", laid_a2(sheet, numbers(at))) for at in asked.a2]
    tests += [(f"wall {at}", laid_wall(sheet, numbers(at))) for at in asked.wall]
    if len(asked.outer) != len(asked.inner):
        sys.exit("each --outer needs an --inner, in the same order")
    tests += [
        (f"outer {a} inner {b}", laid_corners(sheet, by_corners(numbers(a), numbers(b), [], tile)))
        for a, b in zip(asked.outer, asked.inner)
    ]
    tests += [(f"plain {at}", laid_plain(sheet, numbers(at))) for at in asked.plain]
    if not tests:
        for y in range(0, sheet.image.height - 3 * tile + 1, 3 * tile):
            for x in range(0, sheet.image.width - 2 * tile + 1, 2 * tile):
                if sheet.solid.crop((x, y, x + 2 * tile, y + 3 * tile)).getbbox():
                    tests.append((f"a2 {x},{y}", laid_a2(sheet, (x, y))))
    pictures = []
    for title, laid in tests:
        picture, faults = tried(sheet, title, laid)
        pictures.append(picture)
        if faults:
            *_, jump, usual = max(faults, key=lambda f: f[3])
            say(f"{title}: {len(faults)} seams, the worst jumps by {jump:.0f} where {usual:.0f} is usual")
        else:
            say(f"{title}: joins")
    save(pages([beside(row) for row in in_rows_of(pictures)]), folder, f"{sheet.file.stem}-joins")


# ---- checking the list ----


def person(tile):
    """A figure as large as people are beside this art: about a tile wide and one and a half high."""
    size = tile / 32
    figure = Image.new("RGBA", (tile, round(49 * size)))
    pen = ImageDraw.Draw(figure)
    look = {"fill": "#d8d8e8", "outline": "#2a1722"}
    spot = lambda *at: tuple(round(v * size) for v in at)
    pen.rounded_rectangle(spot(7, 34, 24, 48), 2, **look)
    pen.rounded_rectangle(spot(1, 19, 30, 37), round(5 * size), **look)
    pen.ellipse(spot(5, 0, 26, 21), **look)
    return figure


def on_the_ground(sheet, one):
    """The tiles nobody can walk on, in rows from the top, such as ["##", ".#"]. Empty for what one walks over or under."""
    if one.get("solid"):
        return one["solid"]
    if one.get("stands", "floor") != "floor":
        return []
    tile, (left, top, wide, high) = one.get("tile", sheet.tile), one["at"]
    tiles = max(1, -(-(wide - tile // 16) // tile))
    start = left + wide // 2 - tiles * tile // 2
    starts = range(start, start + tiles * tile, tile)
    foot = [sheet.solid.crop((x, top + high - tile // 2, x + tile, top + high)) for x in starts]
    some = [part.histogram()[255] > tile * tile / 17 for part in foot]
    return ["".join("#" if on or not any(some) else "." for on in some)]


def middles(sheet, one):
    """For each way a thing can be dragged: its picture, turned so that the way runs across, and where its middle is."""
    tile = one.get("tile", sheet.tile)
    for way, told in one["stretch"].items():
        first, last = (n * tile for n in told.get("ends", (1, 1)))
        picture = shape(sheet, one["at"])
        picture = picture.transpose(Image.Transpose.TRANSPOSE) if way == "down" else picture
        yield way, picture, first, picture.width - last


def longer(sheet, one):
    """The thing with its middle three times, as dragging makes it."""
    out = []
    for way, picture, first, last in middles(sheet, one):
        long = last - first
        more = Image.new("RGBA", (picture.width + 2 * long, picture.height))
        more.paste(picture, (0, 0))
        for times in (1, 2):
            more.paste(picture.crop((first, 0, last, picture.height)), (first + times * long, 0))
        more.paste(picture.crop((last, 0, picture.width, picture.height)), (last + 2 * long, 0))
        out.append(more.transpose(Image.Transpose.TRANSPOSE) if way == "down" else more)
    return out


def unlike(picture, first, last):
    """How unlike the columns are where a middle begins and where it ends, from 0 to 255: those come to lie side by side."""
    most = 0
    for off in (-2, -1, 0, 1):
        a, b = first + off, last + off
        if min(a, b) < 0 or max(a, b) >= picture.width:
            continue
        a, b = (picture.crop((x, 0, x + 1, picture.height)) for x in (a, b))
        there = ImageChops.lighter(a.getchannel("A"), b.getchannel("A")).point(lambda v: 255 if v >= FAINT else 0)
        if there.getbbox():
            r, g, b = ImageChops.difference(on_gray(a), on_gray(b)).split()
            most = max(most, ImageStat.Stat(ImageChops.lighter(ImageChops.lighter(r, g), b), there).mean[0])
    return most


def said(one):
    return " / ".join(filter(None, (one.get("name"), one.get("look"), one.get("facing"))))


def what_is_wrong(sheet, listed):
    """Faults of the list, by kind of fault."""
    things = [one for one in listed["things"] if not one.get("skip")]
    listing = [one for one in things if "like" not in one]
    out = {}
    fault = lambda kind, text: out.setdefault(kind, []).append(text)
    for one in things:
        if not one.get("name"):
            fault("no name", str(number(one)))
        elif re.search(r"\d$", one["name"]) or len(one["name"]) < 3:
            fault("a name nobody would look for", f"{number(one)} {one['name']}")
        elif "/" in one["name"] or one["name"] != one["name"].strip():
            fault("a name nobody would look for", f"{number(one)} {one['name']}")
    for (title, look, facing), many in groupby(sorted(listing, key=key), key=key):
        many = list(many)
        if title and len(many) > 1:
            fault("the same name, look and facing twice", f"{' '.join(str(number(m)) for m in many)}: {said(many[0])}")
    # Boxes: what goes on past an edge, where no other box is, was cut off.
    pixels, solid, (w, h) = on_gray(sheet.image).load(), sheet.image.getchannel("A").load(), sheet.image.size
    others = [one["at"] for list_ in ("things", "grounds") for one in listed.get(list_, [])]
    others += [box for one in listed.get("joining", []) for box in boxes_of(one, sheet.tile)]
    for one in things:
        left, top, wide, high = one["at"]
        for side, across, inside, outside in (
            ("left", True, left, left - 1), ("right", True, left + wide - 1, left + wide),
            ("top", False, top, top - 1), ("foot", False, top + high - 1, top + high),
        ):  # fmt: skip
            line = max(inside, outside)
            if not 3 <= line < (w if across else h) - 3:
                continue
            near = [(a, b, a + c, b + d) for a, b, c, d in others if (a <= outside < a + c if across else b <= outside < b + d)]
            alone = shared = 0
            for spot in range(top, top + high) if across else range(left, left + wide):
                x, y = (outside, spot) if across else (spot, outside)
                if min(solid[x, y], solid[(inside, spot) if across else (spot, inside)]) < FIRM:
                    continue
                goes = meeting(pixels, *((line, spot) if across else (spot, line)), across)
                if any(a <= x < c and b <= y < d for a, b, c, d in near):
                    shared += goes
                else:
                    alone += goes
            long = high if across else wide
            if alone > max(2, 0.04 * long):
                fault("cut off", f"{number(one)} {said(one)}: it goes on at the {side}, along {alone} dots, where no box is")
            elif shared > HALF * long:
                text = f"{number(one)} {said(one)}: at the {side}, along {shared} of {long} dots"
                fault("goes on in the box beside it", text)
    # One thing in several looks and facings.
    for title, many in groupby(sorted((o for o in listing if o.get("name")), key=lambda o: o["name"]), key=lambda o: o["name"]):
        many = list(many)
        kinds = {one.get("kind") for one in many}
        if len(kinds) > 1:
            fault("on several shelves", f"{title}: {', '.join(map(str, kinds))}")
        bare = [one for one in many if "look" not in one and "facing" not in one]
        if len(many) > 1 and len(bare) > 1:
            continue  # said above
        for facing, same in groupby(sorted(many, key=lambda o: o.get("facing", "")), key=lambda o: o.get("facing", "")):
            same = list(same)
            sizes = [(one["at"][2] / one.get("tile", 1), one["at"][3] / one.get("tile", 1)) for one in same]
            for way, word in ((0, "wide"), (1, "high")):
                least, most = min(sizes, key=lambda s: s[way]), max(sizes, key=lambda s: s[way])
                if most[way] > 1.25 * least[way] + 3:
                    a, b = same[sizes.index(least)], same[sizes.index(most)]
                    fault(
                        "looks of one thing in two sizes",
                        f"{title}: {number(a)} is {a['at'][2 + way]} {word}, {number(b)} is {b['at'][2 + way]}",
                    )
                    break
        for look, same in groupby(sorted(many, key=lambda o: o.get("look", "")), key=lambda o: o.get("look", "")):
            facing = {one.get("facing"): one for one in same if one.get("facing")}
            for one, other in (("left", "right"), ("front-left", "front-right"), ("back-left", "back-right")):
                for here, there in ((one, other), (other, one)):
                    if here in facing and there not in facing and not facing[here].get("mirror"):
                        text = f"{number(facing[here])} {said(facing[here])}: add mirror, if nothing is written on it"
                        fault("one side only", text)
    names = {number(one): one.get("name") for one in things}
    for what, one, two in alike(sheet, things):
        a, b = number(one), number(two)
        if what == "same" and "like" not in one and "like" not in two:
            fault("the same dots twice", f"{a} is {b}: write {a} = {b}")
        elif names[a] != names[b] and names[a] and names[b]:
            fault("one shape with two names", f"{a} {names[a]}, {b} {names[b]}: {what}")
    uneven = {}
    for one in things:
        if "stretch" in one:
            tile = one.get("tile", sheet.tile)
            if any(v % tile for v in one["at"][2:]):
                fault("dragged to size, but not in whole tiles", f"{number(one)} {said(one)}: {one['at']}")
                continue
            for way, picture, first, last in middles(sheet, one):
                if last <= first:
                    fault("dragged to size, but without a middle", f"{number(one)} {said(one)}, {way}")
                elif (apart := unlike(picture, first, last)) > 25:
                    uneven.setdefault((one.get("name"), one.get("facing"), way), []).append((apart, number(one)))
    for (title, facing, way), many in uneven.items():
        text = " / ".join(filter(None, (title, facing)))
        fault("a middle that shows when it repeats", f"{text}, {way}: {max(many)[0]:.0f} apart on {max(many)[1]}, 25 at most")
    return out


def key(one):
    return one.get("name") or "", one.get("look") or "", one.get("facing") or ""


def in_blocks(sheet, listed):
    """Every thing by what it is called, with a person for each shelf. With looks and facings: a row for each look."""
    times = 3 if sheet.tile <= 24 else 2 if sheet.tile <= 48 else 1
    small, head = font(12), font(14)
    measure = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    long = lambda text, letters: round(measure.textlength(text, font=letters))

    def large(picture, tile=sheet.tile, rows=()):
        """As large as it comes to stand beside a person: a thing can have a tile of its own. Red is where nobody walks."""
        by = times * sheet.tile / tile
        out = on_gray(picture).resize((round(picture.width * by), round(picture.height * by)), Image.Resampling.NEAREST)
        if not rows:
            return out
        step = times * sheet.tile
        wide = max(out.width, len(rows[0]) * step)
        whole = Image.new("RGB", (wide, out.height + 5), "#22242a")
        whole.paste(out, ((wide - out.width) // 2, 0))
        pen = ImageDraw.Draw(whole)
        for up, row in enumerate(reversed(rows)):
            for n, on in enumerate(row):
                x, y = (wide - len(row) * step) // 2 + n * step, out.height - up * step
                if on == "#" and len(rows) == 1:
                    pen.rectangle((x + 1, y + 1, x + step - 2, y + 3), fill="#ff3b30")
                elif on == "#":
                    pen.rectangle((x, y - step, x + step - 1, y - 1), outline="#ff3b30")
        return whole

    def block(title, rows):
        """Rows of pictures with a text below each, and each column as wide as its widest."""
        room = lambda cell: max(cell[0].width, long(cell[1], small)) + 8
        columns = [max(room(row[i]) for row in rows if i < len(row)) for i in range(max(map(len, rows)))]
        high = [max(picture.height for picture, _ in row) for row in rows]
        out = Image.new("RGB", (max(sum(columns), long(title, head)) + 8, sum(high) + 20 * len(rows) + 22), "#22242a")
        pen, y = ImageDraw.Draw(out), 20
        pen.text((4, 2), title, fill="#ffd60a", font=head)
        for row, tall in zip(rows, high):
            x = 4
            for (picture, text), wide in zip(row, columns):
                out.paste(picture, (x, y + tall - picture.height))
                pen.text((x, y + tall + 2), text, fill="white", font=small)
                x += wide
            y += tall + 20
        return out

    things = [one for one in listed["things"] if not one.get("skip") and "like" not in one]
    shelf = lambda one: one.get("kind") or "No shelf yet"
    shelves = []
    for kind, many in groupby(sorted(things, key=lambda o: (shelf(o), o.get("name") or "~")), key=shelf):
        blocks = [block("", [[(large(person(sheet.tile)), "a person")]])]
        for title, same in groupby(many, key=lambda o: o.get("name") or "No name yet"):
            looks = {}
            for one in same:
                looks.setdefault(one.get("look", ""), []).append(one)
            rows = []
            for look, sides in looks.items():
                row = []
                for one in sorted(sides, key=lambda o: FACINGS.index(o["facing"]) if o.get("facing") in FACINGS else -1):
                    picture, tile, foot = shape(sheet, one["at"]), one.get("tile", sheet.tile), on_the_ground(sheet, one)
                    text = " / ".join(filter(None, (f"{number(one)} {look}", one.get("facing"))))
                    row.append((large(picture, tile, foot), text))
                    if one.get("mirror"):
                        row.append((large(turn(picture), tile, [line[::-1] for line in foot]), "mirrored"))
                    if "stretch" in one:
                        row += [(large(more, tile), "longer") for more in longer(sheet, one)]
                rows.append(row)
            if max(map(len, rows)) == 1 or len(rows) == 1:  # only looks, or only facings: one after the other
                cells, rows, wide = [cell for row in rows for cell in row], [[]], 0
                for cell in cells:
                    step = max(cell[0].width, long(cell[1], small)) + 8
                    if rows[-1] and wide + step > 1500:
                        rows.append([])
                        wide = 0
                    rows[-1].append(cell)
                    wide += step
            blocks.append(block(title, rows))
        first, *others = [beside(row) for row in in_rows_of(blocks)]
        top = Image.new("RGB", (max(first.width, 400), first.height + 24), "black")
        top.paste(first, (0, 24))
        ImageDraw.Draw(top).text((4, 4), kind, fill="white", font=font(15))
        shelves += [top, *others]
    return pages(shelves)


def check(asked):
    file, folder = Path(asked.files[0]), Path(asked.to)
    folder.mkdir(parents=True, exist_ok=True)
    listed = read(file)
    sheet = sheet_of(file, listed)
    things = [one for one in listed["things"] if not one.get("skip")]
    names = {one.get("name") for one in things if one.get("name")}
    left_out, copies = sum(bool(one.get("skip")) for one in listed["things"]), sum("like" in one for one in things)
    say(f"{len(things)} things under {len(names)} name{'s' * (len(names) != 1)}, {copies} of them copies. {left_out} left out")
    faults = what_is_wrong(sheet, listed)
    for kind, many in faults.items():
        say(f"{kind}: {len(many)}")
        if kind == "no name":
            many = [" ".join(many)]
        for text in many[:12]:
            say(f"  {text}")
        if len(many) > 12:
            say(f"  and {len(many) - 12} more")
    if not faults:
        say("nothing wrong that can be measured. Now look at the pictures")
    stem = file.name.split(".")[0]
    save(in_blocks(sheet, listed), folder, f"{stem}-by-name")
    grounds = []
    for one in [*listed.get("grounds", []), *listed.get("joining", [])]:
        picture, found = tried(sheet, f"{number(one)} {one.get('name', '')}", of_list(sheet, one))
        grounds.append(picture)
        if found:
            say(f"ground {number(one)} {one.get('name', '')}: {len(found)} seams")
    if grounds:
        save(pages([beside(row) for row in in_rows_of(grounds)]), folder, f"{stem}-grounds")


def cut(asked):
    """A picture for each thing, named from what it is to how it differs: seats-sofa-red-front.png"""
    file, folder = Path(asked.files[0]), Path(asked.to)
    listed = read(file)
    sheet = sheet_of(file, listed)
    folder.mkdir(parents=True, exist_ok=True)
    used, count = Counter(), 0
    for one in listed["things"]:
        if one.get("skip") or "like" in one:
            continue
        shelf = (one.get("kind") or "").split("/")[0]
        words_ = (shelf, one.get("name") or str(number(one)), one.get("look"), one.get("facing"))
        slug = "-".join(re.findall(r"[a-z0-9]+", " ".join(filter(None, words_)).lower()))
        used[slug] += 1
        shape(sheet, one["at"]).save(folder / (slug + (f"-{used[slug]}" if used[slug] > 1 else "") + ".png"))
        count += 1
    say(f"{count} pictures in {folder}")


def main():
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ask.add_argument("what", choices=("look", "find", "name", "check", "join", "cut"))
    ask.add_argument("files", nargs="+")
    ask.add_argument("--to")
    ask.add_argument("--list")
    ask.add_argument("--id")
    ask.add_argument("--tile", type=int)
    ask.add_argument("--ground", action="store_true")
    for kind in ("a2", "wall", "outer", "inner", "plain"):
        ask.add_argument(f"--{kind}", action="append", default=[])
    asked = ask.parse_args()
    if asked.what in ("look", "check", "join", "cut") and not asked.to:
        ask.error(f"{asked.what} needs --to")
    if asked.what == "find" and not asked.list:
        ask.error("find needs --list")
    if asked.what == "name" and len(asked.files) != 2:
        ask.error("name needs a list and a text with names")
    try:
        {"look": look, "find": find, "name": name, "check": check, "join": join, "cut": cut}[asked.what](asked)
    finally:
        if SAID:
            print("\n".join(SAID))


if __name__ == "__main__":
    main()
