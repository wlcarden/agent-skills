---
name: build-lpc-interiors
description: Plan, furnish, light and check rooms in LPC-style top-down pixel art. Use when making or changing any interior (home, shop, bar), or when rooms look empty, boxy or alike. Not for drawing sprites.
---

# Build LPC interiors

A room is a place where something happens, seen from above and a little from the front. Most weak interiors come
from working in the wrong order: a big box first, then furniture pushed against its walls until it looks less
empty. Work the other way round. Start from what people do there, work out how much space that takes, let the
shape follow, and furnish last.

This is for tile games with LPC art: 32 px tiles, back walls with a drawn face, people one tile wide and about a
tile and a half tall. Measures are in tiles, so most of it holds for other top-down art. The last part is for
games built on the Manytowns engine, and comes with scripts that draw and measure rooms without starting the game.

## Order of work

1. Look at the rooms that are there, side by side and at one scale. Keep those pictures for a before and after.
2. Write the brief. For more than one room, also the table of the set.
3. Choose the size, then the shape.
4. Lay out zones, ways and the focal point, and check the view from the door.
5. Choose walls, floors and colors. Furnish in groups. Then light, then small things.
6. Draw it, measure it, look at it, change it. Plan on two or three rounds.

Settle 2 to 4 before placing furniture. Decoration does not rescue a room of the wrong size.

## The brief

Answer each in a line:

- Who uses this room, and what do they do in it? How many at once on an ordinary visit, and at most?
- What do visitors come for, or remember afterwards? That is the focal point.
- What is open to everybody, what is private, and what is only for staff?
- Which doors are there, and where do they lead?
- What does the building look like from outside: how wide, how old, how rich? The inside should be able to fit it.
- What may not move? Names and keys that saves hang on, spots that scripts send people to, homes that players
  furnished. In a room people already know, also keep where things were: stage on the left, bar on the right.

For several rooms, fill in a table before drawing any of them, and read it column by column:

| Room        | For                        | Floor | Shape                            | Floor and accent             | Focal point     |
| ----------- | -------------------------- | ----- | -------------------------------- | ---------------------------- | --------------- |
| Club        | music, drinks, cards       | 164   | recesses for stage and bar, nook | boards, crimson              | the stage       |
| Back room   | talk nobody should hear    | 77    | plain box                        | boards, a black and gold rug | one lit table   |
| Post office | sending, fetching, waiting | 58    | L, staff behind the counter      | grey stone, boards for staff | a wall of boxes |

Where two rows read alike, change one now. A good set varies several times over in size, and at most about a third
of it are plain boxes. Rooms made one by one each look fine and still add up to a dull set.

## Size

Add up what the brief needs, then stop. In doubt, smaller: an emptier room looks unfinished, spreads people out and
makes them walk for nothing.

| What it takes                                           | Tiles, wide by deep             |
| ------------------------------------------------------- | ------------------------------- |
| A way that people can pass each other in                | 2 wide. 1 only behind a counter |
| Small table with chairs on two or three sides           | 3 by 1, or 3 by 2               |
| Card or meeting table for five                          | 5 by 4 with the way round it    |
| Bar: shelves, aisle, counter, stools, room to stand     | 6 deep, counter 5 to 8 wide     |
| Shop counter with somebody behind and somebody in front | 4 deep                          |
| Desk with a clerk and a visitor                         | 3 by 4                          |
| Row of shelves or stacks with the aisle before it       | 3 deep                          |
| Stage for three or four                                 | 8 by 3, its front row kept free |
| Alcove for a table and two seats                        | 4 or 5 by 3                     |

| Room                                     | Floor tiles | About    |
| ---------------------------------------- | ----------- | -------- |
| One person's room, cell, tiny shop       | 25 to 50    | 8 by 5   |
| Shop, office, back room, clinic          | 50 to 90    | 11 by 7  |
| Cafe, bar, club, classroom, library      | 100 to 200  | 18 by 8  |
| Church, ballroom, market hall, warehouse | 180 to 350  | 23 by 13 |

As a cross-check, 8 to 12 floor tiles for each person on a busy evening. Take the last size only when something
fills it: pews, stalls, stacks, dancers.

Measure with furniture and people, not in feet. True sizes look too large on screen.

## Shape

