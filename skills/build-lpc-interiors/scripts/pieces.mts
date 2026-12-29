/**
 * Shows the pieces that can stand in a room, by name, before you place any.
 *
 *   cd <engine>/games/<game>
 *   npx tsx <path to>/pieces.mts "BAR_|STOOL" [--seats] [--lights] [--out folder] [--no-pictures]
 *
 * The first argument is a pattern for names. With --seats only what people can sit on, with --lights only what
 * gives light; the pattern may be left out then. Prints each piece's size and how it is placed, and draws all
 * of them with their names into pieces.png, each row beside a figure as tall as people are.
 */
import { join } from "node:path";
import {
  asked,
  build,
  draw,
  inEngine,
  inMaps,
  isSet,
  label,
  laySheets,
  out,
  ownSeats,
  print,
} from "./engine.mts";

if (!asked && !isSet("--seats") && !isSet("--lights")) {
  console.error('say which pieces, such as "BAR_|STOOL", or --seats or --lights');
  process.exit(1);
}
interface Prefab {
  w: number;
  h: number;
  footprintRows: number;
  footprint?: { x: number; w: number };
  class?: string;
}
const { PROPS } = await inMaps("packs/prop-prefabs.ts");
const { litProps } = await inMaps("src/light/room-light.ts");
const { facesOf } = await inEngine("packages/api/src/asset-registry/seats.ts");
const lights = litProps();
const faces = (name: string): string => facesOf(name) ?? ownSeats.get(name) ?? "";
const pattern = new RegExp(asked ?? "", "u");
const pieces = (Object.entries(PROPS) as [string, Prefab][]).filter(
  ([name]) =>
    pattern.test(name) &&
    (!isSet("--seats") || faces(name)) &&
    (!isSet("--lights") || lights.has(name)),
);
if (!pieces.length) {
  console.error(`no such piece: ${asked ?? ""}`);
  process.exit(1);
}
const place = ({ class: kind = "prop", footprint, w, footprintRows }: Prefab): string => {
  if (kind === "wall-mount") return "on the wall";
  if (kind === "drape") return "on something";
  if (kind === "ground-decal" || !footprintRows) return "flat";
  return `stands on ${footprint?.w ?? w}x${footprintRows}`;
};
print(
  pieces.map(([name, prefab]) => ({
    piece: name,
    size: `${prefab.w}x${prefab.h}`,
    placed: place(prefab),
    "sits facing": faces(name),
    "light reaches": lights.get(name)?.radius ?? "",
  })),
);

if (!isSet("--no-pictures")) {
  const WIDE = 56;
  // The first column is for the people.
  const START = 3;
  const spots: { name: string; x: number; y: number }[] = [];
  const people: { x: number; y: number }[] = [];
  let row: [string, Prefab][] = [];
  let [x, top] = [START, 3];
  /** Lines a row up along its feet. */
  const finishRow = (): void => {
    const deep = Math.max(2, ...row.map(([, { h }]) => h));
    const y = top + deep - 1;
    people.push({ x: START - 2, y });
    let at = START;
    for (const [name, { w }] of row) {
      spots.push({ name, x: at, y });
      at += Math.max(w, 4) + 1;
    }
    [x, top, row] = [START, top + deep + 2, []];
  };
  for (const piece of pieces) {
    const wide = Math.max(piece[1].w, 4) + 1;
    if (row.length && x + wide > WIDE) finishRow();
    row.push(piece);
    x += wide;
  }
  finishRow();
  const { blankRoom } = await inMaps("src/plan/edit-room.ts");
  const { ROOM_WALLS } = await inMaps("src/plan/compile-room.ts");
  const room = blankRoom({
    key: "pieces",
    name: "Pieces",
    width: WIDE + 2,
    height: top + 2,
    walls: ROOM_WALLS[0].id,
    floor: "Boards",
    doorWidth: 1,
  });
  await laySheets();
  await draw(
    "pieces",
    build({ ...room, pieces: spots.map(({ name, ...at }) => ({ prefab: name, ...at })) }),
  );
  const names = spots.map(({ name, x: at, y }) => ({ name, x: at, y: y + 1 }));
  await label("pieces", [...names, ...people]);
  console.log(`The picture is ${join(out, "pieces.png")}.`);
}
