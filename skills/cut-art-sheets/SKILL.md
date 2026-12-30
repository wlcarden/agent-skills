---
name: cut-art-sheets
description: Turn a sheet of pixel art into pieces people can find - cut, name, group looks and facings, set size and what is solid, test grounds that join. Use for a new pack or tileset. Not for finding packs.
---

# Cut art sheets

A sheet is one picture with a hundred things on it. What people work with is the list you make of it: what each thing is
called, how large it is, where one can walk, and which others are the same thing in another color. Cut and numbered by a
program, a pack is a heap from "Tile B 1" to "Tile B 110". Five bought packs that we sorted had 2,900 things on them.
They turned out to be 640, in several looks and facings. One in seven was a double, and seven in ten needed another size
beside our people.

This is for sheets in rows and columns: LPC, RPG Maker, and most of what is sold for top-down games. It comes with a
script that finds what is on a sheet, checks your list, and lays out ground to see whether it joins. For finding a pack,
use `pixel-art-scout`. For edges, colors and shadows of what you cut, use `fit-lpc-pieces`.

## Order of work

1. Read the license and write it down, before any work. The table is in `fit-lpc-pieces`. Keep the file as it came.
2. Look at the sheet enlarged, with its grid. Say what kind it is, and how large a tile is.
3. Decide what you take, and leave the rest out.
4. Put a box round each thing, by script first and then by hand.
5. Name and group. Then size, how it stands, and what is solid.
6. Lay out each ground with all its corners before it goes on a map.
7. Look at everything by its name, beside a person. Change it. Plan on two or three rounds.
8. Use a handful in a real place, before you begin the next sheet.

## What kind of sheet it is

| You see                                          | It is                                                          |
| ------------------------------------------------ | -------------------------------------------------------------- |
| 768 by 768, things apart from each other         | things for RPG Maker (B to E), tiles of 48                     |
| 768 by 576, blocks of 2 by 3 tiles               | ground that joins (A2), or water in several steps (A1)         |
| 768 by 720, blocks of 2 by 3 and of 2 by 2       | walls (A4): the tops of 2 by 3, below them the faces of 2 by 2 |
| 768 by 384, or 384 by 768, all of it filled      | outsides of buildings (A3), or plain ground (A5)               |
| 3 by 3 tiles with a soft edge, 2 by 2 beside it  | ground that joins by corners, as LPC has it                    |
| The same thing in a row, each a little different | steps of a movement. That is one thing, not eight looks        |
| A small stack of colors                          | the palette. Not a thing                                       |

- **How large is a tile?** Its name often says so, or the size of the whole sheet. Else look at the lines: they run
  between things, not through them. On 307 sheets and parts of sheets with tiles of 32 and 48 the script was right 280
  times, and said that it wasn't sure the other 27. Tiles of 16 look like 32 where everything is two tiles large: ask
  how tall people are in that pack.
- **One dot is 2 by 2 pixels:** shrink the sheet by that whole number, without smoothing, before anything else.
- **A color where nothing is:** take out exactly that color, not what is near it.
- **A gap of a pixel or two between tiles:** take the gaps out first, or each box is further off than the last.
- **Thousands of colors, and edges that are half clear:** it was painted softly or resized. One bought sheet had 161,916
  colors. Cut it all the same, and give each piece hard edges and few colors afterwards.

## What to take

- Take what the game needs and what you know at game size. A sheet is not a list of duties.
- Leave out people in another style than yours, palettes, names of makers, and what you can't recognize.
- Of two that look the same, list one. Don't delete the other: maps that have it keep it.
- What only makes sense with something else is a part. Some sofas seen from the side have their near arm apart, so that
  it can be drawn over whoever sits there. That is "Sofa arm", on a shelf for parts, not one more sofa. If your game
  can't draw it there, put the two together in a copy of the sheet.

## Boxes

A box is what somebody would pick up as one thing.

- It goes from the highest dot to the lowest, with the shadow. The lowest dot is where the thing stands, so nothing
  below its foot belongs in it: not the skirting board beside a door.
- Two that are drawn touching: one box if nobody will ever want them apart, such as a booth and its table. Two if
  somebody will: two bars side by side, a rug and the door next to it.
- Whole tiles only for what has to join: ground, walls, panels, counters in a row, and what is dragged to size.
  Everything else gets a box drawn in to its dots.
- What the drawing does at the edge tells you. If it goes on where no box is, you cut something off.