Give every part of the outline a job. A recess without one is a dent: straighten it, or put something in it.

| Shape                          | Good for                             | Mind                                                            |
| ------------------------------ | ------------------------------------ | --------------------------------------------------------------- |
| Box                            | one purpose: back room, cell, office | one strong thing in the middle or on the back wall              |
| L                              | two uses in sight of each other      | light the short arm, or nobody goes there                       |
| T: a recess in the back wall   | a stage, altar, hearth or counter    | as wide as what stands in it, and one or two more               |
| Several recesses off one floor | club, inn, clinic                    | the block of wall between two can hold the next door            |
| Cross                          | church, grand hall                   | each arm needs something of its own                             |
| Long and shallow               | bar, gallery, platform               | all of it is in view at once                                    |
| Narrow and deep                | old shop, boat, corridor             | it hides its far end, so make that worth walking to             |
| Joined cells                   | flat, cellar, catacomb               | openings two wide, a different use in each                      |
| Ring round a block             | library, archive, courtyard house    | the block shows its face to the door: put the focal point there |

```
L                T                  Cross
###########      #############      ###############
#....######      ####.....####      #####.....#####
#....######      ####.....####      #####.....#####
#....######      ####.....####      #.............#
#.........#      #...........#      #.............#
#.........#      #...........#      #.............#
#.........#      #...........#      #####.....#####
#####.#####      ######.######      #####.....#####
                                    #######.#######
```

- Only walls on the north side show their face: one row for the top and two for the face, above the first row of
  floor. Leave those three rows free above every part of the floor.
- Set neighboring back walls two or three rows apart. One row looks like a mistake.
- A recess is at least 3 wide and 2 deep. An opening 2 wide is a doorway; from 4 on, both sides read as one room.
- A half wall, a row of shelves or a counter parts a room as well as a wall does, and people see across it.

## Zones and ways

- Keep the first 3 by 2 tiles inside the door free. People arrive there, stop, and look.
- Go from public to private with the depth of the room: the bar at the front, the regulars' corner behind it, the
  door to the back room at the end.
- Lead a way 2 wide from the door to the focal point, to every other door and to every group. A way goes past a
  group, never through the middle of it. Doors near corners cut up a room less than doors in the middle of a wall.
- Mark a zone with something people see: another floor, a rug, a counter, a pool of light. Two signs work better
  than one.
- For staff, let the counter meet the wall at one end and leave a gap of 2 at the other. Another floor behind it
  says "not for you" without a sign.
- In a game with voices or speech that carries, find out how far. Put groups that should not hear each other that
  far apart. Where sound goes round walls, a wall helps as much as the way round it is long.

## The focal point, and the view from the door

Find out how much a screen shows. With 30 by 15 tiles in view and the player in the middle, somebody at the door sees
about 7 rows up and 15 columns to each side, less what the game's own buttons cover, often the top row. Everything
south of the door is wasted screen. So:

- A long shallow room shows itself at once. A deep one shows its front and keeps the rest for later. Both are good;
  decide which this room is.
- Put the focal point in that first view, straight ahead or up to a third to the side, against a back wall, where the
  art is best. Give it what nothing else in the room has: the strongest color, the largest piece, the most light.
  Keep the row in front of it free for people.
- The way on and one group to join belong in the first view too.
- If the best thing has to be out of sight, show a hint of it: light round a corner, a rug that leads there.
- Each row past about 11, walls included, takes one row of the back wall out of the first view.

## Walls, floors and color

- Choose wall and floor together. They differ in brightness, so that the outline reads at a glance, and only one of
  them has a busy pattern. Both stay calmer than people and what they can use.
- The material says what the place is: boards for homes and bars, smooth stone for offices and halls, cobbles for
  cellars and markets, panels where there is money.
- One kind of wall, one main floor, and a second floor only where another use begins.
- One accent color in three places, strongest at the focal point.
- In a set, change wall, floor or accent from room to room, and keep one thing in common, so they belong to one town.

## Furniture

Build groups, not rows. A group is an anchor, what belongs to it, and a trace of use: a table, chairs on three sides,
a candle and a cup; a desk, a stool, papers and a lamp. Then:

- Put at least one group in the middle of any room over about 60 tiles. Furniture only along the walls leaves a bare
  floor in between.
