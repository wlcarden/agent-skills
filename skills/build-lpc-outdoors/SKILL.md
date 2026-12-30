---
name: build-lpc-outdoors
description: Plan, plant, furnish and light streets, squares, parks and waterfronts in LPC-style top-down pixel art. Use when making or changing outdoor maps, or when they look bare, scattered or too regular.
---

# Build LPC outdoors

Outdoors is what people cross on the way to something, and where they meet when nobody planned it. Most weak outdoor maps
come from filling: a big green area first, then trees and lamps spread over it at even distances until nothing is empty.
Work the other way round. Start from where people come in and where they want to go, lay the ways, make a few places
worth stopping at, and leave the rest calm.

This is for tile games with LPC art: 32 px tiles, people one tile wide and about a tile and a half tall. Measures are in
tiles, so most of it holds for other top-down art. The last part is for games built on the Manytowns engine.

**What it has been tried on:** city streets, squares, a small park, a village green with a pond, and a wharf. Cliffs,
rivers to cross, mountains and open wilderness are untested. What others advise for them has a section of its own below.
Treat it as a first guess, and look harder.

Three skills go with this one: `build-lpc-buildings` for the fronts along the street, `build-lpc-interiors` for the rooms,
and `fit-lpc-pieces` for drawing, scaling and coloring a piece.

## Order of work

1. Draw the maps that are there, by day and by night. Keep those pictures for a before and after.
2. Write the brief. For more than one map, also draw how they join.
3. Place the ways in, the doors and the landmark. Lay the ways between them.
4. Paint the ground: main ways, side ways, then what lies between.
5. Make three to five places to stop. Then planting, then street furniture, then light, then small things.
6. Draw it, stand in it, change it. Plan on two or three rounds.

## The brief

Answer each in a line:

- Where do people come in, and what do they see first?
- Where do most of them go? Those ways are the widest and best lit.
- Where should they stay? For what: to sit, trade, watch, wait, meet?
- What is this place for by day, and what by night?
- What was here before the town: a river, a hill, an old road? It bends the streets.
- What may not move? Street ends, spots where people arrive, areas that scripts name.

## Size and sight

Find out how much a screen shows. With 30 by 15 tiles in view and the player in the middle, somebody sees 15 tiles to
each side and only 7 up and down. That decides nearly everything:

| Part                            | Tiles                | Why                                                               |
| ------------------------------- | -------------------- | ----------------------------------------------------------------- |
| Sidewalk before the fronts      | 3 or 4 deep          | wall side, way, curb side: see below                              |
| Road                            | 3 or 4 deep          | from its far side people still see the ground floors              |
| Far sidewalk                    | 2 or 3 deep          | its fronts would face away, so it borders a park, a wall or water |
| Fronts to where people walk     | 6 at most            | further south they walk past a town they can't see                |
| Something new along a street    | every 10             | so that each screen has two or three things                       |
| Square                          | 20 to 28 by 12 to 16 | all of it in view from its middle                                 |
| Way for two and somebody coming | 3 wide               |                                                                   |

- Streets that run east and west show their fronts. In streets that run north and south people see roofs, walls and
  corners, so keep those short: 10 to 15 tiles, with a goal at the north end.
- Whatever is worth walking to goes north of where people come from, or beside it. What lies to the south shows its back.
- Put the landmark at the north end of a way or a square, and keep the line to it free of trees and lamps.
- In doubt, smaller. The same doors, seats and trees on two thirds of the ground look more alive, and are found sooner.

## Ground

- Each kind of ground says something: asphalt and pewter brick for wheels, slabs for feet, flagstones for a square,
  gravel for a yard, trodden earth where people cut corners. Use one for one thing in the whole town.
- Three or four kinds on a map, one of them on most of it. The largest one is the calmest: no pattern you notice.
- Neighbors differ in brightness, or the edge between them vanishes at night.
- An edge is a thing: a curb, a gutter, a rim of cobbles round a house, reeds at a pond. Two grounds that just stop side by
  side look unfinished.
- In a town edges are straight and follow the houses. In a village and in the country none is: vary a path's width by a
  tile, and let no edge run straight for more than 6 or 7 tiles.
- A path leads from a door, a gate or a street end to another one. Make the crossing where people want to cross: at the
  alley, the park gate, the corner.
- Every door gets ground of its own that joins the way: a step, slabs, a trodden patch.

## The strips of a sidewalk

Streets have an order that everybody knows without thinking about it:

| Strip     | Deep   | What goes there                                                              |
| --------- | ------ | ---------------------------------------------------------------------------- |
| Wall side | 1      | goods, planters, a bench under the shop window, steps, tables under a canopy |
| Way       | 1 or 2 | nothing, ever, from one end of the street to the other                       |
| Curb side | 1      | lamps, trees, hydrant, bin, letterbox, posts, bus stop                       |