The script cuts at the grid, and puts neighbors together again where the drawing goes on over most of the line between
them. On 23 sheets with 2,370 boxes that people had checked it had 94% of them. What it gets wrong, on every sheet anew:
walls with doors and pictures on them, two things of the same brown that touch, two alike that lean on each other, smoke
and light that go to the neighbor, a dark line that falls just between two tiles. Set those by hand, before you name
anything.

## Names

- **Call it what somebody would type who looks for it:** couch, fridge, trash can. The test is one word. Would it come
  up?
- From broad to narrow, in three fields: the name `Sofa`, the look `red`, the facing `front`. Not "Red sofa front 2".
- One word for one thing in the whole game. Look what is there before you name: a keg beside forty barrels is never
  found.
- No numbers, no "new" or "final", no maker, no pack. Where only a number tells two apart, look again: they are the
  same, or you haven't said yet what the difference is.
- **Beside the name, each piece has an id that never changes.** Maps know it by that. Names and shelves may change every
  week. Cut a sheet afresh, and its things may get other ids and vanish from maps, so add to the list and never start
  over.

## Looks and facings

| The difference                                       | It is                             |
| ---------------------------------------------------- | --------------------------------- |
| Color, material, rust, dirt, damage, snow            | a look                            |
| What is in it or on it: empty, full, with a candle   | a look                            |
| Open, shut, lit, broken                              | a look, for the door too          |
| Seen from the front, the back, a side, a corner      | a facing                          |
| Longer, with the same ends                           | one thing that is dragged to size |
| Another outline and another use: a stool and a chair | two things. A shelf can hold both |
| Other dots here and there, that nobody sees          | the same thing: list one of them  |

- **Join more than feels right.** Somebody who wants a mug takes any of forty and then chooses. Two entries for one
  thing cost everybody who looks. Ask: would who wanted this one be glad to be shown that one? Then they are one. In our
  packs one name in ten had ten looks or more, cans, mugs, shoes and shells, and those were two fifths of all things. Do
  them first.
- The facing says where the thing looks, not where you stand. A sofa with its back at the left edge of the picture faces
  right.
- Make a table, a row for each look and a column for each facing. Gaps show at once. Every look needs the same facings,
  or the bench by the wall can't be blue.
- Mirror a missing side, if nothing is written on it, no hand or handle is on one side only for a reason, and its light
  comes from above. Letters never. A missing back has to be drawn.
- Each facing has its own box and stands on its own tiles. A bench is three wide and one deep from the front, one wide
  and three deep from the end. All are drawn at one scale: from a corner a thing is as tall as from the front.
- The plain one has no look. What has none is what people get first.

## Shelves

Two levels, by what people do with it: `Seats/Sofa`, `Storage/Barrel`, `Bar/Counter`. In our five packs that came to
about five names on each. Not by pack, maker or color. Ground and walls are no things: they belong where people paint
ground. What people come looking for as a kind gets a shelf however small it is, such as maps or signs.

## Size

- Set the height beside a person, for each thing by itself. On one bought sheet a gun was longer than a person is tall,
  and a gaming chip as large as a head. The table of heights is in `fit-lpc-pieces`.
- All looks and facings of one thing get one scale. Set one, then the rest.
- What stands in a row keeps its width in whole tiles: counters, shelves, fences. A counter made a fifth larger stands
  on two tiles, and leaves a gap to the next.
- Small things may be larger than life, so that people see them: 8 to 16 pixels. Not more.
- Never larger than it was drawn, except by whole numbers. Look for a larger copy from the maker first. If there is
  none, let a program for enlarging drawings make it four times as large, then shrink that once, with hard edges and few
  colors.

## What people bump into

| It stands | For                                         | Solid                             |
| --------- | ------------------------------------------- | --------------------------------- |
| floor     | furniture, trees, crates                    | the lowest row, where its foot is |
| small     | cups, papers, shells, a bottle on the floor | nothing. People walk over it      |
| flat      | rugs, puddles, cracks, stairs               | nothing, and people stand on it   |
| wall      | pictures, lamps, windows, doors             | nothing. The wall is              |

- Solid is where it stands, not what you see. A cabinet two tiles tall stands on one row, and people walk behind it.
- **What is deep stands on more rows:** a booth, a stage, a pool table, a bed, a car. With one row, people walk through
  its back half. No program can tell how deep a drawing is meant to be, so go through these yourself.
