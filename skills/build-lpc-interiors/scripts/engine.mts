/** What the other scripts share: the engine round the game in the current folder, and its pictures. */
import { execFile } from "node:child_process";
import {
  copyFileSync,
  existsSync,
  mkdirSync,
  readdirSync,
  rmSync,
  symlinkSync,
  writeFileSync,
} from "node:fs";
import { createRequire } from "node:module";
import { availableParallelism } from "node:os";
import { join, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { promisify } from "node:util";

export const TILE = 32;

// Whoever reads only the first lines, as with "| head", is no fault.
process.stdout.on("error", () => process.exit());

const args = process.argv.slice(2);
export const asked = args[0]?.startsWith("--") ? undefined : args[0];
export const isSet = (name: string): boolean => args.includes(name);
export const option = (name: string): string | undefined =>
  isSet(name) ? args[args.indexOf(name) + 1] : undefined;
export const out = resolve(option("--out") ?? "/tmp/rooms");

const game = process.cwd();
const engine = resolve(game, "../..");
const from = createRequire(join(game, "package.json"));
export const load = (path: string) => import(pathToFileURL(path).href);
export const inEngine = (path: string) => load(join(engine, path));
export const inGame = (path: string) => load(resolve(game, path));
export const inMaps = (path: string) => load(from.resolve(`@manytowns/wa-maps/${path}`));
export const png = () =>
  createRequire(from.resolve("@manytowns/wa-maps/src/build-lib.ts"))("pngjs").PNG;

if (!existsSync(join(engine, "packages/wa-maps"))) {
  console.error("run this from a game's folder in the engine: <engine>/games/<game>");
  process.exit(1);
}
if (existsSync(join(game, "src/rooms.ts"))) {
  const { useGameRooms } = await inMaps("src/game-rooms.ts");
  const { rooms } = await inGame("src/rooms.ts");
  if (rooms) useGameRooms(rooms);
}
const { shippedPacks } = await inMaps("packs/shipped.ts");
const { rewritePackGeometry } = await inMaps("src/build-lib.ts");
rewritePackGeometry(shippedPacks());
const { compileRoomPlan } = await inMaps("src/plan/compile-room.ts");

const { gamePropLayers } = await inMaps("src/game-props.ts");
/** Which way people look who sit on a piece of the game's own. The engine's facesOf only knows the engine's. */
export const ownSeats = new Map<string, string | undefined>(
  gamePropLayers()
    .flatMap(({ sheets }: { sheets: { prefabs: object }[] }) => sheets)
    .flatMap(({ prefabs }: { prefabs: object }) => Object.entries(prefabs))
    .map(([name, { seat }]: [string, { seat?: string }]) => [name, seat]),
);

/** Rows in plain columns, each as wide as it has to be. */
export function print(rows: readonly Readonly<Record<string, string | number>>[]): void {
  const heads = Object.keys(rows[0] ?? {});
  const lines = [heads, ...rows.map((row) => heads.map((head) => String(row[head])))];
  const wide = heads.map((_, i) => Math.max(...lines.map((line) => line[i]!.length)));
  for (const line of lines)
    console.log(
      line
        .map((cell, i) => cell.padEnd(wide[i]!))
        .join("  ")
        .trimEnd(),
    );
}

/** A room as the engine builds it, without the dark edge round a small one. */
export const build = (room: unknown): any =>
  compileRoomPlan(room, { slug: "rooms", entityCollections: [], unpadded: true }).tmj;

/** Puts the finished sheets where a map built here looks for them, without the fingerprints in their names. */
export async function laySheets(): Promise<void> {
  const sheets = join(out, "tilesets");
  mkdirSync(sheets, { recursive: true });
  const folders = [join(engine, "assets/map-sheets/tilesets"), join(game, "map-sheets/tilesets")];
  for (const folder of folders.filter((one) => existsSync(one)))
    for (const name of readdirSync(folder).filter((one) => one.endsWith(".png"))) {
      const at = join(sheets, name.replace(/\.[0-9a-f]{16}\.png$/u, ".png"));
      rmSync(at, { force: true });
      try {
        symlinkSync(join(folder, name), at);
      } catch {
        copyFileSync(join(folder, name), at);
      }
    }
  const { SYNTHETIC_PACK, writeSyntheticPng } = await inMaps("src/synthetic-pack.ts");
  writeSyntheticPng(join(out, SYNTHETIC_PACK.image));
}

const run = promisify(execFile);
/** Draws a built map into <name>.png, and <name>-collision.png with red where nobody can walk. */
export async function draw(name: string, tmj: unknown): Promise<void> {
  const [map, picture] = [join(out, `${name}.tmj`), join(out, `${name}.png`)];
  writeFileSync(map, JSON.stringify(tmj));
  const painter = join(engine, "packages/wa-maps/tools/render-preview.py");
  await run("python3", [painter, map, picture, "1"]);
}
/** Removes what `draw` made, where only a sheet of it is wanted. */
export const undraw = (name: string): void => {
  for (const end of [".png", "-collision.png", ".tmj"])
    rmSync(join(out, name + end), { force: true });
};

const pictures = fileURLToPath(new URL("pictures.py", import.meta.url));
/** Writes names into <name>.png, each below a spot given in tiles. A spot without a name gets a person. */
export const label = (
  name: string,
  spots: readonly { name?: string; x: number; y: number }[],
): Promise<unknown> =>
  run("python3", [pictures, "label", join(out, `${name}.png`), JSON.stringify(spots)]);

/** Puts pictures side by side into <name>.png, all at one scale and with their names. `row` starts a new row. */
export const sheet = (
  name: string,
  scale: number,
  shown: readonly { name: string; picture: string; row?: boolean }[],
): Promise<unknown> => {
  const files = shown.map(({ name: title, picture, row }) => ({
    name: title,
    row,
    file: resolve(out, `${picture}.png`),
  }));
  const to = join(out, `${name}.png`);
  return run("python3", [pictures, "sheet", to, String(scale), JSON.stringify(files)]);
};

/** Runs `work` on each of them, a few at a time. */
export async function each<T>(all: readonly T[], work: (one: T) => Promise<void>): Promise<void> {
  const waiting = [...all];
  const next = async (): Promise<void> => {
    for (let one = waiting.shift(); one !== undefined; one = waiting.shift()) await work(one);
  };
  await Promise.all(Array.from({ length: availableParallelism() }, next));
}