- Tables stand under their canopy or awning, not in front of it. Goods stand at the door of the shop that sells them.
- Keep the curb side clear before doors, two columns to each side. Lamps and trees are three tiles tall and more, and
  cover what is behind them.

## Places to stop

- People gather at edges, corners and things to lean on, not in the middle of a square. Give the middle one thing, such
  as a fountain, a fire or a statue, and put the seats round it and along the edges.
- A place to stop has something to sit on, something at one's back, something to watch, and light. Aim for all four.
  With one it is a bench in a field.
- Set seats in twos and threes that face each other or a view, near a way and not on it. Benches every five tiles in a
  line belong to a railway platform.
- For talk, offer a small place for two or three, some for five to eight, and one where everybody fits. In a game with
  voices, put them further apart than a voice carries.
- A market is a place, not a row. Draw and fill each stall in a round of its own: other goods, another cloth, another
  mess behind it. Copies show at once. Leave 3 tiles before the counters, and a place behind them for whoever sells.

## Planting

- Clumps of two or three, of different size and kind, then a gap. Not a tree every seven tiles. The formal exception is an
  avenue: the same tree, the same distance, on both sides, all the way.
- One season on a map. Most packs mix them.
- Large trees first, since they need room, then bushes at their feet and at walls, then a few flowers where people stop.
- What stands south of a way hides it: a tree five tiles tall covers four rows of ground behind it. Keep tall things north
  of ways, or well south.
- Trees frame the way to what matters, and close the view to what doesn't: the edge of the map, the backs of houses.
- Leave grass empty. A lawn with one tree is a lawn. With nine things on it, it is a storeroom.

## Joins between maps

- Where a street leaves the map, the ground, its width, the sidewalk, the lamps and the row of houses run on in the next
  one. People notice when the road changes color with the load.
- Leave the last 8 tiles before a join plain. People arrive there, and turn round there.
- Show what is coming: the first palms before the harbor, the glow before the club street.
- Close every other edge with something that has a reason to be there: houses, a wall, water, dense trees. Nobody
  should walk along an invisible one.
- Whoever arrives stands facing into the map, 2 tiles in, with the way on in view.

## Light

- Lamps go to corners, crossings and ends of ways first, then along the curb with 8 to 12 tiles between them. Not
  opposite each other: take turns.
- Leave dark stretches. Two pools of light with a gap between them are a street at night. Twenty are a car park.
- Seats belong in the light. In this view light comes from the head of a lamp, two or three tiles up from its foot. So a
  bench beside the foot sits in the dark. Put the lamp's foot two rows south of the bench, and look.
- Windows and signs light a street as well. Count them before you add a lamp.
- By night the brightest spot on a screen is where people go. Make sure that something is there.

## Small things

Three to five on each screen, near where people stop: a crate somebody forgot, a puddle, a cat, chalk on the slabs, a bicycle
against the wall. Put things of one job together, as somebody would who works there: crates, barrels, sacks and a rope in one
lot, beside the boat they are for. Spread out one by one they are litter. Then take one away.

## Cliffs, water and wilderness: untested

From other people's guides, not from our own trials:

- One height for each plateau, and no straight run of cliff longer than a screen. Rubble in the cliff's own color at its
  foot. Stairs where a path meets it, longer than you think.
- Water has a shore: shallow, reeds, stones. Rivers bend, and widen at the bends. Bridges stand where a road needs them.
- A path in the wild gets narrower, breaks into patches and comes back. Points of interest a screen or two apart keep
  people walking: a camp, a ruin, a fallen tree.
- Woods are walls with holes. Hide some trunks behind others, and don't clump the same tree.

When a world needs more than this, try it on one real map, and give terrain a skill of its own.

## Check it

Measure, but as a reason to look, not as a pass mark:

| Measure                                    | Good                                        |
| ------------------------------------------ | ------------------------------------------- |
| Every door and street end can be walked to | all                                         |
| The way along each sidewalk                | clear from end to end, 2 wide at most doors |
| Fronts to the usual way                    | 6 rows at most                              |
| Things of one kind at the same distance    | three in a row at most, but for avenues     |
| Lamps before doors and signs               | 0                                           |
| Seats in the light at night                | nearly all                                  |
| Kinds of ground                            | three or four                               |
| Places to stop, on a map of 60 by 40       | three to five                               |

Then look:

1. Stand where people come in. You see a way on and one thing worth going to.
2. Stand in the middle of each street, not only at its doors. Is there anything to see? If there is only road, make it
   narrower.
3. Walk the main way in your head. Something new comes into view every ten tiles.
4. Look at it by night alone. The lit spots are the ones that matter.
5. Squint at the whole map. You see streets and squares, not dots.
6. Point at each thing and say who put it there. Remove what has no answer.

Show whoever decides a before and after, drawn the same way and at the same scale.

Common faults:

| You see                                  | Do this                                                   |
| ---------------------------------------- | --------------------------------------------------------- |
| Bench, palm, bench, palm, bench          | groups of two or three, and gaps                          |
| A road as wide as a runway               | 3 or 4 tiles, and give the rest to the sidewalk or a park |
| Everything in the middle of the sidewalk | wall side or curb side, and a free way between them       |
| A lamp post in front of the door         | two columns to the side                                   |
| Green with sprinkles on it               | fewer kinds, in clumps, and one lawn left empty           |
| A square nobody stays on                 | seats at the edges, one thing in the middle, less floor   |
| A crossing that leads to a hedge         | move it to the gate, or move the gate                     |
| Autumn on one side of the street         | one season                                                |

## In a game built on Manytowns

A map is a `MapPlan` (`packages/wa-maps/src/plan/map-plan.ts`). Many games make theirs with helpers of their own, often
`src/maps/streets.ts`. Look there first.

### Scripts

`outside.mts` of `build-lpc-buildings` draws and measures outdoors too, and `pieces.mts` of `build-lpc-interiors` shows
pieces by name beside a person. If you only have this text, get them with
`git clone --depth 1 https://github.com/wlcarden/agent-skills`. Run them from the game's folder in an installed engine,
`<engine>/games/<game>`. They change nothing in the game.

```bash
B=<skills>/build-lpc-buildings/scripts; I=<skills>/build-lpc-interiors/scripts
npx tsx $B/outside.mts src/maps/city.ts --out /tmp/town/before                       # first: every map as it is
npx tsx $I/pieces.mts "TREE|BENCH|LAMP|PLANTER" --out /tmp/town/look                 # what there is to place
npx tsx $B/outside.mts src/maps/city.ts --only park --at 30,18,12,25 --out /tmp/town/draft     # while you work
npx tsx $B/outside.mts src/maps/city.ts --out /tmp/town/after --against /tmp/town/before       # at the end
```

- `--at` takes spots, x and y in turn, and shows what somebody sees who stands there, by night. Give it the middle of each
  street, each street end, and each place to stop. The doors come by themselves.
- `<map>-collision.png` is red where nobody can walk. Follow each sidewalk on it.
- If two things stand on the same tile, the map can't be built, and the script says which and where. Fix one, run it again.

### Laying ground

| What                       | How                                                          |
| -------------------------- | ------------------------------------------------------------ |
| Grass, dirt, sand, water   | `paintGround(plan, corners, name)`                           |
| Trodden earth, asphalt     | `layOverlay(plan, "tracks", corners, name)`                  |
| Slabs, cobbles, `Sidewalk` | `layOverlay(plan, "paving", corners, name)`, over the tracks |
| Lines and crosswalks       | `markings: [{ kind, x, y, w, h }]`                           |
| Planks over water          | `decks: [{ x, y, w, h }]`                                    |
| Low fences and walls       | `fences: [{ kind, x, y, w, h }]`, one tile thick             |
| Woods                      | `plantTrees(plan, stroke, { wood, apart, seed })`            |

- Ground is painted on corners, not tiles. `rectCorners({ x, y, w, h })` gives those of a rectangle, `brushCorners` those
  of a road from one point to another.
- Where two kinds of paving meet, the later one keeps a tile clear, and what lies under them shows there. Lay gravel
  below, and it is the gutter.
- A piece is `{ prefab, x, y }`, with x its leftmost tile and y its lowest row. A tree five tiles tall reaches four rows
  further up, and may not stand on the tiles of a building.
- Mark street ends as areas with `arrive: true`. Set `closed` where a front hides the ground behind it.

### What may not change

- Map names, area names, and the place of street ends that other maps or scripts lead to.
- Spots where people arrive stay open. The script says when something stands on one.

After a change run the game's tests too.

## Sources

Where this comes from, and good to read for more:

- Streets: [the strips of a sidewalk](https://sfbetterstreets.org/design-guidelines/sidewalk-zones), measured,
  [twelve qualities of a public place](https://nacto.org/wp-content/uploads/Gehl-Quality-Criteria.pdf) (sitting, edges,
  views), [close encounters with buildings](https://thecityateyelevel.com/stories/close-encounters-with-buildings/)
- Mapping outdoors: [towns](https://www.rpgmakerweb.com/blog/mapping-towns),
  [forests](https://www.rpgmakerweb.com/blog/mapping-forests),
  [cliffs](https://www.rpgmakerweb.com/blog/tips-and-tricks-mapping-cliffs),
  [a meadow, step by step](https://www.rpgmaker.net/articles/610) (large things first, no symmetry)
- Leading people: [guiding without telling](https://unity.com/en/blog/level-design-basics) (landmarks, light, lines)
- LPC art: [the style guide](https://lpc.opengameart.org/static/LPC-Style-Guide/build/styleguide.html)
