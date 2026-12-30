---
name: build-lpc-buildings
description: Plan and check house fronts, rows, shops and landmarks in LPC-style top-down pixel art. Use when making or changing buildings, or when a street looks empty, fake or all alike. Not for rooms or drawing.
---

# Build LPC buildings

In this view you only ever see the south side of a building, a little from above. So a building is a front: a wall
with openings, a roof on top, and whatever hangs on it. Most weak towns come from placing houses one by one, each in the
middle of its own lawn, each with its door in the middle. Work the other way round. Decide what the place is, plan the
whole row, give it one detail people will remember, and only then choose walls and windows.

This is for tile games with LPC art: 32 px tiles, people one tile wide and about a tile and a half tall. Measures are in
tiles, so most of it holds for other top-down art. The last part is for games built on the Manytowns engine, and comes
with scripts that draw and measure a street without starting the game.

Three skills go with this one. `build-lpc-interiors` is for the rooms behind the doors, `build-lpc-outdoors` for the
street in front of them, and `fit-lpc-pieces` for drawing, scaling and coloring a piece.

## Order of work

1. Draw the streets that are there, by day and by night. Keep those pictures for a before and after.
2. Write the brief: what the place is, and its signature.
3. Fill in the table of the row. Settle widths, storeys and gaps before any color.
4. Place doors, so that they fit the rooms behind them. Then windows, roofs, and what hangs on the wall.
5. Draw it, look at it from the street, change it. Plan on two or three rounds.

## The brief

Answer each in a line:

- Is this a town street, a village or a yard? A town street stands wall to wall. A village has gaps. Mixed up, both look
  wrong.
- When was it built, by whom, and how rich were they? What was there to build with?
- What is the one detail that nearly every front has? That is the signature.
- Which building should people find from far away? That is the landmark.
- Which doors open, and what is behind them: how wide is the room, and where in it is its door?
- What may not move? Doors that people know, names and keys that saves hang on.

## The row

Fill in a table before you place anything, one line for each house, and read it column by column:

| House        | Wide | Storeys | Wall   | Roof       | Door  | Signature    | Lit  |
| ------------ | ---- | ------- | ------ | ---------- | ----- | ------------ | ---- |
| corner bar   | 7    | 3       | red    | flat       | right | shop, sign   | yes  |
| house        | 5    | 2       | tan    | flat       | left  | white door   | half |
| house        | 5    | 2       | maroon | flat, pale | left  | white door   | yes  |
| house        | 6    | 3       | rose   | flat       | left  | white, boxes | yes  |
| house, plain | 5    | 2       | mortar | flat       | right | none         | no   |
| alley        | 2    |         |        |            |       | bins         |      |

**In a town**

- Stand houses wall to wall. Leave a gap only where it is something: an alley with bins, a gateway, a cross street.
  Nothing looks less like a town than a strip of grass between every two houses.
- Mix widths, 4 to 7 for houses and 7 to 14 for shops, halls and stores. At most two neighbors of one width.
- Mix storeys by one between some neighbors, not all: 3 2 2 3 2, not 3 2 3 2 3. Every storey more needs width: at 3 wide
  two storeys are the most, or it looks like a chimney.
- Give each house a wall color of its own, from one family: brick reds, browns and one cream, or painted plaster.
  Neighbors differ in brightness, not only in hue. At night hue is nearly gone.
- Leave about one in five plain: no signature, dark windows. The rest looks richer for it.
- Aim for one door in every 5 to 7 tiles. Real streets that people like to walk have a door every ten meters or less.
  Doors that don't open count too, if they look shut: dark, a closed shutter.

**In a village**

- Vary the gaps and set houses back by one to three rows, each facing the road. Fill gaps with what belongs to somebody:
  firewood, a fence, a bush, a cart.
- Let two or three buildings in the middle touch or nearly touch. That makes a center without one more house.
- The center has the tallest building. If the largest thing on the green is somebody's shed, swap them.

## What people see

Find out how much a screen shows. With 30 by 15 tiles in view and the player in the middle, somebody two steps outside a
door sees about 5 rows of the front: the ground floor and the lowest part of the next. Third storeys and roofs show only
from across a square. So:

- What makes a place recognizable belongs in the lowest 5 rows: the signature, the shopfront, the sign, the light.
- Spend the most time on ground floors, and none on the back of a roof.
- Heights are for the skyline from far away, and for the picture of the whole map.
- A front hides what is behind it. Nobody should be able to walk there, and nothing should stand there.

## The signature

One detail, on nearly every front, makes a place itself. For New Orleans it was iron balconies. White doors under white
window heads made a row of plain brick houses look like Baltimore. Others: half-timber, blue shutters, stepped gables,
awnings, painted signs, flower boxes.

