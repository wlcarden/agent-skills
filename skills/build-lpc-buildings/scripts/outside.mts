/**
 * Draws and measures the outdoors of a game built on Manytowns, without starting the game.
 *
 *   cd <engine>/games/<game>
 *   npx tsx <path to>/outside.mts src/maps/city.ts [--only name] [--at x,y[,x,y]] [--hour 21] [--out folder]
 *                                                  [--against folder] [--no-pictures]
 *
 * The first argument is a module that exports maps in any of these ways: a MapPlan, a function that returns one, or
 * a list or Map of those. --only takes a part of a map's name. Needs what rooms.mts of build-lpc-interiors needs.
 *
 * Each map gets four pictures: <map>-day.png, <map>-night.png with its lamps and lit windows, <map>.png without
 * shadows, and <map>-collision.png with red where nobody can walk. <map>-views.png is what players see who just came
 * out of each door, by night, and who stand at each spot given with --at. Look at that one first.
 *
 * --against takes the folder of an earlier run, and puts each map that is different now beside how it was.
 *
 * The first table has a line for each row of buildings that stand on one line, made with the engine's own building
 * kinds. The second has a line for each door that leads to a room.
 */
import { copyFileSync, existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { join, resolve } from "node:path";
import {
  asked,
  draw,
  each,
  inEngine,
  inGame,
  inMaps,
  isSet,
  laySheets,
  option,
  out,
  png,
  print,
  sheet,
  TILE,
} from "../../build-lpc-interiors/scripts/engine.mts";

/** What a usual screen shows, in tiles, with whoever plays in the middle. */
const VIEW = { w: 30, h: 15 };
/** Lamplight outdoors, as rpgjs/src/client/room-light.ts paints it. */
const LAMPLIGHT = [255, 226, 166];
const STRENGTH = 0.94;

interface Rect {
  x: number;
  y: number;
  w: number;
  h: number;
}
interface Building {
  kind: string;
  x: number;
  y: number;
  width: number;
  depth: number;
  floors: { family: string }[];
  roofRecipe?: string;
  roofFamily: string;
  storefront?: string;
  door?: { prefab: string; col: number };
  windows?: { prefab: string };
  balconies?: { floor: number }[];
  wallRows?: number;
}
interface Piece {
  prefab: string;
  x: number;
  y: number;
  anchor?: number;
  over?: boolean;
}
interface Room {
  key: string;
  width: number;
  tiles: string[];
  door: { x: number; w: number };
}
interface Plan {
  name: string;
  width: number;
  height: number;
  ground: object;
  buildings: Building[];
  pieces: Piece[];
  areas: (Rect & { name: string; exit?: { url: string } })[];
  rooms: Room[];
}
interface Pixels {
  width: number;
  height: number;
  data: Uint8Array;
}
type Spot = { name: string; x: number; y: number };

const { compileMapPlan } = await inMaps("src/plan/compile.ts");
const { placeOf, slugFor } = await inMaps("src/plan/map-plan.ts");
const { buildingBox, doorsOfBuilding, pieceBox, planConcerns } = await inMaps("src/plan/edit.ts");
const { buildingClash } = await inMaps("packs/building-footprint.ts");
const { buildingWindowLayout } = await inMaps("packs/building-bands.ts");
const { PROPS } = await inMaps("packs/prop-prefabs.ts");
const { shutTiles } = await inMaps("studio/shut-tiles.ts");
const { bakeLight } = await inMaps("src/light/bake.ts");
const { roomLightFor } = await inMaps("src/light/room-light.ts");
const { lightTilesByTileset } = await inMaps("src/light/sources.ts");
const { lightFrom, lightOn } = await inEngine("rpgjs/src/shared/room-light.ts");

/** Every map in whatever a module exports. */
function plansIn(value: unknown): Plan[] {
  if (typeof value === "function") {
    if (value.length > 0) return [];
    try {
      return plansIn(value());
    } catch (error) {
      // A helper that isn't a map may well need something we don't have. A map that fails should say so.
      if (/plan|town|map/iu.test(value.name)) console.log(`${value.name}: ${(error as Error).message}`);
      return [];
    }
  }
  if (value instanceof Map) return [...value.values()].flatMap(plansIn);
  if (Array.isArray(value)) return value.flatMap(plansIn);
  const plan = value as Partial<Plan> | undefined;
  return plan && typeof plan === "object" && plan.ground && Array.isArray(plan.buildings) ? [plan as Plan] : [];
}

const meets = (a: Rect, b: Rect): boolean => a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h;
const baseOf = ({ y, depth }: Building): number => y + depth - 1;
const wallOf = ({ floors, storefront }: Building): string =>
  [storefront, ...floors.map(({ family }) => family)].filter(Boolean).join("+");
const storeys = ({ floors, storefront, wallRows }: Building): number =>
  wallRows ? Math.round(wallRows / 3) : floors.length + (storefront ? 1 : 0);
const share = (part: number, of: number) => `${Math.round((100 * part) / Math.max(1, of))}%`;

const notes: string[] = [];
let trouble = 0;

/** Where the engine puts a building's windows, on the map. Only for brick, whose rule is its own. */
function windowsOf(one: Building): Rect[] {
  const art = one.windows && PROPS[one.windows.prefab];
  if (!art || (one.kind !== "banded" && one.kind !== "mansard")) return [];
  const door = one.door && { col: one.door.col, w: PROPS[one.door.prefab]?.w ?? 1 };
  return buildingWindowLayout({
    width: one.width,
    wallFloors: one.floors.length,
    storefront: Boolean(one.storefront),
    window: { w: art.w, h: art.h },
    ...(door ? { door } : {}),
  }).map(({ col, rowsUp }: { col: number; rowsUp: number }) => ({
    x: one.x + col,
    y: baseOf(one) - rowsUp - art.h + 1,
    w: art.w,
    h: art.h,
  }));
}

/** Buildings on one line, from west to east. */
function rowsOf({ buildings }: Plan): Building[][] {
  const rows = new Map<number, Building[]>();
  for (const one of buildings) rows.set(baseOf(one), [...(rows.get(baseOf(one)) ?? []), one]);
  return [...rows.entries()].sort(([a], [b]) => a - b).map(([, row]) => row.sort((a, b) => a.x - b.x));
}

function measureRow(map: string, plan: Plan, row: Building[]) {
  const last = row.at(-1)!;
  const length = last.x + last.width - row[0]!.x;
  const built = row.reduce((sum, { width }) => sum + width, 0);
  const pairs = row.slice(1).map((one, i) => [row[i]!, one] as const);
  const alike = pairs.filter(([a, b]) => wallOf(a) === wallOf(b));
  for (const [a, b] of alike) notes.push(`${map}: neighbors with one wall at x ${a.x} and ${b.x}`);
  const level = pairs.filter(([a, b]) => storeys(a) === storeys(b)).length;
  const ironed = row.filter(({ balconies }) => balconies?.length).length;
  const doors = row.filter(({ door }) => door).length;
  const kinds = new Set(row.map((one) => `${one.width} ${wallOf(one)} ${one.roofRecipe} ${one.roofFamily}`));
  return {
    map,
    "stands on row": baseOf(last),
    fronts: row.length,
    "wall to wall": share(built, length),
    widths: row.map(({ width }) => width).join(" "),
    storeys: row.map(storeys).join(" "),
    "same height next door": `${level} of ${pairs.length}`,
    walls: new Set(row.map(wallOf)).size,
    different: `${kinds.size} of ${row.length}`,
    "doors per 10 tiles": ((10 * doors) / length).toFixed(1),
    ironwork: `${ironed} of ${row.length}`,
  };
}

/** Which building or front a door is in: how wide it is, and where in it the door is. */
function frontAt(plan: Plan, at: Rect): Rect | undefined {
  const own = plan.buildings.find((one) =>
    doorsOfBuilding(plan, one).some(({ door }: { door: Rect }) => meets(door, at)),
  );
  return own ? { x: own.x, y: baseOf(own), w: own.width, h: 1 } : undefined;
}

function measureDoor(map: string, plan: Plan, area: Plan["areas"][number], room: Room) {
  const front = frontAt(plan, area);
  const columns = room.tiles.flatMap((row) => [...row].flatMap((tile, x) => (tile === "#" ? [] : [x])));
  const [west, east] = [Math.min(...columns), Math.max(...columns) + 1];
  const inside = share(room.door.x + room.door.w / 2 - west, east - west);
  return {
    map,
    room: room.key,
    door: `${area.x}, ${area.y}`,
    "front wide": front?.w ?? "?",
    "floor wide": east - west,
    "door along the front": front ? share(area.x + area.w / 2 - front.x, front.w) : "?",
    "along the room": inside,
  };
}

/** What is wrong rather than a matter of taste. */
function faults(map: string, plan: Plan, shut: (x: number, y: number) => boolean): void {
  const say = (text: string) => {
    trouble++;
    console.log(`${map}: ${text}`);
  };
  plan.buildings.forEach((one, i) => {
    for (const other of plan.buildings.slice(i + 1)) {
      const clash = buildingClash(one, other);
      if (clash) say(`the buildings at x ${one.x} and ${other.x} clash (${clash})`);
    }
    const base = baseOf(one);
    const openings: Rect[] = [
      ...windowsOf(one),
      ...doorsOfBuilding(plan, one).map(({ door }: { door: Rect }) => ({ ...door, y: door.y - 1, h: 2 })),
    ];
    for (const piece of plan.pieces.filter(({ anchor, over }) => anchor === base && !over)) {
      const box = pieceBox(piece);
      if (openings.some((opening) => meets(opening, box)))
        say(`${piece.prefab} at ${piece.x}, ${piece.y} hangs across a door or a window`);
    }
  });
  for (const { text, at } of planConcerns(plan, shut)) say(`${text}${at ? ` (${at.x}, ${at.y})` : ""}`);
  for (const area of plan.areas.filter(({ exit }) => exit && placeOf(exit.url)))
    if (shut(area.x, area.y)) say(`the door "${area.name}" is shut (${area.x}, ${area.y})`);
}

if (!asked) {
  console.error("say which module has the maps, such as src/maps/city.ts");
  process.exit(1);
}
const only = option("--only")?.toLowerCase();
const found = new Map<string, Plan>();
for (const plan of Object.values(await inGame(asked)).flatMap(plansIn)) {
  const name = slugFor(plan.name);
  if (!only || name.includes(only) || plan.name.toLowerCase().includes(only)) found.set(name, plan);
}
if (!found.size) {
  console.error(`found no maps in ${asked}`);
  process.exit(1);
}

const built = new Map<string, any>();
const rows: ReturnType<typeof measureRow>[] = [];
const doors: ReturnType<typeof measureDoor>[] = [];
const spots = new Map<string, Spot[]>();
const asks = (option("--at") ?? "").split(",").filter(Boolean).map(Number);
for (const [map, plan] of found) {
  try {
    const { tmj } = compileMapPlan(plan, { slug: map, entityCollections: [] });
    built.set(map, tmj);
    faults(map, plan, shutTiles(tmj));
  } catch (error) {
    trouble++;
    console.log(`${map} can't be built, so there is no picture of it: ${(error as Error).message}`);
    continue;
  }
  rows.push(
    ...rowsOf(plan)
      .filter((row) => row.length > 1)
      .map((row) => measureRow(map, plan, row)),
  );
  const ways = plan.areas.flatMap((area) => {
    const room = plan.rooms.find(({ key }) => area.exit && placeOf(area.exit.url) === key);
    return room ? [{ area, room }] : [];
  });
  doors.push(...ways.map(({ area, room }) => measureDoor(map, plan, area, room)));
  spots.set(map, [
    ...Array.from({ length: Math.floor(asks.length / 2) }, (_, i) => ({
      name: `at ${asks[2 * i]}, ${asks[2 * i + 1]}`,
      x: asks[2 * i]!,
      y: asks[2 * i + 1]!,
    })),
    // Two steps out of the door.
    ...ways.map(({ area, room }) => ({ name: room.key, x: area.x, y: area.y + 2 })),
  ]);
}
if (rows.length) print(rows);
if (rows.length && doors.length) console.log();
if (doors.length) print(doors);
for (const line of notes) console.log(line);

/** The maps as plans, for a later run to compare with. */
const PLANS = "outside.json";
mkdirSync(out, { recursive: true });
writeFileSync(join(out, PLANS), JSON.stringify(Object.fromEntries(found)));
const earlier = option("--against");
const changed: string[] = [];
if (earlier) {
  const before = JSON.parse(readFileSync(resolve(earlier, PLANS), "utf8")) as Record<string, Plan>;
  for (const [map, plan] of found) if (JSON.stringify(before[map]) !== JSON.stringify(plan)) changed.push(map);
  console.log(changed.length ? `Different: ${changed.join(", ")}.` : "Every map is as before.");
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
  const hour = Number(option("--hour") ?? 21);
  // A day with the sun up from 6 to 18, so that the hour alone decides.
  const { sky, lamps } = lightFrom({
    altitude: 60 * Math.sin(((hour - 6) / 12) * Math.PI),
    hourAngle: (hour - 12) * 15,
  });

  /** Multiplies a picture by the light of the hour, as the game does: one spot of it for 4 by 4 pixels. */
  const shine = (file: string, lights: [number, number, number][]): void => {
    const picture = read(file);
    const { width, height, data } = picture;
    for (let y = 0; y < height; y += 4)
      for (let x = 0; x < width; x += 4) {
        const shade = lightOn({ x: x + 2, y: y + 2 }, sky, lights, LAMPLIGHT, STRENGTH * lamps);
        for (let i = 0; i < 16; i++) {
          const at = ((y + (i >> 2)) * width + x + (i % 4)) * 4;
          for (const channel of [0, 1, 2]) data[at + channel]! *= shade[channel]! / 255;
        }
      }
    write(file, picture);
  };

  /** Cuts out what somebody sees who stands there. At a map's edge the view stops. */
  const lookFrom = (map: string, { x, y }: Spot, to: string): void => {
    const from = read(`${map}-night.png`);
    const start = (at: number, wide: number, all: number) =>
      Math.round(Math.min(Math.max(at - wide / 2, 0), Math.max(0, all - wide)) * TILE);
    const left = start(x + 0.5, VIEW.w, from.width / TILE);
    const top = start(y + 0.5, VIEW.h, from.height / TILE);
    const width = Math.min(VIEW.w * TILE, from.width);
    const height = Math.min(VIEW.h * TILE, from.height);
    const data = new Uint8Array(width * height * 4);
    for (let row = 0; row < height; row++) {
      const begin = ((row + top) * from.width + left) * 4;
      data.set(from.data.subarray(begin, begin + width * 4), row * width * 4);
    }
    write(to, { width, height, data });
  };

  await each([...built], async ([map, tmj]) => {
    await draw(map, tmj);
    const columns = new Map(tmj.tilesets.map((one: any) => [one.name, one.columns]));
    const lit = lightTilesByTileset((name: string) => columns.get(name));
    const atlas = { name: `${map}-light`, image: `tilesets/${map}-light.png` };
    const baked = bakeLight(tmj, sheetOf, lit, [], atlas, "sun");
    write(atlas.image, baked.atlas);
    const { lights } = roomLightFor(tmj.tilesets, baked, "sun");
    await draw(`${map}-day`, tmj);
    rmSync(join(out, `${map}-day-collision.png`), { force: true });
    copyFileSync(join(out, `${map}-day.png`), join(out, `${map}-night.png`));
    shine(`${map}-night.png`, lights);
    const views = spots.get(map)!.map((spot, i) => {
      const picture = `${map}-view-${i + 1}`;
      lookFrom(map, spot, `${picture}.png`);
      return { name: spot.name, picture };
    });
    if (views.length) await sheet(`${map}-views`, 0.95, views);
    for (const { picture } of views) rmSync(join(out, `${picture}.png`));
  });
  for (const map of changed.filter((one) => built.has(one) && existsSync(resolve(earlier!, `${one}-day.png`))))
    await sheet(
      `${map}-before-after`,
      1,
      [`${map}-day`, `${map}-night`].flatMap((picture) => [
        { name: `${picture} before`, picture: resolve(earlier!, picture), row: true },
        { name: `${picture} after`, picture },
      ]),
    );
  console.log(`The pictures are in ${out}. Look at the ones ending in -views first.`);
}
process.exitCode = trouble ? 1 : 0;
