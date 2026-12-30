/**
 * Shows what a building can be made of, before you choose: every wall, roof, shopfront, door and window.
 *
 *   cd <engine>/games/<game>
 *   npx tsx <path to>/fronts.mts [--out folder]
 *
 * Draws walls.png, roofs.png, shopfronts.png, cabins.png, doors.png and windows.png. Each building has its name
 * below it, and stands beside a figure as tall as people are. The names are what a building in a map's plan takes.
 */
import { join } from "node:path";
import { draw, each, inMaps, label, laySheets, out, undraw } from "../../build-lpc-interiors/scripts/engine.mts";

const { blankPlan } = await inMaps("src/plan/edit.ts");
const { compileMapPlan } = await inMaps("src/plan/compile.ts");
const { buildingRiseRows } = await inMaps("packs/building-footprint.ts");
const { minBuildingWidth, roofFamiliesOf, roofRecipes, STOREFRONT_FAMILIES, wallFamilies } =
  await inMaps("packs/building-bands.ts");
const { TIMBER_RECIPES, TIMBER_ROOF_FAMILIES, TIMBER_WALL_FAMILIES } = await inMaps("packs/timber-buildings.ts");
const { FRONT_PREFABS } = await inMaps("packs/brick-fronts.ts");
const { buildingDoorPrefabs, buildingWindowPrefabs } = await inMaps("packs/prop-prefabs.ts");

interface Sample {
  name: string;
  building: Record<string, any>;
}
const ids = (list: readonly { id: string }[]): string[] => list.map(({ id }) => id);
const [WALL] = ids(wallFamilies());
const BRICK = {
  kind: "banded",
  width: 5,
  depth: 1,
  roofRecipe: "side-gable",
  roofFamily: "slate-mauve",
  floors: [{ family: WALL }],
};
const CABIN = {
  kind: "timber",
  width: 6,
  depth: 1,
  roofRecipe: "steep-gable",
  roofFamily: TIMBER_ROOF_FAMILIES[0].id,
  floors: [{ family: TIMBER_WALL_FAMILIES[0].id }],
};
const wide = (kind: string, recipe: string): number => {
  const least = minBuildingWidth(kind, recipe);
  return kind === "timber" ? Math.max(6, least + (least % 2)) : Math.max(5, least);
};

const brickRoofs = roofRecipes()
  .filter(({ experimental }: { experimental?: boolean }) => !experimental)
  .flatMap(({ id }: { id: string }) =>
    // Every shape once, and every color on one of them.
    (id === "side-gable" || id === "flat" ? ids(roofFamiliesOf(id)) : ids(roofFamiliesOf(id)).slice(0, 1)).map(
      (family): Sample => ({
        name: `${id} / ${family}`,
        building: { ...BRICK, width: wide("banded", id), roofRecipe: id, roofFamily: family },
      }),
    ),
  );
const names = (list: readonly { name: string }[]): string[] => list.map(({ name }) => name);
/** Something to try a door or window on. Cabins have room for the widest. */
const frontFor = (name: string) => (name in FRONT_PREFABS ? BRICK : { ...CABIN, width: 8 });

const SHEETS: Readonly<Record<string, Sample[]>> = {
  walls: ids(wallFamilies()).map((family) => ({
    name: family,
    building: { ...BRICK, floors: [{ family }, { family }] },
  })),
  roofs: brickRoofs,
  shopfronts: ids(STOREFRONT_FAMILIES).flatMap((storefront) =>
    [false, true].map((shopLit) => ({
      name: shopLit ? `${storefront} shopLit` : storefront,
      building: { ...BRICK, width: 7, storefront, shopLit, door: { prefab: "DOOR_TOWN_WHITE", col: 3 } },
    })),
  ),
  cabins: [
    ...Object.keys(TIMBER_RECIPES).map((id) => ({
      name: id,
      building: { ...CABIN, width: wide("timber", id), roofRecipe: id },
    })),
    ...ids(TIMBER_ROOF_FAMILIES).map((id) => ({ name: `roof ${id}`, building: { ...CABIN, roofFamily: id } })),
    ...ids(TIMBER_WALL_FAMILIES).map((id) => ({
      name: `wall ${id}`,
      building: { ...CABIN, floors: [{ family: id }] },
    })),
  ],
  doors: names(buildingDoorPrefabs()).map((name) => ({
    name,
    building: { ...frontFor(name), door: { prefab: name, col: 2 } },
  })),
  windows: names(buildingWindowPrefabs()).map((name) => ({
    name,
    building: { ...frontFor(name), windows: { prefab: name } },
  })),
};

const WIDE = 84;
await laySheets();
await each(Object.entries(SHEETS), async ([name, samples]) => {
  const buildings: object[] = [];
  const labels: { name?: string; x: number; y: number }[] = [];
  let row: Sample[] = [];
  let [x, top] = [3, 1];
  const finish = (): void => {
    if (!row.length) return;
    const y = top + Math.max(...row.map(({ building }) => buildingRiseRows({ ...building, x: 0, y: 40 })));
    labels.push({ x: 1, y });
    let at = 3;
    for (const { name: title, building } of row) {
      buildings.push({ ...building, x: at, y });
      labels.push({ name: title, x: at, y: y + 1 });
      at += building.width + 3;
    }
    [x, top, row] = [3, y + 4, []];
  };
  for (const sample of samples) {
    if (x + sample.building.width + 3 > WIDE) finish();
    row.push(sample);
    x += sample.building.width + 3;
  }
  finish();
  const plan = { ...blankPlan(name, WIDE, Math.max(20, top)), buildings };
  try {
    await draw(name, compileMapPlan(plan, { slug: name, entityCollections: [] }).tmj);
    await label(name, labels);
    console.log(`${join(out, `${name}.png`)}: ${samples.length}`);
  } catch (error) {
    undraw(name);
    console.log(`${name}: ${(error as Error).message.trim().split("\n").at(-1)}`);
    process.exitCode = 1;
  }
});