- Give seats a view of what happens, a little out of the way. Offer different ones: stools at the bar, chairs at
  tables, a sofa at the edge, a corner for five.
- Leave the south side of a table open or use a low stool there, so people see faces. Vary which side is open.
- Cluster things of different heights that touch, then leave a gap. Even rows are for places that are formal: pews, a
  library, a bank. Mirror a room for a church or a court, and avoid that anywhere people live.
- Where a room has several places of one kind, such as stalls, chapels or cells, plan and draw each of them in a round
  of its own. Copies show.
- Fill store rooms, put work on counters, and hang things on about half of the back wall. Leave the rest bare.
- A rug marks one group. A second rug needs a second reason.
- An empty stretch needs one too: a queue, a dance, a rite, a way.

How LPC art wants it:

- You look from the south. A piece hides what is behind it, so keep seats, doors and small things out of the row
  behind anything two tiles tall.
- Pieces drawn from the front go against a north wall or stand free. At a south wall you would see their back: use
  things that look alike from all sides, such as plants, crates, barrels, stools and lamps. Along the sides use pieces
  drawn from the side.
- What stands on a table has its foot on the table top. Most small pieces are drawn at the bottom of their tile, so on
  a table one tile high a candle ends up at the table's feet, and one row up it floats behind it. Give a table with a
  candle two rows, or take something that is drawn higher in its tile, such as mugs or an open book. Look closely.
- Keep a counter clear where a clerk stands behind it, or the things on it cover them.
- Compare every piece with a person. A chair seat comes to the knee, a counter to the chest, a cabinet a little over
  the head. Packs from different artists seldom share one scale.
- Everything that stands needs its shadow, or it floats.
- Look twice at what is stacked or heaped, such as sacks, crates and logs. It is often drawn from another angle than
  the rest, and then it seems to tip over.
- People can tell what each thing is, and why it is here, at the size of the game. What needs a second look goes,
  however nice it is.
- What no pack has, draw yourself, at the scale of the people and in the colors of the rest. First tries come out too
  big. Look at each enlarged, beside a person.

A club, 27 by 13 with its walls, 164 tiles of floor. The stage is the focal point. The wall between the recesses holds
the door to the back room, and the nook on the left is for cards.

```
###########################
###########################
###########################
#######cccccccc###.sssssss#   c curtains   s shelves and a mirror
#######lpp.bddl###........#   l lamp   p piano   b bass   d drums
#######.o......#D#..======#   o stool   D door to the back room   = counter
######h.............o.oo.o#
######h...................#   h chair or sofa
#....j.hTh.hT.............#   j jukebox   T table
#.hh........h.....#########
#.TTh...hTh.......#########
#.hh.............y#########   y plant
#############..############
```

## Light

- Light has a source people can see, and it says "here is something": the focal point, each group, the end of the
  counter, the door. Leave it dimmer between them. Lit evenly, a room is flat.
- Two to five lit places are enough for most rooms. In informal ones skip the pair of lamps left and right of
  everything.
- A lamp squeezed onto a strip of wall one tile wide looks like a leftover. Leave the strip bare.

## Small things

Add three to five that tell who was here: an instrument case in the corner, a half-finished hand of cards, sacks
nobody has carried in yet, a picture the owner likes more than the guests do. Put them at the focal point and at the
groups. Ways stay plain, and the eye needs somewhere to rest. Then take one away.

## Check it

Measure, but as a reason to look, not as a pass mark. These come from three rooms laid out this way and the 27 rooms
they belonged to:

| Measure                                | Good                                                 |
| -------------------------------------- | ---------------------------------------------------- |
| Open floor                             | 65 to 80%                                            |
| Largest empty rectangle                | under 20% of the floor, in small rooms up to a third |
| Open tiles nobody can get to           | 0                                                    |
| Open floor that two abreast can get to | two thirds or more, less in a store or a home        |
| Seats somebody can reach               | all of them                                          |
| Floor in the first view from the door  | all of a shallow room, two thirds of a deep one      |
| Plain boxes in the set                 | a third at most                                      |

Then look:

1. Squint, or shrink the picture to a quarter. You still see the focal point, the ways and the doors.
2. Look at the first view from the door alone. You know what this place is, and where to go.
3. Walk each way in your head, and sit down on each seat. Nothing is in between.
4. Look at the whole set side by side. You could tell each room without its name.
5. Point at each thing and say why it is there. Remove what has no answer.

