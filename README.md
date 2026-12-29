# Agent skills

Skills for Claude: folders of instructions and scripts that Claude reads when a task calls for them.

| Skill                                                      | What it is for                                                      |
| ---------------------------------------------------------- | ------------------------------------------------------------------- |
| [build-lpc-interiors](skills/build-lpc-interiors/SKILL.md) | Planning, furnishing, lighting and checking rooms in LPC pixel art. |

**build-lpc-interiors** says how big a room should be, which shape suits it, where the ways and the focal point go, how
to group furniture and light it, and what to check at the end. Most of it holds for any top-down tile game. For games
built on [Manytowns](https://github.com/manytowns/manytowns) it has scripts that draw and measure every room, and
compare them with how they were before, without starting the game.

## Use a skill

**In Claude Code**, in a terminal:

```bash
claude plugin marketplace add wlcarden/agent-skills
claude plugin install pixel-art@wlcarden-skills
```

Then ask for what you need, such as "the bakery looks empty, do something about it". Claude picks the skill when it
fits. To start it yourself, type `/pixel-art:build-lpc-interiors`.

**For everybody who works on one repository**, copy the skill's folder into its `.claude/skills/` and commit it.

**On claude.ai**, make a ZIP file of the skill's folder. Open [Plugins](https://claude.ai/plugins), then **Add** and
**Upload plugin**.

## Add a skill

Put a folder with a `SKILL.md` into `skills/`, name it in `.claude-plugin/marketplace.json` and in the table above, and
run `claude plugin validate .`. This repository is public, so a skill holds what any project can use: nothing about
private projects, and no art that may not be passed on.