- Choose one. Two compete, and three are noise.
- Put it on about four of five fronts, and vary it: a balcony here, a gallery on posts there, one with plants.
- It has to work with what is there. A balcony needs a door behind it, or it is a dark bar across the wall. We tried
  that on brick stores with small windows, and took it out again. Steps in front of a door at street level look like a
  way down to a cellar.
- At the ends of a street use the flat kind, such as balconies rather than galleries on posts, so the way stays open.
- Try it on two houses first, and look at it by day, by night and from the door.

## A front

Every door faces south. Side walls aren't drawn, so a door in one can't be seen.

- Work in bays: strips 2 or 3 tiles wide, each with one opening on each floor, one above the other. Openings that don't
  line up look like a mistake.
- Keep the outer column of a wall free, and a tile between a door and the next window.
- Put doors off the middle in houses up to 6 wide, and not on the same side each time. The middle is for halls, inns and
  churches.
- Windows get smaller, or stay the same, from floor to floor. A shopfront has the largest, at street level.
- What a building is for shows in its openings. A store has few, small and high ones and a wide door. A shop has large
  panes. A house has curtains or shutters.
- Hang things on plain wall between openings: brackets, lanterns, signs, boxes. Never across a door or a window. A sign
  goes over or beside its door, a flower box right under its window.
- Keep every door, window and rail on one street at one scale. A front made from one set beside a front from another gives
  it away at the doors: compare their heights first.

**Roofs.** One or two shapes and up to three colors in a street, chosen by its weather and its age. Flat behind a cornice
for city rows, side gables for older ones, steep gables for cabins. Two flat roofs side by side want two shades.
Chimneys, dormers and hatches break a long roof up. Not on every one.

**Shopfronts.** At corners first. One lit window with something in it does more than three signs. Give each its own
color, and let the wall above it stay quiet.

**Landmarks.** The church, the town hall, the big hotel. Give one twice the mass of its neighbors, its own outline
against the roofs, and a place at the end of a way or the side of a square. It needs its own drawing: no pack has a front
that fits yours, and a large house with a cross on it is a large house. See `fit-lpc-pieces`. One in each part of town is
enough, and nothing beside it may be taller.

## The inside behind it

- The front should be able to hold the room. Rooms may be up to about twice as wide as their front before people notice.
  Past that, widen the front, or say it runs through to the yard.
- A door at the left end of the front leads into the left part of the room, where the room allows it.
- Lit windows mean somebody is in. A shop that is always open is lit, a house for rent is dark.
- Materials agree: a brick store with a paneled ballroom in it needs a reason people can read outside.

## Light

- By night a front is what its windows are. Light about half of them, and leave whole houses dark.
- Light the doors that open more than those that don't. That is the best sign there is.
- Dark walls vanish at night. At most one on a screen, and with lit windows.
- Lamps on the street stand clear of doors and signs. A lamp is three tiles tall, so one on the curb covers whatever is on
  the wall behind it.

## Small things

Three or four on a block tell who lives here: washing, a cat in a window, a crate at the store, ivy on the oldest wall, one
broken shutter. Put them where people stop, at doors and corners. Then take one away.

## Check it

Measure, but as a reason to look, not as a pass mark:

| Measure                            | Town street        | Village      |
| ---------------------------------- | ------------------ | ------------ |
| Of each block, covered with fronts | 90% or more        | 40 to 70%    |
| Neighbors with the same wall       | none               | none         |
| Neighbors with as many storeys     | a third to a half  | any          |
| Doors in 10 tiles                  | 1.5 to 2           | about 1      |
| Fronts with the signature          | about four of five | half or more |
| Plain fronts                       | about one in five  |              |
| Room as wide as its front          | up to twice        | up to twice  |
| Things hung across an opening      | 0                  | 0            |

Then look:

1. Stand two steps outside each door. You know where you are, and which door you came from.
2. Squint, or shrink the picture to a quarter. The skyline goes up and down, and the landmark stands out.
3. Look at it by night alone. You can tell which doors are worth a try.
4. Look at each pair of neighbors. They don't look like copies.
5. Put a person beside the doors. People fit through them, on every front.

Show whoever decides a before and after, drawn the same way and at the same scale.

Common faults:

| You see                                   | Do this                                                     |
| ----------------------------------------- | ----------------------------------------------------------- |
| A model village: gaps, lawns, one of each | close the gaps, or make them alleys and yards               |
| Wallpaper: the same house again and again | change width first, then storeys, then color, then the door |
| A wall of windows, nobody home            | fewer windows, one shopfront, half of the lights out        |
| A tower three tiles wide                  | take a storey off, or join it to its neighbor               |
| The side building outshines the landmark  | lower it, dim it, move it from the center                   |
| Doors of two sizes on one street          | take both from one set                                      |
| It could be anywhere                      | choose a signature, and put it on nearly every front        |