- A tree stands on its trunk, an umbrella on its pole. What stands at a slant has gaps in its rows.
- Too much that is solid makes rooms with walls nobody sees. In doubt, let people pass.

## Ground that joins

| How it is laid out            | Tiles          | What to know                                                               |
| ----------------------------- | -------------- | -------------------------------------------------------------------------- |
| Plain                         | 1 or more      | only the middle. It ends where a tile ends                                 |
| Block of 2 by 3 (RPG Maker)   | 6, in quarters | the top right tile has the inner corners, the lower four the rest          |
| By corners (LPC, most others) | 13 to 16       | the edge runs through the middle of tiles, so it needs half a tile of room |
| By edges and corners          | 47             | everything is drawn, so all of it can be wrong                             |

- **Lay each out before you use it**, with a hole, a bay, a strip one tile wide and an island. Faults sit at inner
  corners, and nobody sees those on the sheet. Of 50 grounds on two bought sheets the script marked 35. Most of those we
  enlarged had a line half a tile long at each inner corner, and one had corners of another pattern. All nine on a free
  LPC sheet joined.
- The mend is small. Make the inner corner from the middle, and keep only the dots of the edge right at the corner.
  Where the corners belong to another pattern, use the middle as plain ground, or leave it.
- **Then look from far away.** Eyes find what is special and see it come again. The ground is the plain tile. Those with
  a tuft or a stone are for one place in ten at most, laid by hand. A free sheet has three tiles of sand in a row, with
  more and more spots. Laid as they are, they make stripes.
- An edge has one ground on each side. Grass drawn on dirt ends in dirt, whatever it lies on. Only a clear edge fits
  all.
- Two that meet differ in brightness, or nobody sees the path.

## Things that are dragged to size

Fences, counters, tables, benches and sofas need no ten lengths: their ends stay, and the middle comes again and again.
Its box is whole tiles, with at least one between the ends.

- **What repeats is exactly as long as a tile, from seam to seam.** On a free sofa the cushions were 29 pixels wide, and
  the longer sofa had two lines at each seam. We took three columns from the last cushion and gave them to the middle
  one. Then the seams were 32 apart, and it can be as long as anybody wants.
- What is there once can't be in the middle: a drawer, a stain, a lamp. The third drawer looks like a mistake.
- Do it for all looks of a thing, or its color can't be changed without its length.
- If it needs another size as well, resize it in a copy of the sheet first, so that it is in whole tiles again.

## Light and small things

- Lit and unlit are looks of one lamp. Say which things give light, for whoever builds the rooms. A glow that is painted
  on comes off: the game makes its own.
- The shadow is in the box, but nobody stands on it. If it is painted in a solid color, `fit-lpc-pieces` takes it out.
- Several cups or shells in one tile are one thing. Two bottles are two.

## Check it

- [ ] The license is written down, and the sheet is as it came.
- [ ] Nothing is called by a number. Somebody who hasn't seen the sheet finds five things by one word each.
- [ ] No name comes twice with the same look and facing. No picture has two names.
- [ ] Each thing has its gaps filled or explained: every look from every side.
- [ ] Beside a person each has the size you would expect, and all looks of it the same.
- [ ] What is deep stands on more than one row.
- [ ] Each ground was laid out with inner corners, and looked at from far away.
- [ ] What is dragged to size was looked at longer than it was drawn.
- [ ] Ids are the ones from last time.

Common faults:

| You see                                         | Do this                                       |
| ----------------------------------------------- | --------------------------------------------- |
| A wall, a rug and two doors in one piece        | give each a box by hand                       |
| A hat without a head, a sofa without its foot   | the box ends at the tile. Join the two halves |
| Forty kinds of can                              | one can, with looks                           |
| People walk through the back of a booth         | two rows are solid                            |
| Nobody can cross the room, and nothing is there | cups and papers are small, not floor          |
| Short lines on a floor, at the inner corners    | make those corners from the middle            |
| Stripes or dots in a row on a meadow            | plain tile for the ground, the others by hand |
| A fence with double posts                       | the middle isn't as long as a tile            |
| A crisp thing beside a blurred one              | cut it from the largest copy, resize once     |

## Scripts

`scripts/sheets.py` needs Python with Pillow, and no game. If you only have this text, get it with
`git clone --depth 1 https://github.com/wlcarden/agent-skills`.

