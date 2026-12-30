---
name: pixel-art-scout
description: Find and judge outside pixel art (itch.io, OpenGameArt) to fill a gap in a game's art, or vet a pack the user links or posts, by look, license and fit. Not for drawing new art.
---

# Pixel art scout

Fill holes in a game's pixel art from outside packs, or judge a pack the user sends. The answer is a short ranked list
with a verdict each, never a pile of links. The user buys, downloads and messages artists; nothing goes in a game until
they pick it.

## 1. Know the game first

Look in the project's notes, memory and docs for these. Ask only for what is missing and would change the answer.

- **Gap:** the things needed, in plain nouns ("gas pump, water tank"). Check the game's own art list first; it may be
  there already.
- **Grid and size:** tile size (often 32 px), how tall a person and a door are.
- **Angle:** top-down with a visible top face, straight front view, or side view.
- **Look:** palette, outlines, clean or worn. Pick one existing piece as the reference picture.
- **Setting limits:** what must never appear (for a wasteland: working modern electronics, for example).
- **Who gets the files:** only a game we host, or copies that others download, host or read in a public repository. This
  decides which licenses pass.

## 2. Search

- Start with web search limited to `itch.io`, then `opengameart.org`. Use the nouns, the tile size and "top-down pixel
  art". Try synonyms and the wider set the thing belongs to ("industrial props", "camping", "garage").
- itch.io refuses automated fetching and shows a human check when many pages open at once. OpenGameArt's robots.txt asks
  Claude's tools to stay out. So never script, crawl or get round either site. Give the user ready-made links to browse
  instead:
  - itch.io: `https://itch.io/game-assets/tag-32x32/tag-post-apocalyptic` (swap or add `/tag-...`; `/free` after
    `game-assets` for free ones; `/top-rated` also works)
  - OpenGameArt: `https://opengameart.org/art-search-advanced?keys=WORDS&field_art_type_tid[]=9` (9 is 2D art; add
    `&field_art_licenses_tid[]=N`: CC0 4, CC BY 4.0 17981, CC BY 3.0 2, CC BY-SA 4.0 17982, CC BY-SA 3.0 3, OGA-BY
    3.0 10310)
- When the user names an itch.io page and a browser on their computer is connected, open that page there, one at a time.
  If it can't be opened, ask for the zip or a screenshot. Leave a human check to the user.
- When one pack fits well, look at the artist's other packs: one style across many sets beats a mix. Check whether a
  bundle repeats packs already owned.

## 3. Judge each pack

See the art before giving a verdict. If only search text was seen, say so and call it a lead.

1. **Pixel size.** 16 px art doubled has pixels twice as big as 32 px art and looks wrong beside it.
2. **Angle and scale.** Same angle as the game? Do doors, beds and chairs fit its people?
3. **Style.** Real pixel art, or smooth art shrunk? Outlines and brightness beside the reference? Can a recolor fix it?
4. **Content.** How many pieces fill the gap, and how many break the setting?
5. **License**, below.
6. **AI.** itch.io pages list an "AI Disclosure" under More information. Report it; whether it is all right is the
   user's call.

### License

Read the terms on the page and in the zip. They can differ, and a license file can be empty. Quote no more than a few
words.

| Terms                                                | Game we host                                  | Copies others get, public repository           |
| ---------------------------------------------------- | --------------------------------------------- | ---------------------------------------------- |
| CC0                                                  | yes                                           | yes                                            |
| CC BY, OGA-BY                                        | yes, with credit                              | yes, with credit                               |
| CC BY-SA, GPL                                        | with credit; read the share-alike terms first | same, and changed art stays under that license |
| "Use in games, don't redistribute" (most paid packs) | yes                                           | no, and never in git history                   |
| Nothing stated                                       | ask the artist first                          | no                                             |
| Noncommercial                                        | only if the game never earns money            | no                                             |

- A rule against AI use: don't edit, trace or feed that art to any AI tool, this one included, until the artist says
  yes. No answer means no.
- Never copy or trace a pack that was turned down. Drawing our own version of the same real object is fine.
- This is a reading of the terms, not legal advice. Say when a term is unclear.

## 4. Check the files

Once the user has posted a pack, save the script below outside the pack's folder and run it with `python3 -I`. It needs
Pillow. It prints the license files, picture sizes, pixel step (2 means doubled art) and pictures that may not be clean
pixel art, and writes one sheet at real size with the reference first. Look at the sheet at its real size: the script
can't see angle, scale or style. Its warnings are hints, not verdicts.

