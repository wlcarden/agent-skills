/**
 * Draws and measures the rooms of a game built on Manytowns, without starting the game.
 *
 *   cd <engine>/games/<game>
 *   npx tsx <path to>/rooms.mts src/maps/city.ts [--only key,key] [--out folder] [--against folder] [--no-pictures]
 *
 * The first argument is a module that exports the maps in any of these ways: a MapPlan, a function that
 * returns one, a RoomPlan, or a list or Map of those. If the game has src/rooms.ts, its own pieces are used.
 * Needs `pnpm install` done in the engine, and Python with Pillow and numpy for the pictures.
 *
 * Each room gets four pictures: <key>-door.png is what a player sees on coming in, <key>-lit.png the whole
 * room with its shadows and lamplight, <key>.png the same in full light, and <key>-collision.png has red
 * where nobody can walk. rooms.png has all of them side by side, at one scale.
 *
 * --against takes the folder of an earlier run: it names the rooms that are different now, and puts each beside
 * how it was in before-after.png.
 *
 * What the columns say:
 *   of its box      how much of the rectangle round the floor is floor. 100% is a plain box
 *   open            floor that nothing stands on
 *   largest empty   the largest rectangle without anything in it, and its part of the floor
 *   cut off         open tiles that nobody can get to from the door
 *   two abreast     how much of the floor people get to who need two tiles by two
 *   lamplit         floor that a lamp makes clearly brighter
 *   from the door   floor in view for somebody who just came in
 */
import { existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { join, resolve } from "node:path";
import {
  asked,
  build,
  draw,
  each,
  inEngine,
  inGame,
  inMaps,
  isSet,
  laySheets,
  option,
  out,
  ownSeats,
  png,
  print,
  sheet,
  TILE,
} from "./engine.mts";

/** What a usual screen shows, in tiles. Whoever plays is in the middle of it, except near a map's edge. */
const VIEW = { w: 30, h: 15 };
/** Lamplight indoors, as rpgjs/src/client/room-light.ts paints it. */
const LAMPLIGHT = [255, 250, 242];
const STRENGTH = 0.94;

interface Room {
  key: string;
  name: string;
  width: number;
  height: number;
  tiles: string[];
  door: { x: number; w: number };
  pieces: { prefab: string; x: number; y: number }[];
}
interface Pixels {
  width: number;
  height: number;
  data: Uint8Array;
}
interface Light {
  dim: [number, number, number];
  lights: [x: number, y: number, radius: number, ...rest: unknown[]][];
  solid: [first: number, count: number][];
}
type Is = (x: number, y: number) => boolean;

const { roomConcerns } = await inMaps("src/plan/edit-room.ts");
const { shutTiles } = await inMaps("studio/shut-tiles.ts");
const { bakeLight } = await inMaps("src/light/bake.ts");
const { roomLightFor } = await inMaps("src/light/room-light.ts");
const { lightTilesByTileset } = await inMaps("src/light/sources.ts");
const { lightOn } = await inEngine("rpgjs/src/shared/room-light.ts");
const { facesOf } = await inEngine("packages/api/src/asset-registry/seats.ts");
const { PROPS } = await inMaps("packs/prop-prefabs.ts");
const { roomPadding } = await inMaps("src/interiors/pad-room.ts");

/** Every room in whatever a module exports. */
function roomsIn(value: unknown): Room[] {
  if (typeof value === "function") {
    if (value.length > 0) return [];
    try {
      return roomsIn(value());
    } catch {
      return [];
    }
  }
  if (value instanceof Map) return [...value.values()].flatMap(roomsIn);
  if (Array.isArray(value)) return value.flatMap(roomsIn);
  if (!value || typeof value !== "object") return [];
  const plan = value as Partial<Room> & { rooms?: unknown };
  if (Array.isArray(plan.rooms)) return roomsIn(plan.rooms);
  return Array.isArray(plan.tiles) && plan.door ? [value as Room] : [];
}

/** Adds the shadows to a built room, and gives what lights it. */
function bake(key: string, tmj: any, image: (sheet: { image: string }) => Pixels | undefined) {
  const columns = new Map(tmj.tilesets.map((one: any) => [one.name, one.columns]));
  const lamps = lightTilesByTileset((name: string) => columns.get(name));
  const sheet = { name: `${key}-light`, image: `tilesets/${key}-light.png` };
  const baked = bakeLight(tmj, image, lamps, [], sheet, "indoor");
  return { atlas: baked.atlas, light: roomLightFor(tmj.tilesets, baked, "indoor") as Light };
}
/** What the light at a spot multiplies the picture by, 0 to 255. */
const lightAt = ({ dim, lights }: Light, x: number, y: number): number[] =>
  lightOn({ x, y }, dim, lights, LAMPLIGHT, STRENGTH);

/** The largest rectangle in which every tile is so. */
function largestRect(width: number, height: number, is: Is) {
  const tall = new Array<number>(width).fill(0);
  let best = { w: 0, h: 0 };
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) tall[x] = is(x, y) ? tall[x]! + 1 : 0;
    for (let x = 0; x < width; x++) {
      let h = Infinity;
      for (let to = x; to < width && tall[to]! > 0; to++) {
        h = Math.min(h, tall[to]!);
        if (h * (to - x + 1) > best.w * best.h) best = { w: to - x + 1, h };
      }
    }
  }
  return best;
}