```bash
S=<folder of this skill>/scripts/sheets.py
python3 $S look bar.png --to /tmp/look                       # what kind it is, and the sheet enlarged with its grid
python3 $S find bar.png --list bar.json --id BAR             # boxes, and bar-numbers-1.png with a number on each
python3 $S name bar.json bar-names.txt                       # your names, from a text like the one below
python3 $S check bar.json --to /tmp/bar                      # what is wrong, and all of it by name beside a person
python3 $S join floors.png --to /tmp/floors                  # every ground of an A2 sheet laid out, bad seams marked
python3 $S cut bar.json --to pieces                          # a picture for each: seats-sofa-red-front.png
```

```
kind Seats/Sofa                        # the shelf for all that follow
1 Sofa / red / front ; stretch=across
5 Sofa / red / right ; mirror
3+4 Booth / with a candle ; solid=##/##
kind Bar
17 Cash register / silver ; tall=19    # its height on a map with tiles of 32
20 Cocktail shaker ; small, tall=13
94 = 82                                # looks the same as 82
98-112 -                               # left out
62 @ 288,395,48,85 Door / open ; hangs=door
59 Parquet ; ground
a2 96,144 Concrete
```

- Look at the numbered picture, write the text, read it in, check. Do that again until the check has nothing you can't
  explain. The text can be read again after every change, and numbers stay.
- `check` finds doubles, names nobody would look for, cut-off things, looks in two sizes, missing sides, middles that
  show when they repeat. Then look at its pictures: looks are rows, facings are columns, and red is where nobody can
  walk. It can't see whether a name is right, or whether a booth is deep.
- For ground by corners write `edges 0,0 corners 0,192 plain 96,32 128,32 Grass`: the top left of the 3 by 3 with the
  outer edge, of the 2 by 2 with the inner corners, and the plain middles. `find --ground` starts a list for a sheet
  with nothing but ground.
- `join` marks a seam where colors jump more than on any line near it. It says where to look. Some marks are only a
  pattern with strong lines, and your eye decides.
- Pictures of art you may not pass on stay out of public places, these too.

### In a game built on Manytowns

- The list is in the engine's own form, `art-sheet@1`. Save it as `bar.sheet.json` beside `bar.png` in a folder of
  `dropped-art`, and it is taken as it is: names, looks, facings, sizes, grounds, doors for buildings. "Your own sheets"
  in the engine's `docs/art.md` says the rest, with `about.json` for the maker and the license.
- The engine finds things by itself if there is no list. Then everything has a number for a name, so make the list
  first. It writes a list only once. After that you change it, in the page `dropped-art/look.html` or in the file.
- It suggests what could be dragged to size, as `maybe` in the list. Nothing uses that before you say yes.
- It mends the inner corners of grounds from RPG Maker sheets by itself. Of five we compared, it put four right. The
  fifth mixed two patterns.
- Its search knows other everyday words, such as couch for sofa. A name of plain whole words is enough.
- A side view that fits left and right is `turned`: a desk from its end, or a fence that runs up and down.
- Art you may not pass on: keep `dropped-art` out of any public repository.

## Sources

Where this comes from, and good to read for more:

- Sheets: [RPG Maker's sizes and kinds](https://rpgmakerofficial.com/product/MV_Help/page/01_11_01.html),
  [how its ground is put together from quarters](https://rpgmakerweb.com/blog/classic-tutorial-how-autotiles-work),
  [cutting in Unity](https://docs.unity3d.com/2022.3/Documentation/Manual/sprite-automatic-slicing.html) (why to keep
  what was cut before)
- Ground: [terrains in Tiled](https://doc.mapeditor.org/en/stable/manual/terrain/) (by corners, by edges, and how rare a
  special tile should be), [ground seen from above](https://www.slynyrd.com/blog/2019/8/27/pixelblog-20-top-down-tiles)
  and [its transitions](https://www.slynyrd.com/blog/2023/3/26/pixelblog-43-top-down-tiles-part-2) (balance takes longer
  than drawing), [tests for seams](https://www.sprite-ai.art/blog/seamless-pixel-art-tiles)
- Names:
  [from broad to narrow, one style](https://www.wayline.io/blog/mastering-game-asset-naming-conventions-efficiency-collaboration)
- LPC: [the style guide](https://lpc.opengameart.org/static/LPC-Style-Guide/build/styleguide.html) (plain middles,
  details now and then), and [LPC Revised](https://github.com/ElizaWy/LPC), whose sofa and ground we tried this on