```python
"""Check a pixel art pack: python3 -I check_pack.py PACK(zip or folder) OUT_DIR [--ref REFERENCE.png] [--bg 3a3a2e]"""
import argparse, io, re, zipfile
from collections import Counter
from pathlib import Path
from PIL import Image, ImageDraw

p = argparse.ArgumentParser()
p.add_argument("pack", type=Path); p.add_argument("out", type=Path)
p.add_argument("--ref", type=Path); p.add_argument("--bg", default="3a3a2e")
a = p.parse_args(); a.out.mkdir(parents=True, exist_ok=True)

def files():
    if a.pack.is_dir():
        for f in sorted(a.pack.rglob("*")):
            if f.is_file(): yield str(f.relative_to(a.pack)), f.read_bytes
    else:
        z = zipfile.ZipFile(a.pack)
        for n in sorted(z.namelist()):
            if not n.endswith("/") and "__MACOSX" not in n: yield n, lambda n=n: z.read(n)

def step(im):
    """How many screen pixels make one drawn pixel (1 = drawn at this size)."""
    im = im.crop(im.getbbox() or (0, 0, 1, 1))
    for k in range(8, 1, -1):
        for ox in range(k):  # the crop can start part way through a drawn pixel only on padding
            w, h = (im.width - ox) // k * k, im.height // k * k
            if w < 4 * k or h < 4 * k: continue
            part = im.crop((ox, 0, ox + w, h))
            if part.resize((w // k, h // k), 0).resize((w, h), 0).tobytes() == part.tobytes(): return k
    return 1

rows, texts = [], []
for name, read in files():
    low = name.lower()
    if re.search(r"licen[cs]e|read.?me|credit|terms", low) and low.endswith((".txt", ".md", ".rtf", ".html")):
        texts.append((name, read().decode("utf-8", "replace").strip()))
    if not low.endswith((".png", ".gif", ".webp")): continue
    im = Image.open(io.BytesIO(read())).convert("RGBA")
    small = im if im.width * im.height < 4_000_000 else im.crop((0, 0, 2000, 2000))
    box = small.getbbox()
    if not box: continue
    alpha = small.getchannel("A").histogram(); solid = sum(alpha[1:])
    # Colors are counted in 64 px squares, so a big sheet of clean pieces isn't marked down.
    most = max(len(small.crop((x, y, x + 64, y + 64)).getcolors(4096) or [0] * 4097)
               for y in range(box[1], box[3], 64) for x in range(box[0], box[2], 64))
    rows.append((name, im, step(small), most, sum(alpha[1:255]) / solid))

print("LICENSE FILES:", ", ".join(f"{n} ({len(t)} characters)" for n, t in texts) or "none in the pack")
for n, t in texts: print(f"--- {n}\n{t[:1500]}")
print(f"PICTURES: {len(rows)}")
print("sizes:", Counter(r[1].size for r in rows).most_common(6))
print("drawn-pixel step:", Counter(r[2] for r in rows).most_common())
odd = [r for r in rows if r[3] > 200 or r[4] > 0.15]
print(f"maybe not clean pixel art (over 200 colors in 64 px, or soft edges): {len(odd)}", [r[0] for r in odd[:8]])

# One sheet, everything at its real size, the reference first.
bg = tuple(int(a.bg[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
show = ([("REFERENCE", Image.open(a.ref).convert("RGBA"))] if a.ref else []) + [(r[0].rsplit("/", 1)[-1], r[1]) for r in rows[:300]]
W, x, y, line, spots = 1400, 8, 8, 0, []
for n, im in show:
    if im.width > W - 16: im = im.crop((0, 0, W - 16, im.height))
    im = im.crop((0, 0, im.width, min(im.height, 900)))
    w = max(im.width, 60)
    if x + w > W - 8: x, y, line = 8, y + line + 22, 0
    spots.append((n, im, x, y)); x += w + 10; line = max(line, im.height)
sheet = Image.new("RGBA", (W, min(y + line + 24, 6000)), bg); d = ImageDraw.Draw(sheet)
for n, im, x, y in spots:
    if y < 6000:
        sheet.alpha_composite(im.crop((0, 0, im.width, min(im.height, 6000 - y))), (x, y))
        d.text((x, y + im.height + 2), n[:max(9, im.width // 6)], fill=(230, 220, 190, 255))
sheet.save(a.out / "sheet.png"); print("sheet:", a.out / "sheet.png")
```

Then place two or three pieces in a real scene of the game beside its people, and show that picture. A pack that looks
good on its page can still fail here.

## 5. Report

Lead with the pick. For each pack: name with link, one-line verdict (**add**, **buy**, **ask the artist first**, **ideas
only**, **skip**), the reason, price and which games it may go in. Say what was not seen.

If nothing fits, say so and offer the other way: draw our own, or rebuild the piece from parts of a pack whose license
allows it.

Keep one running shortlist for the project, grouped by: free to use now, would need a license change, have to buy, ideas
only. Check it before judging a pack, so nothing is judged twice, and add every new verdict with its date. Prices and
sales change.

For an accepted pack, record the artist, link, license and date for the credits. Keep the original zip in the project's
private files.

If the artist must be asked, draft a short, plain message for the user to send: who they are, what the game is, how the
files would be used, and the one question.