Show whoever decides a before and after, drawn the same way and at the same scale.

Common faults:

| You see                                       | Do this                                                      |
| --------------------------------------------- | ------------------------------------------------------------ |
| A bare middle with furniture round it         | shrink the room, or put its main thing in the middle         |
| The same thing again and again, evenly spaced | groups of two or three, uneven gaps, another piece           |
| Squeezing between chairs                      | clear ways of 2 first, then set the tables                   |
| Pockets nobody can get into                   | move the big piece to the wall, or fill the corner           |
| A cabinet with its front to the south wall    | move it north, put crates or plants there                    |
| No idea where to look                         | empty the ways, dim what marks nothing, strengthen one thing |

## In a game built on Manytowns

A room is a `RoomPlan` (`packages/wa-maps/src/plan/map-plan.ts`). Many games make theirs through a helper of their own,
often `src/maps/insides.ts`. Look there first, and add what it lacks there.

### Scripts

They are in `scripts/` beside this file. If you only have this text, get them with
`git clone --depth 1 https://github.com/wlcarden/agent-skills`. Run them from the game's folder in an installed engine,
`<engine>/games/<game>`. They change nothing in the game.

```bash
S=<folder of this skill>/scripts
npx tsx $S/rooms.mts src/maps/city.ts --out /tmp/rooms/before    # first: every room as it is, drawn and measured
npx tsx $S/materials.mts --out /tmp/rooms/look                   # every wall, floor and rug
npx tsx $S/pieces.mts "BAR_|STOOL" --out /tmp/rooms/look         # pieces by name, or --seats, or --lights
npx tsx $S/rooms.mts src/maps/city.ts --only key,key --out /tmp/rooms/draft                 # while you work
npx tsx $S/rooms.mts src/maps/city.ts --out /tmp/rooms/after --against /tmp/rooms/before    # at the end
```

- `rooms.mts` takes a module that exports the game's maps. A game without its own has the engine's starter town, in
  `../../packages/api/src/map-templates/starter-town.ts`. Look at `<key>-door.png` first: that is what somebody sees on
  coming in. `<key>-lit.png` is the whole room by lamplight, `<key>-collision.png` is red where nobody can walk, and
  `rooms.png` is the whole set.
- `--against` names every room that differs from the earlier run. It should be only those you meant to change. Each is
  beside its old self in `before-after.png`, ready to show.
- Never choose a piece by its name alone. `pieces.mts` draws it beside a person.

### Making a shape

```ts
import { blankRoom, layFloor } from "@manytowns/wa-maps/src/plan/edit-room.ts";

const box = blankRoom({ key, name, width: 27, height: 13, walls, floor: "Boards", doorWidth: 1 });
const solid = layFloor(box, { x: 0, y: 0, w: 27, h: 13 }, false);
const floor = layFloor(solid, { x: 6, y: 6, w: 12, h: 6 }, true);
const room = layFloor(floor, { x: 7, y: 3, w: 8, h: 3 }, true, "Pavers_Grey"); // a floor of its own
```

- A room is 6 to 60 tiles each way, walls included. Floor starts at x 1 and y 3.
- The door is in the south wall, at half the width of the whole room. Lay more of the floor to one side of it, and it
  comes near a corner.
- Between two floors the wall is at least 2 tiles thick, or 3 rows where one lies above the other. Floors may not touch
  only at a corner. The build stops and says so.
- Where one floor lies above the other, take 4 rows. With 3 the dark top of the wall has no edge at its lower end, and
  looks cut off.

### Placing things

A piece is `{ prefab, x, y }`, with x its leftmost tile and y its lowest row. F is the first row of floor below a wall.

| What                                              | Where                                                 |
| ------------------------------------------------- | ----------------------------------------------------- |
| Furniture against the wall                        | y = F                                                 |
| Pictures, windows and doors two tiles tall        | y = F - 1                                             |
| Lamps, clocks, mirrors and signs of one tile      | y = F - 2                                             |
| On a counter, card table or desk, two rows tall   | the row above its y, with `on: true`                  |
| On a round table of one tile                      | its own y, `on: true`, never a candle, lamp or bottle |
| `tables`: `{ x, y, w, h, cloth? }`, from 2 by 2   | y is the top row. Things go on every row but the last |
| `rugs`: `{ color, x, y, w, h }`                   | y = F + 1, or F + 2 below furniture at the wall       |
| A flat piece that people walk on, such as a stage | in rows of one tile each, last in `pieces`            |