/** The tiles that somebody covers who comes in at the door and takes up `size` by `size`. */
function reach({ door, height }: Room, isOpen: Is, size: number): Set<string> {
  const body = Array.from({ length: size * size }, (_, i) => [i % size, Math.floor(i / size)]);
  const seen = new Set<string>();
  const covered = new Set<string>();
  const waiting: [number, number][] = [];
  for (let x = door.x - size + 1; x < door.x + door.w; x++) waiting.push([x, height - 2 - size]);
  while (waiting.length) {
    const [x, y] = waiting.pop()!;
    if (seen.has(`${x},${y}`)) continue;
    seen.add(`${x},${y}`);
    if (!body.every(([dx, dy]) => isOpen(x + dx!, y + dy!))) continue;
    for (const [dx, dy] of body) covered.add(`${x + dx!},${y + dy!}`);
    waiting.push([x + 1, y], [x - 1, y], [x, y + 1], [x, y - 1]);
  }
  return covered;
}

/** Where the view of somebody who just came in starts, in tiles of the room. */
function viewFromDoor({ door, width, height }: Room): { x: number; y: number } {
  const edge = roomPadding(width, height) ?? { left: 0, top: 0, width, height };
  const start = (at: number, wide: number, all: number) =>
    all <= wide ? (all - wide) / 2 : Math.min(Math.max(at - wide / 2, 0), all - wide);
  return {
    x: start(edge.left + door.x + door.w / 2, VIEW.w, edge.width) - edge.left,
    // Two rows in from the door.
    y: start(edge.top + height - 2.5, VIEW.h, edge.height) - edge.top,
  };
}

/** Every place to sit. */
const seatsIn = ({ pieces }: Room): [x: number, y: number][] =>
  pieces.flatMap(({ prefab, x, y }) => {
    const { w, footprintRows, footprint } = PROPS[prefab] ?? {};
    if (!facesOf(prefab) && !ownSeats.get(prefab)) return [];
    const [left, wide] = [x + (footprint?.x ?? 0), footprint?.w ?? w];
    return Array.from({ length: wide * footprintRows }, (_, i): [number, number] => [
      left + (i % wide),
      y - Math.floor(i / wide),
    ]);
  });

const percent = (part: number, of: number) => `${Math.round((100 * part) / of)}%`;

const notes: string[] = [];
/** Something to look at. It may be meant. */
function note(key: string, what: string, spots: readonly { x: number; y: number }[]): void {
  const first = spots.slice(0, 12).map(({ x, y }) => `(${x}, ${y})`);
  const more = spots.length > first.length ? ` and ${spots.length - first.length} more` : "";
  if (first.length) notes.push(`${key}: ${what} ${first.join(" ")}${more}`);
}