## In a game built on Manytowns

A building is a `BuildingRecord` in a map's plan (`packages/wa-maps/packs/building-bands.ts`). A game may also have a
helper of its own that puts fronts together from its own pieces, often `src/maps/fronts.ts`. Look there first.

### Scripts

They are in `scripts/` beside this file, and use some of those of `build-lpc-interiors`, so keep the two folders side by
side. If you only have this text, get them with `git clone --depth 1 https://github.com/wlcarden/agent-skills`. Run them
from the game's folder in an installed engine, `<engine>/games/<game>`. They change nothing in the game.

```bash
S=<folder of this skill>/scripts
npx tsx $S/outside.mts src/maps/city.ts --out /tmp/town/before     # first: every map as it is, drawn and measured
npx tsx $S/fronts.mts --out /tmp/town/look                         # every wall, roof, shopfront, door and window
npx tsx $S/outside.mts src/maps/city.ts --only market --at 30,18 --out /tmp/town/draft       # while you work
npx tsx $S/outside.mts src/maps/city.ts --out /tmp/town/after --against /tmp/town/before     # at the end
```

- `outside.mts` takes a module that exports the game's maps. A game without its own has the engine's starter town, in
  `../../packages/api/src/map-templates/starter-town.ts`. Look at `<map>-views.png` first: that is what somebody sees two
  steps outside each door, by night, and from each spot you name with `--at`.
- It prints a line for each row of buildings and one for each door, and says what is wrong: buildings that clash, things
  hung across an opening, doors nobody can get to. Its share of wall to wall counts cross streets as gaps.
- It measures only the engine's own buildings. Fronts a game makes from its own pieces are drawn, and shown as `?`.
- `--against` names every map that differs from the earlier run. It should be only those you meant to change.

### What it can build

| Kind      | Storeys                              | Width                                 | Roofs                                                                                                      |
| --------- | ------------------------------------ | ------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| `banded`  | brick, 3 rows each and a row between | 4 or more                             | `flat`, `side-gable`, `long-ridge` (from 6), `steep-hip`, `steep-hip-dormers`, `pyramid-hip` (4 or 5 only) |
| `mansard` | brick                                | 7 or more, roof a tile wider          | its own                                                                                                    |
| `timber`  | one                                  | even for gables, 6 or more looks best | `steep-gable`, `steep-porch`, `low-gable`, `low-porch`, `pavilion`, `long-hall`, `hall-and-wing`           |
| `block`   | concrete or flat, `wallRows` 2 to 12 | any                                   | flat                                                                                                       |

- `floors` has one entry for each brick storey, the lowest first. `storefront` adds a ground floor below them, so a shop
  with one floor above has one entry.
- `door` is `{ prefab, col, sign? }`, with `col` counted from the west end. `windows` is a style, and the engine places
  them. On brick it keeps clear of the door. On timber it doesn't, so keep a cabin's door in the middle and look.
- `shopLit` lights a shopfront. Window names that end in `_LIT` are lit.
- `balconies` and `fireEscape` need a floor above the street, and may not overlap.
- What hangs on a wall is a piece with `anchor` set to the building's lowest row, so that it is drawn in front of it.
- A tall building needs rows above it: with a shopfront, two floors and a steep roof, 15. Trees behind it have to go.
- Set `closed` behind fronts, so that nobody walks where they can't be seen.
- Not possible yet: brick gables that face the viewer, L-shaped and round buildings, side walls. Draw those as pieces.

### What may not change

- Map names, room keys, area names and door positions that players or scripts rely on. Change the house round the door.
- Places where people arrive stay open. Moving a front by a row may put a lamp or a step on one: the script says so.

After a change run the game's tests too.

## Sources

Where this comes from, and good to read for more:

- Mapping towns: [RPG Maker's own tips](https://www.rpgmakerweb.com/blog/mapping-towns) (no grid, one material, a reason
  for each house), [what stands between houses](https://www.rpgmaker.net/articles/505)
- Streets people like: [close encounters with buildings](https://thecityateyelevel.com/stories/close-encounters-with-buildings/)
  (narrow fronts, many doors, details for walking pace)
- A real type, taken apart: [the French Quarter townhouse](https://nola.gov/nola/media/VCC/Documents/Design%20Guidelines/Townhouse-Handout.pdf)
  (bays, storeys, roofs, colors by period). Many old towns have a guide like it: look for one for yours.
- Fronts from parts: [modular buildings](https://80.lv/articles/modular-buildings-tips-and-tricks) (strips, and what breaks
  repetition)
- LPC art: [the style guide](https://lpc.opengameart.org/static/LPC-Style-Guide/build/styleguide.html) (angle, light)
