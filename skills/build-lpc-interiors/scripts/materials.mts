/**
 * Shows what a room can be made of, before you choose: every wall, floor and rug.
 *
 *   cd <engine>/games/<game>
 *   npx tsx <path to>/materials.mts [--out folder]
 *
 * Draws walls.png and floors.png with their names, and rugs.png with their numbers.
 */
import { build, draw, each, inMaps, label, laySheets, out, sheet, undraw } from "./engine.mts";

const { blankRoom, layFloor } = await inMaps("src/plan/edit-room.ts");
const { ROOM_FLOORS, ROOM_RUGS, ROOM_WALLS } = await inMaps("src/plan/compile-room.ts");
const walls: string[] = ROOM_WALLS.map(({ id }: { id: string }) => id);
const floors: string[] = ROOM_FLOORS;

const room = (width: number, height: number, of: object = {}) =>
  blankRoom({
    key: "sample",
    name: "Sample",
    width,
    height,
    walls: walls[0],
    floor: floors[0],
    doorWidth: 1,
    ...of,
  });
/** A room with a step in its back wall, because some walls show a post there. */
const stepped = (wall: string) => {
  const box = room(9, 10, { walls: wall });
  return layFloor(box, { x: 1, y: 3, w: 3, h: 3 }, false);
};

/** A room has one kind of wall and few floors, so each gets a small room, and those a sheet. */
async function sideBySide(name: string, samples: ReadonlyMap<string, unknown>): Promise<void> {
  const shown = [...samples].map(([one, plan], i) => ({
    name: one,
    plan,
    picture: `${name}-${i}`,
  }));
  await each(shown, ({ plan, picture }) => draw(picture, build(plan)));
  await sheet(name, 1, shown);
  for (const { picture } of shown) undraw(picture);
}

async function drawRugs(): Promise<void> {
  const rugs = Array.from({ length: ROOM_RUGS }, (_, i) => ({
    color: i + 1,
    x: 2 + (i % 8) * 6,
    y: 4 + Math.floor(i / 8) * 5,
    w: 4,
    h: 3,
  }));
  await draw("rugs", build({ ...room(50, rugs.at(-1)!.y + 8), rugs }));
  await label(
    "rugs",
    rugs.map(({ color, x, y }) => ({ name: String(color), x, y })),
  );
}

await laySheets();
await drawRugs();
await sideBySide("walls", new Map(walls.map((wall) => [wall, stepped(wall)])));
await sideBySide("floors", new Map(floors.map((floor) => [floor, room(6, 8, { floor })])));
console.log(`Look at walls.png, floors.png and rugs.png in ${out}.`);