- A rug shows up to a tile more on every side than its rectangle. Two different rugs need 2 tiles between them. The mat
  at the door comes by itself.
- `pieces.mts` says which tiles are seats and which way people look there. The letter at the end of a name is no proof:
  `CHAIR_N` faces right. A seat without an entry is only a picture of one, which is a pity at a bar. The game offers a
  seat to whoever looks at it from up to 1.5 tiles away.
- A flat piece has the class `ground-decal` in `props/regions.json`. A map draws it by its lowest row, over the feet of
  whoever stands further up on it, so cut a stage into its rows. If they come before what stands on them, the build stops.
- Light reaches 2 to 3.5 tiles. Rooms are dimmed to about two thirds, a lamp gives at most half of that again, and
  windows give none, so lamps mark places and make no drama.
- Voices are loud for 3 tiles and gone after 12, measured round walls; a shut door counts for 8. Typed speech carries 8
  tiles and a whisper 4, straight through walls.
- Whoever stands in an area called exactly `stage` is heard all over an area called exactly `stage-crowd`. Under other
  names they do nothing.

### What may not change

- Room keys, area names, and the size and place of homes that players can claim. Their claims and furniture hang on them.
- Other rooms may change shape. Somebody who stood where a wall is now comes in by the door. What staff put there keeps
  its spot, so look at it after the update.
- Spots in scripts count from the finished map. A room under 40 by 26 is set in the middle of that, so add half of
  what is missing on the left and on top, rounded down. Search the code for the room's key.
- Texts may speak of the furniture: somebody in a story who goes to "the bookcase" needs one. Search them too, and let a
  test hold on to what they name.
- The tile inside the door stays open. People come in one row further up, y = height - 3, or half a tile above that.
  Keep zones that offer something, such as a card table, off both rows there, or the offer doesn't come.
- Spots where people arrive from another room are at least 3 tiles from the way out, and outside such zones too.

After a change run the game's tests too.

## Sources

Where this comes from, and good to read for more:

- Mapping rooms: [RPG Maker's own interior tutorial](https://www.rpgmakerweb.com/blog/tutorial-mapping-interior)
  (as big as needed and no bigger, plan by use), [common interior faults](https://www.rpgmaker.net/forums/topics/14530)
  (too much space, everything on the walls), [an order of work](https://rpgmaker.net/articles/620),
  [when empty space is a problem](https://rpgmaker.net/forums/topics/8867)
- LPC art: [the style guide](https://lpc.opengameart.org/static/LPC-Style-Guide/build/styleguide.html) (angle, light,
  indoor colors), [LPC Revised](https://github.com/ElizaWy/LPC/wiki/Style-Guide) (scale, outlines, shadows),
  [how its walls work](https://opengameart.org/forumtopic/help-understanding-lpc-interiors)
- Places people like: A Pattern Language, [in short](https://www.patternlanguage.com/apl/aplsummary.htm), above all
  [corner doors](https://patterns-dev.github.io/patterns/clean2/apl196/apl196.htm) and
  [alcoves](https://urbigenous.net/a-pattern-language/pattern-179.html);
  [where people sit](https://www.pps.org/article/generalseating); [bar measures](https://foyr.com/learn/bar-floor-plan/)
- Rooms where people talk: [how close people gather](https://support.gather.town/hc/en-us/articles/15910372095508),
  [marked small spaces](https://www.lesswrong.com/posts/ZR88HWJDf38oHeFgv/coordination-attempt-facilitating-conversational-splinters),
  [reasons to move](https://dev.to/lazerwalker/using-game-design-to-make-virtual-events-more-social-24o),
  [exits and passages](https://howto.rc3.world/2021/map-best-practices.en.html)
- Composition: [readable levels](https://blendogames.com/news/post/2026-06-xx-leveldesign_readability/) (the squint
  test), [design principles for levels](https://www.gamedeveloper.com/art/applying-the-elements-of-design-and-principles-of-design-in-level-art)
