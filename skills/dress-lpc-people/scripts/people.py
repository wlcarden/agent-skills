"""Draws people put together from the character parts of the Universal LPC library, and says what is wrong with them.

    python3 people.py show LOOKS.json --library FOLDER --out FOLDER [--only NAME,NAME] [--moves walk,sit,run]
                      [--ground PICTURE] [--against OTHER.json] [--own FOLDER]
    python3 people.py parts KIND --library FOLDER --to PICTURE.png [--body female] [--skin brown] [--color white]
    python3 people.py credits LOOKS.json --library FOLDER
    python3 people.py follow DRAWING.png --library FOLDER --to FOLDER [--body child]
    python3 people.py piece FOLDER --library FOLDER [--body female] [--like PART] [--colors 6]

show     Each person from all four sides, the whole cast by day, at night, in gray and as black shapes, and what stands out:
         parts nobody drew for that body or that move, parts hardly anybody sees, clothes in the color of the skin,
         covered eyes, and who looks most like whom. --moves also draws every frame of these moves, once as it is and
         once with bare skin in bright green, so that gaps show. --against sets each beside the same name in another file.
parts    Every part of a kind on a person, with its name, the moves it lacks and its licenses. Names alone deceive.
credits  Everybody who drew what these people wear, with licenses and links.
follow   Makes every move of something worn on the head from four drawings of it: from behind, from the left, from the
         front and from the right, one below the other, 64 by 256 dots. The head keeps its shape in every move.
piece    Looks over the sheets of a new piece (walk.png, sit.png and so on in one folder): what is missing, soft edges,
         too many colors, empty frames. With --like, a piece of the same cut that has every move, also the frames in
         which the new one lies over an arm or slips.

LOOKS.json: {"baker": {"body": "female", "skin": "brown", "eyes": "brown", "wear": {"legs_pants": "white"}}}
A part's name is the name of its file in sheet_definitions. Looks as Manytowns saves them are read too.

Needs Python with Pillow, and a copy of the library, which is large:
    git clone --depth 1 https://github.com/LiberatedPixelCup/Universal-LPC-Spritesheet-Character-Generator
"""
import argparse
import json
import sys
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageStat

SIZE = 64
BACK, LEFT, FRONT, RIGHT = range(4)
SIDES = ("back", "left", "front", "right")
MOVES = ("walk", "sit", "run", "emote", "slash", "thrust", "spellcast", "shoot", "hurt")
HEADS = {
    "male": "heads_human_male",
    "female": "heads_human_female",
    "muscular": "heads_human_male",
    "teen": "heads_human_male_small",
    "pregnant": "heads_human_female",
    "child": "heads_human_child",
}
# The three shades that eyes are drawn in.
EYES = {(0x29, 0x3D, 0x4B), (0x51, 0x87, 0xB3), (0x50, 0xD4, 0xEC), (0x2A, 0x3C, 0x49), (0x56, 0x86, 0xAE), (0x57, 0xCE, 0xE4)}
GRASS, NIGHT, BANDS = (92, 112, 66), (92, 98, 140), 4
BARE = (60, 255, 60)
INK, PAPER, RED = (30, 30, 36), (238, 236, 230), (190, 30, 30)
CLOTHES = ("clothes", "legs", "dress", "overalls", "chainmail", "armour")
HAIR, HATS, GLASSES = ("hair", "updo", "ponytail"), ("hat", "bandana"), ("facial_eyes", "facial_left", "facial_right", "visor")
# With fewer dots than this nobody sees a part. Colors closer than this look the same.
SEEN, NEAR = 12, 0.075


class Wrong(Exception):
    """Something in the looks that cannot be drawn."""


# ---- the library ----


