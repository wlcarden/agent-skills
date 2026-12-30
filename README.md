# Agent skills

Skills for Claude: folders of instructions and scripts that Claude reads when a task calls for them.

| Skill                                                      | What it is for                                                                                      |
| ---------------------------------------------------------- | --------------------------------------------------------------------------------------------------- |
| [build-lpc-interiors](skills/build-lpc-interiors/SKILL.md) | Planning, furnishing, lighting and checking rooms.                                                  |
| [build-lpc-buildings](skills/build-lpc-buildings/SKILL.md) | House fronts, rows, shops and landmarks, and matching them to the rooms inside.                     |
| [build-lpc-outdoors](skills/build-lpc-outdoors/SKILL.md)   | Streets, squares, parks and waterfronts: ground, planting, furniture, light.                        |
| [dress-lpc-people](skills/dress-lpc-people/SKILL.md)       | A cast in which everybody can be told apart: clothes, colors, and new pieces that move with people. |
| [pixel-art-scout](skills/pixel-art-scout/SKILL.md)         | Finding art from outside to fill a gap, and judging a pack by look, license and fit.                |
| [cut-art-sheets](skills/cut-art-sheets/SKILL.md)           | Turning a sheet of art into pieces people can find: boxes, names, looks, sizes, ground that joins.  |
| [fit-lpc-pieces](skills/fit-lpc-pieces/SKILL.md)           | Drawing a piece, or making bought and free art fit: scale, angle, shadow, color, license.           |

They are for top-down pixel art in the style of the Liberated Pixel Cup (LPC), and split by what you decide, not by
tileset. The first four fill a world with rooms, houses, streets and people. The last three bring the art for it: find
it, cut it, make it fit. Most of what they say holds for any top-down tile game.

For games built on [Manytowns](https://github.com/manytowns/manytowns), the skills for rooms, buildings and streets have
scripts that draw and measure every map, and compare it with how it was before, without starting the game. The scripts
for people, sheets and pieces need only Python with Pillow. They draw a cast from all sides and say what is wrong with
it, find what is on a sheet and lay out its ground, and show a piece beside a person.

## Use a skill

**In Claude Code**, in a terminal:

```bash
claude plugin marketplace add wlcarden/agent-skills
claude plugin install pixel-art@wlcarden-skills
```

Then ask for what you need, such as "the bakery looks empty, do something about it". Claude picks the skill when it
fits. To start it yourself, type `/pixel-art:build-lpc-interiors`.

**For everybody who works on one repository**, copy the skill's folder into its `.claude/skills/` and commit it. The
three `build-lpc` skills share scripts, so copy those together, and `fit-lpc-pieces` with them.

**On claude.ai**, make a ZIP file of the skill's folder. Open [Plugins](https://claude.ai/plugins), then **Add** and
**Upload plugin**.

## Add a skill

Put a folder with a `SKILL.md` into `skills/`, name it in `.claude-plugin/marketplace.json` and in the table above, and
run `claude plugin validate .`. This repository is public, so a skill holds what any project can use: nothing about
private projects, and no art that may not be passed on.