function measure(room: Room, tmj: any, shut: Is) {
  const isFloor: Is = (x, y) =>
    // The row of the door is a step outside.
    y < room.height - 1 && room.tiles[y]?.[x] !== undefined && room.tiles[y]![x] !== "#";
  const isOpen: Is = (x, y) => isFloor(x, y) && !shut(x, y);
  const floor = Array.from({ length: room.width * room.height }, (_, i) => ({
    x: i % room.width,
    y: Math.floor(i / room.width),
  })).filter(({ x, y }) => isFloor(x, y));
  const across = floor.map(({ x }) => x);
  const down = floor.map(({ y }) => y);
  const w = Math.max(...across) - Math.min(...across) + 1;
  const h = Math.max(...down) - Math.min(...down) + 1;
  const open = floor.filter(({ x, y }) => isOpen(x, y));
  const empty = largestRect(room.width, room.height, isOpen);
  const alone = reach(room, isOpen, 1);
  const cutOff = open.filter(({ x, y }) => !alone.has(`${x},${y}`));
  const seats = seatsIn(room);
  const farSeats = seats.filter(
    ([x, y]) => ![-1, 0, 1].some((dx) => [-1, 0, 1].some((dy) => alone.has(`${x + dx},${y + dy}`))),
  );
  note(room.key, "nobody can get to", cutOff);
  note(
    room.key,
    "nobody can sit at",
    farSeats.map(([x, y]) => ({ x, y })),
  );
  const view = viewFromDoor(room);
  const seen = floor.filter(
    ({ x, y }) => x >= view.x && x < view.x + VIEW.w && y >= view.y && y < view.y + VIEW.h,
  ).length;
  const { light } = bake(room.key, structuredClone(tmj), () => undefined);
  const lit = floor.filter(({ x, y }) => {
    const [red] = lightAt(light, (x + 0.5) * TILE, (y + 0.5) * TILE);
    return red! - light.dim[0] > (255 - light.dim[0]) / 4;
  }).length;
  return {
    room: room.key,
    size: `${w}x${h}`,
    floor: floor.length,
    "of its box": percent(floor.length, w * h),
    open: percent(open.length, floor.length),
    "largest empty": `${empty.w}x${empty.h} ${percent(empty.w * empty.h, floor.length)}`,
    "cut off": cutOff.length,
    "two abreast": percent(reach(room, isOpen, 2).size, Math.max(1, alone.size)),
    seats: farSeats.length ? `${seats.length - farSeats.length} of ${seats.length}` : seats.length,
    lamplit: percent(lit, floor.length),
    "from the door": percent(seen, floor.length),
  };
}

if (!asked) {
  console.error("say which module has the maps, such as src/maps/city.ts");
  process.exit(1);
}
const only = option("--only")?.split(",");
const found = new Map(
  Object.values(await inGame(asked))
    .flatMap(roomsIn)
    .filter(({ key }) => !only || only.includes(key))
    .map((room) => [room.key, room]),
);
if (!found.size) {
  console.error(`found no rooms in ${asked}`);
  process.exit(1);
}

let trouble = 0;
const say = (what: string) => {
  trouble++;
  console.log(what);
};
const built = new Map<string, any>();
const measured: ReturnType<typeof measure>[] = [];
for (const [key, room] of found) {
  try {
    const tmj = build(room);
    const shut = shutTiles(tmj);
    for (const { text, at } of roomConcerns(room, shut))
      say(`${key}: ${text}${at ? ` (${at.x}, ${at.y})` : ""}`);
    measured.push(measure(room, tmj, shut));
    built.set(key, tmj);
  } catch (error) {
    say(`${key}: ${(error as Error).message}`);
  }
}
print(measured);
for (const line of notes) console.log(line);
if (measured.length > 1) {
  const boxes = measured.filter((one) => one["of its box"] === "100%").length;
  const sizes = measured.map(({ floor }) => floor).sort((a, b) => a - b);
  console.log(
    `${boxes} of ${measured.length} rooms are plain boxes. Floors run from ${sizes[0]} to ` +
      `${sizes.at(-1)} tiles, the middle one ${sizes[Math.floor(sizes.length / 2)]}.`,
  );
}

/** The rooms as plans, for a later run to compare with. */
const PLANS = "plans.json";
mkdirSync(out, { recursive: true });
writeFileSync(join(out, PLANS), JSON.stringify(Object.fromEntries(found)));
const earlier = option("--against");
const changed: string[] = [];
if (earlier) {
  const before = JSON.parse(readFileSync(resolve(earlier, PLANS), "utf8")) as Record<string, Room>;
  const same = (key: string) => JSON.stringify(before[key]) === JSON.stringify(found.get(key));
  const [known, fresh] = [
    [...found.keys()].filter((key) => before[key]),
    [...found.keys()].filter((key) => !before[key]),
  ];
  changed.push(...known.filter((key) => !same(key)));
  const gone = only ? [] : Object.keys(before).filter((key) => !found.has(key));
  const list = (what: string, keys: string[]) =>
    keys.length ? `${what}: ${keys.join(", ")}. ` : "";
  console.log(
    `${list("Different", changed)}${list("New", fresh)}${list("Gone", gone)}` +
      `As before: ${known.length - changed.length}.`,
  );
}

