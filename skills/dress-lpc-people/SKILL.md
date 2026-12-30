---
name: dress-lpc-people
description: Plan, dress, color and check people in LPC-style pixel art, or draw clothes that fit in every move. Use when making characters, or when a cast looks random or alike. Not for props or finding art.
---

# Dress LPC people

An LPC person is 30 dots wide and 47 tall, and players give them a second. In that second they see an outline, a head,
the color of the top, and what is in the hand. Most weak casts are dressed one by one, or by dice: loud hair, four
colors each, and nothing that says who anybody is. Work the other way round. Say in a line who each of them is, plan the
whole cast in a table, give each one thing people will remember, and keep the rest quiet.

This is for people put together from the parts of the
[Universal LPC library](https://github.com/LiberatedPixelCup/Universal-LPC-Spritesheet-Character-Generator): frames of
64 px, four sides, clothes in layers. It comes with a script that draws a whole cast without a game and names what is
wrong with it. For things rather than people, use `fit-lpc-pieces`.

## Order of work

1. Draw the cast that is there, everybody on one picture. Keep it for a before and after.
2. Write a line for each person, then the table of the cast.
3. Choose heads and tops first: outline, hair or hat, the top layer and its color. Then the rest, quieter.
4. Draw it. Read what the script says. Then look: by day, at night, in gray, as black shapes, from behind.
5. Look at the moves the game uses, such as sitting. Clothes go missing there.
6. Change it. Plan on two or three rounds.

## The brief

Answer in a line for each person:

- What do they do here, and what would tell a stranger so from across the street?
- What is the one thing people will call them by, "the one with the green hat"?
- Where do they stand, on what ground, beside whom?
- Whom do they belong with?
- What may not change? Players know people by sight. Of somebody they know already, keep the hair or hat and the color
  of the top.

Then fill in a table, and read it column by column:

| Who          | Body, skin       | Hair or hat         | Top                       | Below           | One thing             |
| ------------ | ---------------- | ------------------- | ------------------------- | --------------- | --------------------- |
| carrier      | woman, light     | ginger, blue bowler | navy shirt                | pale trousers   | white scarf, big pack |
| farmer       | man, brown       | white, full beard   | forest shirt              | tan overalls    | the beard             |
| runner       | teen, black      | two bunches         | yellow T-shirt            | blue shorts     | white shoes           |
| smith        | broad man, olive | black, cropped      | white shirt               | leather apron   | black gloves          |
| cloth seller | woman, olive     | teal headscarf      | white shirt               | teal skirt      | scarf and skirt match |
| clerk        | man, light       | brown, parted       | pale jacket               | charcoal        | round glasses, a tie  |
| ranger       | man, black       | green hat           | tan jacket on white shirt | forest trousers | the hat               |

Where two rows read alike in the third and fourth columns, change one now.

## What people see

We changed one thing at a time on the same person and measured how different they looked, from the front and from
behind. 0 is the same picture. Two people of one cast are usually about 0.4 apart.

| What changes                                                      | How far apart |
| ----------------------------------------------------------------- | ------------- |
| Another body, a jacket, a strong color on top                     | 0.15          |
| A vest, a top in a lighter or darker gray, hair color, a cap      | 0.10          |
| Long hair, gray hair, an afro, overalls                           | 0.07 to 0.09  |
| Tan trousers instead of dark ones, cornrows                       | 0.05          |
| Skin                                                              | 0.04          |
| Navy trousers instead of dark ones, a belt, shoes, a tie, glasses | 0.01 to 0.03  |
| Beard, mustache, eyes                                             | under 0.01    |

- Anybody who may stand beside somebody else differs in two things of the first three rows.
- Shoes, glasses and beards are for those who come close. They make somebody a person, not somebody you find again.
- Under 12 dots nobody sees it: rings, earrings, brows, socks, a small mustache, the color of the eyes.
- People have a back. A tie, a scarf and glasses are gone from there, an apron is a third of what it was. Hair, hats,
  jackets, packs and capes stay. Whoever is known by an apron needs hair or a hat too.
- The number finds doubles. It doesn't find good casts: twelve people rolled by dice were as far apart as the twelve we
  planned, and you couldn't say of one of them what they do.

## Outline

Look at the black shapes. A few people in a cast should be known by theirs alone:

- What changes it: a hat with a brim, big or tall hair, bunches, a long skirt, a cape, a pack seen from the side, a cane
  or a tool in the hand.
- What doesn't: everything flat on the body. Two men in a shirt and in a jacket are one shape.
- Give an outline to those people look for: the shopkeeper, the guard, whoever has the quest. If everybody has a tall
  hat, nobody does.
- Hair under a hat has to go under it. Plain, buzzcut, cornrows, natural, long, bob, ponytail, bangs and bun, and long
  dreadlocks do. Afro, short dreadlocks, fades, spikes, topknot and a high ponytail stick out on top.
- A hat needs another brightness than the hair, and both another than the face. A yellow cap on ginger hair is a lump.

## Color

**One strong color for each person, and it goes on top or on the head.** Everything else is quiet: gray, brown, navy,
white, charcoal. Two strong colors only where they are the point.

- **Top and bottom come from different groups of brightness**, or a person turns into one block:
  - light: white, sky, yellow, slate, tan, orange
  - middle: teal, pink, lavender, gray, blue, walnut, bluegray, green
  - dark: leather, red, rose, brown, navy, maroon, charcoal, purple, forest, black
- **These are one color at this size:** brown, leather and rose. Gray and bluegray. White and sky. Maroon, red and rose.
  Black and charcoal. Slate and tan. Don't tell two people apart by them.
- **Some cloth and hair vanishes on some skin**, and people look bare or bald from afar:

  | Skin   | Cloth to keep away from it   | Hair to keep away from it                   |
  | ------ | ---------------------------- | ------------------------------------------- |
  | light  | none                         | platinum                                    |
  | amber  | yellow                       | gold, platinum                              |
  | olive  | orange, tan                  | ginger, ash, carrot, blonde, sandy          |
  | taupe  | walnut                       | ginger, ash                                 |
  | bronze | walnut, leather, pink        | light brown                                 |
  | brown  | walnut, leather, brown, rose | light brown                                 |
  | black  | black, charcoal              | dark gray, dark brown, black if it is short |

  Another layer between them helps: a white collar under a brown jacket. Brown shoes on brown legs look like bare feet.

- **Something light close to a dark face**, such as a shirt, a scarf or a collar, and something dark close to a pale
  one. At night it is all you see.
- Hair in blue, pink or green is for those whose story it is. One or two in a cast, not every third.
- Choose six to eight cloth colors for a town, and keep one of them for those who belong together, such as the watch.
- Don't put anybody in the color of their floor: green on grass, brown on boards.

## What says what they do

The signs stand in this order: what they hold, what they wear on top of everything, what is on the head, and then where
they stand. A smith at an anvil needs less than one in the street.

| Who               | What to take                                                                                  |
| ----------------- | --------------------------------------------------------------------------------------------- |
| Smith, tanner     | `torso_aprons_apron` in leather over a white shirt, `arms_gloves`, a muscular body            |
| Shopkeeper, baker | the same apron in a strong color, `beards_walrus` or a scarf, `heads_human_male_plump`        |
| Farmer, mechanic  | `torso_aprons_overalls` over a shirt in another brightness                                    |
| Clerk, doctor     | `torso_jacket_collared` in white, `neck_necktie`, `facial_glasses_round`                      |
| Waiter, gambler   | `torso_clothes_vest` or `vest_open` over white, `legs_formal`                                 |
| Carrier, traveler | `backpack_squarepack` or `backpack`, boots, a scarf                                           |
| Ranger, hunter    | `hat_cap_bonnie`, a jacket in tan, boots                                                      |
| Somebody old      | `heads_human_female_elderly` or white hair, `weapon_polearm_cane`, a long skirt or a cardigan |
| Somebody well off | `hat_formal_tophat` or `bowler`, `torso_jacket_frock`, one deep color                         |

- **Never choose a part by its name alone.** `hat_cap_leather` is an archer's hat with a red feather.
  `torso_jacket_trench` comes only in gray. The white jacket is beige. `parts` in the script draws a whole kind with its
  names.
- Hats are nearly all from old times. The bowler, top hat, bonnie and bandanas pass today. There are no caps with a peak
  and no knitted ones: draw them, see below.
- One sign that is wrong for the job is a story: a clerk with a soldier's boots. Two are a mistake.
- **A group** shares two things above the waist, such as a sash and its color, and differs in three: body, hair,
  trousers. Uniforms from head to foot are for soldiers. Whoever breaks the rule is their leader, or not one of them.

## Everybody lives here

A real place has all kinds of people. By chance or habit a cast doesn't, so plan it: count skins, ages, bodies and hair
in the table before anything is drawn.

- All skins and all kinds of hair in all jobs, the important ones too. For tight curls there are afro, natural,
  cornrows, dreadlocks, twists and fades.
- Old people, teens and broad people. Glasses, canes and wheelchairs, on people with a job and a name. A wheelchair
  isn't slower and isn't a joke.
- Headscarves and beards belong to people, not to a type of villain.
- What the library lacks shows whom nobody drew: heavy bodies, clothes for pregnant women and for children. Say so
  rather than leave them out without a word.

## Bodies

| Body     | Clothes there are                                          | Mind                                                                                                             |
| -------- | ---------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| male     | 28 tops, 16 for the legs, 6 jackets, 2 vests               |                                                                                                                  |
| female   | 29 tops, 18 for the legs, 4 dresses, a tabard for a jacket | for a coat or a vest take the male body with `heads_human_female`: it looks right                                |
| muscular | 7 for the legs, otherwise it wears the male cut            | while shooting and waving it isn't drawn. With the arms of one body and the sleeves of another, people have four |
| teen     | 22 tops, 17 for the legs, 2 dresses                        | the color of the eyes is a few dots off from the side                                                            |
| pregnant | 4 tops, 12 for the legs                                    | doesn't sit or run in a shirt                                                                                    |
| child    | 1 shirt, 2 for the legs, no hats, no shoes                 | only walks                                                                                                       |

- A stout man is the male body with `heads_human_male_plump` and an apron. There is no heavy body.
- **Don't make a body wider by stretching it.** Widening only belly or hips drags the hands along and leaves jagged
  edges. A heavy body has to be drawn, and then every piece of clothing for it.
- Taller, shorter, broader is fine as a whole: 75 to 130%, width and height within 15 of each other, or the face looks
  squashed. Rows of dots can go out of or into the legs and the trunk, and the face stays as it is.

## Layers

What lies further in front has a higher number. From the back to the front: cape, pack and tail behind the body 5, body
10, socks 14, shoes 15, trousers and skirts 20, boots 25, dress 30, shirt and apron 35, overalls 38, vest 45, jacket 55,
sash 65, belt and gloves 70, necklace 80, cape in front 85, neck 90, head 100, eyes 105, beard 110, glasses 115, hair
120, headband 125, hat 130, tools 140 and more.

- Shoes go under trousers, boots over them. Boots go over long skirts too, and turn those into trousers: take shoes.
- Overalls hide trousers, a buttoned coat hides everything. Choose what shows, and leave the rest plain.
- **Two shirts make a jacket or a vest.** `torso_clothes_longsleeve2_cardigan` over `longsleeve` looks like an open
  jacket, and `sleeveless2_cardigan` like a vest. Both have every move and are drawn for women, which jackets and vests
  aren't. The library's own web page allows only one shirt, so give the second another kind and the number 45.
- Whatever lies in front of the body and behind it, such as a cape or long hair, has two layers. Take both.

## Moves

The library has every move for hair, hats, heads, plain shirts, trousers and shoes. For the rest it has walking and
fighting, but **no sitting, running or waving**: all jackets, vests, dresses, capes, packs, belts, all aprons but
overalls and suspenders, formal shirts, blouses, tunics, robes, long skirts in part, canes and most tools. In a plain
game these vanish when somebody sits down, and people sit in their shirts.

- Dress people for what they do. Guests in a bar wear shirts, cardigans, overalls and a tie. The coat is for the street.
- Look at every frame of the moves you use. In the pictures of the script bare skin is bright green, so a gap shows.
- A garment that belongs to another body looks right standing and goes wrong in some move. Look at arms above all.

## Drawing new clothes

1. **Look for something of the same cut that has every move.** Another color, or a second layer over it, is often
   enough.
2. **On the head, four drawings are enough**: from behind, left, front, right. The head keeps its shape in every move
   and only travels. The library's own hats and hair are made that way. `follow` puts yours where the head is. Only when
   somebody falls, the head bows: draw the last four frames of that yourself.
3. **On the body, never move a drawing along.** We did that with a vest. In 160 of 234 frames it lay over an arm that
   should have been in front, or slipped. Cut it from a garment that has every move instead: take its sheets, and change
   them by a rule that finds its place in each frame, such as "from the lowest dot of the neckline down to the hem, a
   dark line, and a button every second dot". That took 25 lines, and no frame was wrong.
4. Draw the left side and mirror it. Only what has a side, such as a bag or a sash, is drawn twice.

Measures and rules for a new piece:

- Counted from 0, the head is in columns 21 to 42 and rows 15 to 35 of its frame. A cap is the skull and one dot more
  all round. Its rim ends in row 23, above the brows, and three rows lower at the back. Ears stay out.
- The trunk begins in row 32. Shirts end in row 46, trousers in 55, plain skirts in 58 and long ones in 61. Boots begin
  in row 49, shoes in 54.
- Six shades: outline, three for the cloth, a light and a highlight. Take them from the library's palettes, and every
  other color is only an exchange. The outline is the darkest shade of the cloth, not black.
- Light comes from above and the left. Folds are patches, not lines. Edges are hard, with no half-clear dots.
- What makes it that garment has to be seen at game size: the turned-up rim, the open front. Stitches don't matter.
- It stays under the license of what you cut it from, with everybody who made that in the credits.

## Light and small things

- Look at the night strip. People in dark clothes with dark hair are a pair of eyes. One light thing brings them back.
- Give each important person one small thing for those who come close: a flower, a pipe, odd gloves, a patch. One. The
  outline is for afar, and this is for talking.
- Put people where their work is, half turned to it, with their tool. Two who talk face each other. Neighbors differ in
  the color of the top.

## Check it

- [ ] Somebody who doesn't know them says what each one does, from the picture of the crowd, in two seconds. If not,
      what they hold or wear on top is too weak.
- [ ] In gray, heads, tops and legs are still three things.
- [ ] As black shapes, those people look for can be told apart.
- [ ] From behind you still know who it is.
- [ ] No pair is closer than about 0.18, unless they are meant to match.
- [ ] Nothing on the script's list is left that you can't explain.
- [ ] The moves of the game are drawn for everything they wear.
- [ ] The count of skins, ages and bodies is one you chose.

Common faults:

| You see                              | Do this                                                                  |
| ------------------------------------ | ------------------------------------------------------------------------ |
| Everybody shouts                     | one strong color each, natural hair for most                             |
| Two people you mix up                | another top color and other hair. Not shoes, not glasses                 |
| A person like a block                | top and bottom from different groups of brightness                       |
| Bald or barefoot from afar           | hair and shoes in another color than the skin                            |
| Hair grows through the hat           | hair that goes under hats                                                |
| A skirt that looks like trousers     | shoes instead of boots                                                   |
| A coat that is gone when they sit    | a cardigan over a shirt, or draw the move                                |
| Four arms, or an arm behind the vest | clothes for another body, or a drawing that was moved along: cut it anew |

## Scripts

`scripts/people.py` needs Python with Pillow and a copy of the library, 1 GB. If you only have this text, get it with
`git clone --depth 1 https://github.com/wlcarden/agent-skills`.

```bash
P=<folder of this skill>/scripts/people.py; L=<copy of the library>
python3 $P show town.json --library $L --out /tmp/people --moves walk,sit         # the cast, and what is wrong
python3 $P show new.json --library $L --out /tmp/new --against town.json          # before and after, by name
python3 $P parts jacket --library $L --to /tmp/jackets.png --body male --color tan
python3 $P credits town.json --library $L
python3 $P follow cap.png --library $L --to own/spritesheets/hat/cap              # four drawings to every move
python3 $P piece own/spritesheets/torso/vest --library $L --body female --like torso_clothes_sleeveless2_cardigan
```

- A cast is a file like this. `parts` with a wrong kind lists the kinds, and a color that isn't there lists the colors:
  `{"baker": {"body": "male", "skin": "brown", "head": "heads_human_male_plump", "wear": {"torso_aprons_apron": "maroon"}}}`
- Start with `crowd.png`, then `people.png`. It reads the older form of the library and today's, and looks as Manytowns
  saves them.
- It finds: parts not drawn for a body or a move, colors that don't exist, parts nobody sees, cloth and hair in the
  color of the skin, covered eyes, hair above a hat, boots over skirts, loose dots, the pairs most alike. It can't see
  whether somebody looks like a smith.
- What it says about bare legs when people sit is a hint to look, not a fault. Shorts are allowed.
- `--own` takes a folder of your own pieces, laid out as the library: `spritesheets`, and `sheet_definitions` with a
  file for each, here `hat_knit.json`. In the library's six shades of one color, a piece gets all the others by itself:
  `{"name": "Knitted cap", "type_name": "hat", "layer_1": {"zPos": 130, "male": "hat/cap/", "female": "hat/cap/"}, "recolors": {"material": "cloth", "palettes": ["ulpc"]}}`
- `piece` compares a new garment with one of the same cut that is right. "Nothing" for every move is what you want.
- Most parts are CC BY-SA, OGA-BY or GPL, by more than 70 people. `credits` lists who has to be named for a cast.

### In a game built on Manytowns

- The engine has the library, at the version it was tried with. After `scripts/get-character-parts.sh` it is in
  `assets/universal-lpc-generator`.
- Clothes without a sitting or waving picture go along with the body there, so nobody loses a coat on a bench. Look all
  the same.
- Pieces of a game's own are in its `characters` folder, and the engine's `docs/art.md` says how, under "Character parts
  of a game's own". Walking is the only move a part needs. What is on the head or the trunk follows by itself. For
  sleeves, hands and legs draw sitting, casting, shooting, slashing and thrusting as well.
- `game_characters.py <game> --picture` shows them on people. Look at each before you approve it. Never rename one:
  characters are saved with its name.
- Builds there change legs, trunk, arms, width, height and head. "People of other sizes" in the same guide has the
  numbers.
- Passers-by without a look of their own are rolled from everything there is. Give each one people will meet a look by
  hand.

## Sources

Where this comes from, and good to read for more:

- How people tell a crowd apart: [Eye-catching crowds](https://history.siggraph.org/?p=108813) (head and chest get most
  looks, changing those is as good as changing all) and [Clone attack](https://history.siggraph.org/?p=112831) (the same
  look is noticed long before the same walk)
- What clothes say:
  [cues for what a character does](https://blogs.tuni.fi/playlab/game-research-highlights/cues-and-insinuations-indicating-affordances-of-non-player-character-using-visual-indicators/),
  [costume as information](https://medium.com/maelstromic-insight/what-to-wear-costuming-as-information-d22b765f36fe)
  (written for live games: signs above the waist, a color or a mark for a group),
  [costumes for a world that hangs together](https://gamedeveloper.com/design/using-costume-design-to-create-cohesive-worlds-and-compelling-characters)
- People from parts in few dots:
  [clothes made from the body, hair and hats tried early](https://blakecrosley.com/blog/pixel-art-characters-on-iphone),
  [walking seen from above](https://slynyrd.com/blog/2025/3/24/pixelblog-55-top-down-character-animation),
  [exchanging palettes](https://pixelpaletteswap.pages.dev/guides/palette-swapping-for-game-sprites.html)
- [What disabled people ask of avatars](https://arxiv.org/html/2502.09811v1)
- LPC:
  [the library and its rules for new parts](https://github.com/LiberatedPixelCup/Universal-LPC-Spritesheet-Character-Generator),
  [marks on the body in every frame](https://github.com/ElizaWy/LPC/wiki/Style-Guide)