class Library:
    def __init__(self, *folders):
        self.files, self.palettes = {}, {}
        for folder in map(Path, filter(None, folders)):
            if not (folder / "sheet_definitions").is_dir():
                raise Wrong(f"{folder} has no sheet_definitions: is it a copy of the library?")
            for file in (folder / "sheet_definitions").rglob("*.json"):
                if not file.name.startswith("meta_"):
                    self.files[file.stem] = (folder, file)
            for file in (folder / "palette_definitions").rglob("*_*.json"):
                if not file.name.startswith("meta_"):
                    material, version = file.stem.split("_", 1)
                    self.palettes[material, version] = json.loads(file.read_text())

    @lru_cache(maxsize=None)
    def part(self, name):
        if name not in self.files:
            near = [one for one in self.files if name.split("_")[-1] in one][:6]
            raise Wrong(f"the library has no part called {name}" + (f": {', '.join(near)}?" if near else ""))
        return json.loads(self.files[name][1].read_text())

    def layers(self, name, body):
        """Where a part's pictures are for this body: how far in front, and in which folder. A muscular body has few
        clothes of its own, and wears those of the male one."""
        found = [
            layer
            for key, layer in self.part(name).items()
            if key.startswith("layer_") and not layer.get("is_mask") and not layer.get("custom_animation")
        ]
        for one in (body, "male") if body == "muscular" else (body,):
            if found and all(layer.get(one) for layer in found):
                return [(layer.get("zPos", 50), layer[one]) for layer in found]
        return None

    def bodies(self, name):
        return [body for body in HEADS if self.layers(name, body)]

    def recolors(self, part):
        """Which palettes a part's colors come from. A few parts have a second color, such as the eyes of a head."""
        found = part.get("recolors") or {}
        found = [found] if "material" in found else [one for _, one in sorted(found.items())]
        # "ulpc" is a list of this material's own colors, "cloth.ulpc" one of another material's.
        named = [(one, [tuple(name.split(".", 1)) if "." in name else (one["material"], name) for name in one["palettes"]]) for one in found]
        return [(one.get("type_name"), [self.palettes[name] for name in names if name in self.palettes]) for one, names in named]

    def colors(self, name):
        part = self.part(name)
        found = list(part.get("variants") or [])
        for kind, palettes in self.recolors(part)[:1]:
            found += [color for palette in palettes for color in palette if color not in found]
        return list(dict.fromkeys(color.replace("_", " ") for color in found))

    @lru_cache(maxsize=4096)
    def sheet(self, name, prefix, move, color, eyes):
        """One picture with every frame of a move, or nothing if nobody drew it."""
        folder, part = self.files[name][0], self.part(name)
        place = folder / "spritesheets" / prefix.rstrip("/")
        for file in (place / move / f"{color}.png", place / move / f"{color.replace(' ', '_')}.png"):
            if file.is_file():
                return opened(file)
        if not (place / f"{move}.png").is_file():
            return None
        sheet, there, swap = opened(place / f"{move}.png"), None, {}
        for kind, palettes in self.recolors(part):
            wanted = {None: color, "eyes": eyes}.get(kind)
            palette = next((one for one in palettes if wanted in map(spaced, one)), None)
            if palette:
                there = there or {c[:3] for _, c in sheet.getcolors(1 << 20) if c[3]}
                drawn = max(palette, key=lambda one: len({rgb(shade) for shade in palette[one]} & there))
                target = next(shades for one, shades in palette.items() if spaced(one) == wanted)
                swap.update(zip(map(rgb, palette[drawn]), map(rgb, target)))
        return swapped(sheet, swap) if swap else sheet


def spaced(color):
    return color.replace("_", " ")


def opened(file):
    with Image.open(file) as picture:
        return picture.convert("RGBA")


def rgb(text):
    return tuple(int(text.lstrip("#")[at : at + 2], 16) for at in (0, 2, 4))


def swapped(sheet, colors):
    """The same picture with some of its colors exchanged."""
    data = bytearray(sheet.tobytes())
    for at in range(0, len(data), 4):
        new = colors.get(tuple(data[at : at + 3])) if data[at + 3] else None
        if new:
            data[at : at + 3] = bytes(new)
    return Image.frombytes("RGBA", sheet.size, bytes(data))


# ---- people ----