if (!isSet("--no-pictures")) {
  await laySheets();
  const PNG = png();
  const read = (file: string): Pixels => PNG.sync.read(readFileSync(join(out, file)));
  const write = (file: string, { width, height, data }: Pixels) => {
    const picture = new PNG({ width, height });
    picture.data = Buffer.from(data);
    writeFileSync(join(out, file), PNG.sync.write(picture));
  };
  const sheets = new Map<string, Pixels>();
  const sheetOf = ({ image }: { image: string }): Pixels => {
    if (!sheets.has(image)) sheets.set(image, read(image));
    return sheets.get(image)!;
  };
  /** Multiplies a picture by the light in the room, as the game does: one spot of it for 4 by 4 pixels. */
  const shine = (file: string, light: Light, columns: number): void => {
    const picture = read(file);
    const { width, height, data } = picture;
    const walls = new Set(
      light.solid.flatMap(([at, count]) => Array.from({ length: count }, (_, i) => at + i)),
    );
    for (let y = 0; y < height; y += 4)
      for (let x = 0; x < width; x += 4) {
        const isWall = walls.has(Math.floor(y / TILE) * columns + Math.floor(x / TILE));
        const shade = isWall ? light.dim : lightAt(light, x + 2, y + 2);
        for (let i = 0; i < 16; i++) {
          const at = ((y + (i >> 2)) * width + x + (i % 4)) * 4;
          for (const channel of [0, 1, 2]) data[at + channel]! *= shade[channel]! / 255;
        }
      }
    write(file, picture);
  };

  /** Cuts out what somebody sees who just came in. */
  const lookIn = (key: string): void => {
    const from = read(`${key}-lit.png`);
    const at = viewFromDoor(found.get(key)!);
    const [left, top] = [Math.round(at.x * TILE), Math.round(at.y * TILE)];
    const [width, height] = [VIEW.w * TILE, VIEW.h * TILE];
    const data = new Uint8Array(width * height * 4);
    for (let y = 0; y < height; y++)
      for (let x = 0; x < width; x++) {
        const isIn =
          x + left >= 0 && x + left < from.width && y + top >= 0 && y + top < from.height;
        const start = ((y + top) * from.width + x + left) * 4;
        // Past the edge the dark goes on. The corner of every room is dark.
        const pixel = isIn ? start : 0;
        data.set(from.data.subarray(pixel, pixel + 4), (y * width + x) * 4);
      }
    write(`${key}-door.png`, { width, height, data });
  };

  const drawn: string[] = [];
  await each([...built], async ([key, tmj]) => {
    try {
      await draw(key, tmj);
      const { atlas, light } = bake(key, tmj, sheetOf);
      write(`tilesets/${key}-light.png`, atlas);
      await draw(`${key}-lit`, tmj);
      rmSync(join(out, `${key}-lit-collision.png`), { force: true });
      shine(`${key}-lit.png`, light, tmj.width);
      lookIn(key);
      drawn.push(key);
    } catch (error) {
      say(`no picture of ${key}: ${(error as Error).message.trim().split("\n").at(-1)}`);
    }
  });
  const lit = (name: string, key: string, folder = out) => ({
    name,
    picture: resolve(folder, `${key}-lit`),
  });
  const inOrder = [...built.keys()].filter((key) => drawn.includes(key));
  if (inOrder.length > 1)
    await sheet(
      "rooms",
      0.5,
      inOrder.map((key) => lit(key, key)),
    );
  const pairs = inOrder.filter(
    (key) => changed.includes(key) && existsSync(resolve(earlier!, `${key}-lit.png`)),
  );
  if (pairs.length)
    await sheet(
      "before-after",
      1,
      pairs.flatMap((key) => [
        { ...lit(`${key} before`, key, earlier), row: true },
        lit(`${key} after`, key),
      ]),
    );
  console.log(`The pictures are in ${out}. Look at the ones ending in -door first.`);
}
process.exitCode = trouble ? 1 : 0;