class Person:
    def __init__(self, library, name, look):
        self.library, self.name = library, name
        self.body = look.get("body") or look.get("body_type") or look.get("bodyType") or "male"
        self.skin = spaced(look.get("skin") or look.get("skinTint") or "light")
        wear = look.get("wear") or {one["stem"]: one.get("color") or "" for one in (look.get("layers") or {}).values() if one}
        self.eyes = look.get("eyes") or next((color for part, color in wear.items() if part == "eye_color"), None)
        if self.eyes and "eye_color" in library.files:
            wear = {**wear, "eye_color": self.eyes}
        if self.body not in HEADS:
            raise Wrong(f"{name}: there is no body called {self.body}, only {', '.join(HEADS)}")
        self.head = next((part for part in wear if self.kind(part) == "head"), look.get("head") or HEADS[self.body])
        self.wear = {"body": self.skin, self.head: self.skin, **{part: spaced(color) for part, color in wear.items()}}
        self.faults = []
        for part in list(self.wear):
            definition = library.part(part)
            if definition.get("match_body_color"):
                self.wear[part] = self.skin
            if not library.layers(part, self.body):
                self.faults.append(f"{part} is not drawn for {self.body}, only for {', '.join(library.bodies(part)) or 'its own frames'}")
                del self.wear[part]
            elif library.colors(part) and not self.is_drawn_in(part, self.wear[part]):
                self.faults.append(f"{part} has no {self.wear[part] or 'color given'}: {', '.join(library.colors(part))}")
                self.wear[part] = library.colors(part)[0]
        self.missing = {}

    def is_drawn_in(self, part, color):
        """The list of colors leaves some out that are there."""
        folder, _ = self.library.files[part]
        place = folder / "spritesheets" / self.filled(part, self.library.layers(part, self.body)[0][1]) / "walk"
        return color in self.library.colors(part) or (place / f"{color.replace(' ', '_')}.png").is_file()

    def kind(self, part):
        return self.library.part(part).get("type_name", part)

    def layers(self, move):
        """What they have on in this move, from the back to the front: part and sheet."""
        found = []
        for part, color in self.wear.items():
            drawn = []
            for z, prefix in self.library.layers(part, self.body):
                if "${" in prefix:
                    prefix = self.filled(part, prefix)
                sheet = self.library.sheet(part, prefix, move, color, self.eyes)
                if sheet:
                    drawn.append((z, part, sheet))
            if not drawn and part not in self.missing.setdefault(move, []):
                self.missing[move].append(part)
            found += drawn
        return sorted(found, key=lambda layer: layer[0])

    def filled(self, part, prefix):
        """Faces and eyes are drawn for each head."""
        names = {key.lower(): value for key, value in (self.library.part(part).get("replace_in_path") or {}).get("head", {}).items()}
        plain = "child" if self.body == "child" else self.head.split("_")[2] if self.head.count("_") > 1 else "male"
        head = names.get(self.head.removeprefix("heads_").lower(), plain)
        return prefix.replace("${head}", head).replace("${expression}", "default")

    @lru_cache(maxsize=None)
    def frames(self, move, plain=False):
        """Rows of frames, one row for each side. With `plain`, their body is one bright color."""
        layers = self.layers(move)
        if not layers:
            return []
        wide, high = layers[0][2].size
        whole = Image.new("RGBA", (wide, high))
        for _, part, sheet in layers:
            if sheet.size != (wide, high):
                continue
            if part == "body" and (plain or self.undressed(move)):
                sheet = Image.merge("RGBA", (*(Image.new("L", sheet.size, value) for value in BARE), sheet.getchannel("A")))
            whole.alpha_composite(sheet)
        return [[cell(whole, column, row) for column in range(wide // SIZE)] for row in range(high // SIZE)]

    def undressed(self, move):
        """Whether clothes they wear were never drawn for this move. Then no skin is shown for the body either."""
        return any(self.kind(part) in CLOTHES for part in self.missing.get(move, []))

    def standing(self, side):
        return self.frames("walk")[side][0]


def cell(sheet, column, row):
    return sheet.crop((column * SIZE, row * SIZE, (column + 1) * SIZE, (row + 1) * SIZE))


def people_in(file, library, only=None):
    looks = json.loads(Path(file).read_text())
    chosen = only.split(",") if only else looks
    unknown = [name for name in chosen if name not in looks]
    if unknown:
        raise Wrong(f"{file} has nobody called {', '.join(unknown)}")
    return [Person(library, name, looks[name]) for name in chosen]


# ---- what stands out ----


@lru_cache(maxsize=None)
def lab(color):
    """OKLab, in which equal steps look equal."""
    r, g, b = ((v / 255 / 12.92) if v <= 10 else ((v / 255 + 0.055) / 1.055) ** 2.4 for v in color)
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    return (
        0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
        1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
        0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s,
    )


def dots(picture):
    """Every dot that is really there: where, and its color."""
    wide = picture.width
    data = picture.tobytes()
    return {(at // 4 % wide, at // 4 // wide): tuple(data[at : at + 3]) for at in range(0, len(data), 4) if data[at + 3] > 130}


def middle(colors):
    """The color a part has on the whole: its darkest quarter is outline and does not count."""
    found = sorted(map(lab, colors))
    found = found[len(found) // 4 :]
    return tuple(sum(color[band] for color in found) / len(found) for band in range(3))


def apart(one, other):
    return sum((a - b) ** 2 for a, b in zip(one, other)) ** 0.5


def on_top(person, side):
    """Which part shows at each dot when they stand, and how many dots each part has there itself."""
    top, own = {}, {}
    for _, part, sheet in person.layers("walk"):
        there = dots(cell(sheet, 0, side))
        own.setdefault(part, set()).update(there)
        top.update(dict.fromkeys(there, part))
    return top, own


def faults(person):
    """What can be measured on somebody who stands still."""
    found = list(person.faults)
    library, views = person.library, {side: on_top(person, side) for side in (FRONT, LEFT, BACK)}
    shown = {part: max(sum(one == part for one in top.values()) for top, _ in views.values()) for part in person.wear}
    for part, count in shown.items():
        if part not in ("body", "eye_color") and count < SEEN:
            hidden = max(len(own.get(part, ())) for _, own in views.values()) >= SEEN
            found.append(f"{part}: {count} dots show, " + ("the rest is covered" if hidden else "too few to see"))
    bare = sum(part == "body" for part in views[FRONT][0].values())
    if bare > 330:
        found.append(f"half undressed: {bare} dots of the bare body show")
    top, own = views[FRONT]
    sheets = {part: sheet for _, part, sheet in person.layers("walk")}
    skin = middle(dots(cell(sheets["body"], 0, FRONT)).values())
    for part, color in person.wear.items():
        is_skin = library.part(part).get("match_body_color") or part == "eye_color"
        if part in sheets and not is_skin and shown[part] >= SEEN * 3:
            there = dots(cell(sheets[part], 0, FRONT)) or dots(cell(sheets[part], 0, BACK))
            mean = middle(there.values()) if there else skin
            is_white = mean[0] > 0.6 and max(map(abs, mean[1:])) < 0.03
            if there and not is_white and apart(mean, skin) < NEAR - (person.kind(part) in HAIR) * 0.01:
                looks = "from afar they have none" if person.kind(part) in HAIR else "from afar it looks bare"
                found.append(f"{part} in {color} is nearly the color of {person.skin} skin: {looks}")
    eyes = {spot for spot, color in dots(cell(library_head(person), 0, FRONT)).items() if color in EYES}
    covers = [top.get(spot) for spot in eyes if top.get(spot) not in (person.head, "eye_color")]
    covers = [part for part in covers if person.kind(part) not in GLASSES]
    if len(covers) > len(eyes) / 3:
        found.append(f"{covers[0]} covers {len(covers)} of the {len(eyes)} dots of the eyes")
    hats, hair = ([part for part in person.wear if person.kind(part) in kinds] for kinds in (HATS, HAIR))
    rim = {}
    for hat in hats:
        for x, y in own.get(hat, ()):
            rim[x] = min(y, rim.get(x, SIZE))
    long = {part for part in person.wear if person.kind(part) == "legs" and max((y for _, y in own.get(part, [(0, 0)])), default=0) >= 58}
    boots = {part: own.get(part, set()) for part in person.wear if person.kind(part) == "shoes"}
    for part, there in boots.items():
        for skirt in long:
            if sum(top[spot] == part for spot in there & own[skirt]) > 40:
                found.append(f"{part} is drawn over {skirt}, which then looks like trousers: take shoes, which go under it")
    above = [part for (x, y), part in top.items() if part in hair and y < rim.get(x, 0)]
    for spot, part in top.items():
        if not any((spot[0] + x, spot[1] + y) in top for x in (-1, 0, 1) for y in (-1, 0, 1) if x or y):
            found.append(f"{part} has a loose dot at {spot[0]}, {spot[1]} of the frame")
    if len(above) >= 6:
        found.append(f"{above[0]} sticks out above {hats[0]} ({len(above)} dots)")
    return found


def library_head(person):
    """Their head as the library draws it, with its own eyes."""
    prefix = person.library.layers(person.head, person.body)[0][1]
    return person.library.sheet(person.head, prefix, "walk", person.skin, None)


@lru_cache(maxsize=None)
def as_lab(person, side):
    """How they look from one side as a picture of brightness and color, with the head and chest apart from the rest."""
    there = dots(person.standing(side))
    picture = Image.new("RGB", (SIZE, SIZE), (0, 128, 128))
    for spot, color in there.items():
        l, a, b = lab(color)
        picture.putpixel(spot, (round(l * 255), round(128 + a * 320), round(128 + b * 320)))
    mask = Image.new("L", (SIZE, SIZE))
    for spot in there:
        mask.putpixel(spot, 255)
    return picture, mask


def alike(one, other):
    """How much two people look like each other from the front and the back: 0 is the same. Head and chest count twice,
    because that is where people look."""
    total = 0
    for side in (FRONT, BACK):
        (a, inside), (b, there) = as_lab(one, side), as_lab(other, side)
        differs = ImageChops.difference(a, b)
        both = ImageChops.lighter(inside, there)
        for box, weight in (((0, 0, SIZE, 44), 2), ((0, 44, SIZE, SIZE), 1)):
            part = ImageStat.Stat(differs.crop(box), both.crop(box))
            total += weight * sum(part.mean) / 255
    return total / 6


# ---- pictures ----


def ground(size, picture=None):
    out = Image.new("RGB", size, GRASS)
    if picture:
        tile = opened(picture).convert("RGB")
        tile = tile.resize((tile.width * 2, tile.height * 2), Image.Resampling.NEAREST)
        for x in range(0, size[0], tile.width):
            for y in range(0, size[1], tile.height):
                out.paste(tile, (x, y))
    return out


def put(page, frame, x, y, times=2):
    """A frame on a page, larger, without the empty space round it."""
    frame = frame.resize((SIZE * times, SIZE * times), Image.Resampling.NEAREST)
    page.paste(frame, (x, y), frame)


def cast_picture(people, notes, picture=None, across=4, titles=None):
    """Everybody from the front, both sides and the back."""
    wide, high = 4 * 84 + 20, 128 + 16
    rows = -(-len(people) // across)
    page = Image.new("RGB", (min(across, len(people)) * wide, rows * high), PAPER)
    draw = ImageDraw.Draw(page)
    for at, person in enumerate(people):
        x, y = at % across * wide, at // across * high
        page.paste(ground((wide - 8, high - 18), picture), (x, y + 16))
        title = titles[at] if titles else person.name + (" (!)" if notes.get(person.name) else "")
        draw.text((x + 2, y + 2), title, fill=INK)
        for place, side in enumerate((FRONT, LEFT, BACK, RIGHT)):
            put(page, person.standing(side), x + place * 84 - 16, y + 14)
    return page


def crowd_picture(people, picture=None):
    """The cast side by side as in the game, then at night, in gray, and as black shapes."""
    across = min(12, len(people))
    rows = -(-len(people) // across)
    wide, high = across * 80 + 48, rows * 124 + 12
    page = Image.new("RGB", (wide, high * BANDS), (214, 212, 204))
    day = ground((wide, high), picture)
    for at, person in enumerate(people):
        spot = (at % across * 80, at // across * 124)
        put(day, person.standing(FRONT), *spot)
        shape = Image.merge("RGBA", (*[Image.new("L", (SIZE, SIZE), 20)] * 3, person.standing(FRONT).getchannel("A")))
        put(page, shape, spot[0], spot[1] + 3 * high)
    page.paste(day, (0, 0))
    page.paste(ImageChops.multiply(day, Image.new("RGB", day.size, NIGHT)), (0, high))
    page.paste(day.convert("L").convert("RGB"), (0, 2 * high))
    return page


def move_picture(person, move):
    """Every frame of a move from all sides, and again with the bare skin of the body in one bright color."""
    plain, bare = person.frames(move), person.frames(move, True)
    count, wide, high = len(plain[0]), 96, 116
    page = ground((count * wide * 2 + 24, len(plain) * high))
    for row, frames in enumerate(plain):
        for column, frame in enumerate(frames):
            put(page, frame, column * wide - 16, row * high - 10)
            put(page, bare[row][column], (count + column) * wide + 8, row * high - 10)
    return page


def gaps(person, move):
    """Frames that show far more of the bare body than the same side does when they stand."""
    found = []
    still = [sum(color == BARE for color in dots(row[0]).values()) for row in person.frames("walk", True)]
    for row, frames in enumerate(person.frames(move, True)):
        side = FRONT if len(person.frames(move)) == 1 else row
        counts = [sum(color == BARE for color in dots(frame).values()) for frame in frames]
        more = [str(at + 1) for at, count in enumerate(counts) if count > still[side] * 1.5 + 30]
        if more:
            found.append(f"{move}, {SIDES[side]}: much bare skin in frame {', '.join(more)} ({max(counts)} dots, {still[side]} standing)")
    return found


# ---- commands ----


def show(args):
    library = Library(args.library, args.own)
    people = people_in(args.looks, library, args.only)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    moves = args.moves.split(",") if args.moves else []
    notes = {person.name: faults(person) for person in people}
    for person in people:
        lacking = {}
        for move in MOVES[1:]:
            person.layers(move)
            for part in person.missing.get(move, []):
                lacking.setdefault(part, []).append(move)
        for part, without in lacking.items():
            who = f"the {person.body} body" if part == "body" else part
            notes[person.name].append(f"{who} is not drawn for {', '.join(without)}")
        for move in moves:
            if not person.frames(move):
                notes[person.name].append(f"nobody drew {move} for {person.body}")
                continue
            move_picture(person, move).save(out / f"{slug(person.name)}-{move}.png")
            if not person.undressed(move):
                notes[person.name] += gaps(person, move)
    cast_picture(people, notes, args.ground).save(out / "people.png")
    crowd_picture(people, args.ground).save(out / "crowd.png")
    for name, found in notes.items():
        print(f"{name}: " + ("nothing" if not found else ""))
        for one in found:
            print(f"  {one}")
    pairs = sorted((alike(a, b), a.name, b.name) for at, a in enumerate(people) for b in people[at + 1 :])
    if pairs:
        print("most alike (0 is the same, 0.15 is another shirt on the same person):")
        for score, one, other in pairs[:5]:
            print(f"  {score:.2f} {one} and {other}")
    if args.against:
        before = {person.name: person for person in people_in(args.against, library)}
        shared = [person for person in people if person.name in before]
        titles = [f"{person.name}, {when}" for person in shared for when in ("before", "after")]
        page = cast_picture([one for person in shared for one in (before[person.name], person)], {}, args.ground, 4, titles)
        page.save(out / "before-after.png")
        old, new = (crowd_picture(cast, args.ground) for cast in (list(before.values()), people))
        page = Image.new("RGB", (max(old.width, new.width), (old.height + new.height) // BANDS + 8), PAPER)
        page.paste(old.crop((0, 0, old.width, old.height // BANDS)), (0, 0))
        page.paste(new.crop((0, 0, new.width, new.height // BANDS)), (0, old.height // BANDS + 8))
        page.save(out / "crowd-before-after.png")
    print(f"look at {out / 'people.png'} and {out / 'crowd.png'}")


def slug(name):
    return "".join(letter if letter.isalnum() else "-" for letter in name.lower())


def parts(args):
    library = Library(args.library, args.own)
    kinds = sorted({library.part(name).get("type_name", "") for name in library.files})
    names = sorted(name for name in library.files if library.part(name).get("type_name") == args.kind)
    if not names:
        raise Wrong(f"no kind of part is called {args.kind}. There are: {', '.join(kinds)}")
    base = {"torso_clothes_longsleeve": "gray", "legs_pants": "charcoal", "feet_shoes_basic": "black"}
    base = {part: color for part, color in base.items() if library.part(part).get("type_name") != args.kind}
    drawn, notes = [], {}
    for name in names:
        if not library.layers(name, args.body):
            print(f"{name}: not for {args.body}, only {', '.join(library.bodies(name)) or 'in frames of its own size'}")
            continue
        colors = library.colors(name)
        color = args.color if args.color in colors else colors[0] if colors else ""
        person = Person(library, name, {"body": args.body, "skin": args.skin, "wear": {**base, name: color}})
        for move in MOVES[1:]:
            person.layers(move)
        lacks = [move for move, missing in person.missing.items() if name in missing]
        licenses = sorted({one for credit in library.part(name).get("credits", []) for one in credit.get("licenses", [])})
        print(f"{name}: " + (f"lacks {', '.join(lacks)}; " if lacks else "") + ", ".join(licenses))
        drawn.append(person)
    cast_picture(drawn, notes, args.ground, 4).save(args.to)
    print(f"{len(drawn)} drawn in {args.to}")


def credits(args):
    library = Library(args.library, args.own)
    found = {}
    for person in people_in(args.looks, library, args.only):
        for part in person.wear:
            for _, prefix in library.layers(part, person.body):
                place = person.filled(part, prefix).strip("/")
                fitting = [one for one in library.part(part).get("credits", []) if within(place, one["file"])]
                for credit in fitting or library.part(part).get("credits", []):
                    found.setdefault((part, credit["file"]), credit)
    for (part, file), credit in sorted(found.items()):
        print(f"{part} ({file})\n  by {', '.join(credit['authors'])}\n  {', '.join(credit['licenses'])}")
        for url in credit.get("urls", []):
            print(f"  {url}")
    bare = sorted({part for (part, _), one in found.items() if all("GPL" in license for license in one["licenses"])})
    if bare:
        print(f"only under the GPL: {', '.join(bare)}")


def head_path(library, body, move):
    """Where the head is in each frame of a move, against standing and looking the same way."""
    head = HEADS[body]
    prefix = library.layers(head, body)[0][1]
    still, sheet = (library.sheet(head, prefix, one, "light", None) for one in ("walk", move))
    if not sheet:
        return None
    rows = sheet.height // SIZE
    return [
        [way(dots(cell(still, 0, FRONT if rows == 1 else row)), dots(cell(sheet, column, row))) for column in range(sheet.width // SIZE)]
        for row in range(rows)
    ]


def way(still, there):
    """How far one drawing has to move to lie on another, and what share of its dots is then the same."""
    left, top, right, bottom = (pick(spot[at] for spot in there) - pick(spot[at] for spot in still) for pick in (min, max) for at in (0, 1))
    tries = [(x, y) for x in range(min(left, right) - 1, max(left, right) + 2) for y in range(min(top, bottom) - 1, max(top, bottom) + 2)]
    return max((sum(there.get((x + i, y + j)) == color for (x, y), color in still.items()) / len(still), (i, j)) for i, j in tries)[::-1]


def follow(args):
    library, drawing = Library(args.library, args.own), opened(args.looks)
    if drawing.size != (SIZE, 4 * SIZE):
        raise Wrong("the drawing has to be 64 by 256 dots: from behind, from the left, from the front, from the right")
    Path(args.to).mkdir(parents=True, exist_ok=True)
    for move in MOVES:
        path = head_path(library, args.body, move)
        if not path:
            print(f"{move}: nobody drew this head for it")
            continue
        sheet, turned = Image.new("RGBA", (len(path[0]) * SIZE, len(path) * SIZE)), []
        for row, steps in enumerate(path):
            still = cell(drawing, 0, FRONT if len(path) == 1 else row)
            for column, (by, same) in enumerate(steps):
                if same < 0.85:
                    turned.append(f"{SIDES[FRONT if len(path) == 1 else row]} {column + 1}")
                frame = Image.new("RGBA", (SIZE, SIZE))
                frame.paste(still, by)
                sheet.paste(frame, (column * SIZE, row * SIZE))
        sheet.save(Path(args.to) / f"{move}.png")
        print(f"{move}: {len(path[0])} frames" + (f". The head is covered or turned in {', '.join(turned)}: look there" if turned else ""))


def piece(args):
    """What can be measured on the sheets of a new piece. How it looks is for the eyes: see `show --own`."""
    library, folder = Library(args.library, args.own), Path(args.looks)
    if not (folder / "walk.png").is_file():
        raise Wrong(f"there is no {folder / 'walk.png'}")
    if args.like and not library.layers(args.like, args.body):
        raise Wrong(f"{args.like} is not drawn for {args.body}")
    usual = {}
    for move in MOVES:
        guide = args.like or "body"
        prefix, color = library.layers(guide, args.body)[0][1], (library.colors(guide) or [""])[0] if args.like else "light"
        guide = library.sheet(guide, prefix, move, color, None)
        if not guide:
            continue
        if not (folder / f"{move}.png").is_file():
            print(f"{move}: missing")
            continue
        sheet, found = opened(folder / f"{move}.png"), []
        if sheet.size != guide.size:
            print(f"{move}: {sheet.width} by {sheet.height} dots instead of {guide.width} by {guide.height}")
            continue
        soft = sum(sheet.getchannel("A").histogram()[1:255])
        colors = {color[:3] for _, color in sheet.getcolors(1 << 20) if color[3]}
        found += [f"{soft} dots are half see-through"] if soft else []
        found += [f"{len(colors)} colors, not {args.colors}"] if len(colors) > args.colors else []
        notes = {}
        for row in range(sheet.height // SIZE):
            side = FRONT if sheet.height == SIZE else row
            for column in range(sheet.width // SIZE):
                there, near = set(dots(cell(sheet, column, row))), set(dots(cell(guide, column, row)))
                # Without a piece to follow, all that can be said is whether it stays on the body.
                counts = {"lies over what should be free": len(there - near), "covers too little": len(near - there)}
                if not args.like:
                    counts = {"is off the body": len(there - {(x + i, y + j) for x, y in near for i in (-2, 0, 2) for j in (-2, 0, 2)})}
                counts["has nothing drawn"] = 99 if near and not there else 0
                for what, count in counts.items():
                    more = count - usual.setdefault((side, what), count)
                    if more > 8 and (there or what == "has nothing drawn"):
                        notes.setdefault(what, []).append((more, f"{SIDES[side]} {column + 1}"))
        for what, frames in notes.items():
            count = "1 frame" if len(frames) == 1 else f"{len(frames)} frames"
            found.append(f"{what} in {count}, most in {max(frames)[1]}" + ("" if max(frames)[0] == 99 else f" ({max(frames)[0]} dots)"))
        print(f"{move}: " + ("; ".join(found) or "nothing"))


def within(place, file):
    file = file.removesuffix(".png").strip("/")
    return place == file or place.startswith(file + "/") or file.startswith(place + "/")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(required=True)
    for name, run in (("show", show), ("parts", parts), ("credits", credits), ("follow", follow), ("piece", piece)):
        command = commands.add_parser(name)
        command.set_defaults(run=run)
        command.add_argument("kind" if name == "parts" else "looks")
        command.add_argument("--library", required=True)
        command.add_argument("--own")
        command.add_argument("--ground")
        command.add_argument("--only")
        if name == "show":
            command.add_argument("--out", required=True)
            command.add_argument("--moves")
            command.add_argument("--against")
        if name in ("parts", "follow"):
            command.add_argument("--to", required=True)
        if name in ("parts", "follow", "piece"):
            command.add_argument("--body", default="male", choices=HEADS)
        if name == "piece":
            command.add_argument("--colors", type=int, default=6)
            command.add_argument("--like")
        if name == "parts":
            command.add_argument("--skin", default="light")
            command.add_argument("--color", default="maroon")
    args = parser.parse_args()
    try:
        args.run(args)
    except Wrong as wrong:
        sys.exit(str(wrong))


if __name__ == "__main__":
    main()
