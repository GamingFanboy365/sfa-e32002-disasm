# Films

| Films | |
| --- | --- |
| In use | `starfox.thp` |
| Not in use | `rebirth.thp`, `crap starfox.h4m` |
| Place | Root folder of the disc |

Three **films** are on the disc. The game shows one of them. The other two are left over: an older trailer that still has *Dinosaur Planet* in its title, and a film that has nothing to do with Star Fox.

| File | Format | Picture | Length | Sound |
| --- | --- | --- | --- | --- |
| `starfox.thp` | THP | 640 x 480 | 60 s | yes |
| `rebirth.thp` | THP | 640 x 480 | 27 s | yes |
| `crap starfox.h4m` | HVQM4 1.3 | 320 x 240 | 76 s | none |

`main.dol` contains only the name of the first. (No reference found for the others)

## starfox.thp

The trailer of the kiosk. It plays on a screen inside the Great Fox on the title screen, see [Game Front](Game-Front.md). It shows Krystal on her flight and in the palace, the crew, the [Arwing](Arwing.md), [ThornTail Hollow](ThornTail-Hollow.md), fights, and [General Scales](General-Scales.md), and ends with the title "Starfox Adventures".

It was not recorded in one go. Most shots with a display have the one of this build, with shield-shaped health and labels such as "Attack" next to the button. At least two shots, a ride on the bike and a run from a Tyrannosaurus, have the display of the older trailer below: small round emblems and a blue bar. (Proven, seen in the film)

## crap starfox.h4m

A complete trailer without sound. The name is the developers' own.

- It opens with the GameCube logo and the title "StarFox Adventures: Dinosaur Planet".
- It has [Krystal](Krystal.md) in the storm, a flight over a planet, a village on the water, a boss in a purple cavern, and a shop.
- Health is a row of small round emblems, with a snowflake and a blue bar below.
- The flight has four counters at the bottom right. The object list has four unused things to collect with the Arwing: an egg, a mushroom, a [spore](Bomb-Spore.md) and a MoonSeed (`ARWDinoEggColle`, `ARWMushroomColl`, `ARWSporeCollect`, `ARWMoonSeedColl`). They probably belong together. (Probable)

There is no date in the file. The same display was at Space World in August 2001, so the film probably shows the [Space World 2001 version](Space-World-2001-version.md). (Probable) The trailer from E3 2001 has yet another display, with a portrait of Fox.

## rebirth.thp

The GameCube demonstration *Rebirth*. After "(c)2000 Nintendo" the film shows a dark forest, a glowing blue cocoon that bursts, and a walking tree with blue eyes. The title is written in letters made of roots, and the tree walks off towards the light. (Proven)

*Rebirth* was at Nintendo's show Space World 2000. A report describes it as "a mysterious tree creature wandering through the forest" [1], and it is said to be by Mix-Core [2]. Title, year and creature agree, so this is the same work. (Proven) Whether the 27 seconds are all that was shown there is unknown. So is the reason why the film is on this disc; it may have served to test the film player. (Probable)

## Watch them

`python3 tools/extract.py game.iso --only video` turns all three into AVI files. The formats are described in [formats.md](https://github.com/GamingFanboy365/sfa-e32002-disasm/blob/main/docs/formats.md#films).

## Sources

1. [Nintendo World Report: Spaceworld Demos, 7 March 2001](https://nintendoworldreport.com/guide/1792/gamecube-faq-spaceworld-demos)
2. [Unseen64: Rebirth, GameCube tech demo](https://www.unseen64.net/2008/04/08/rebirth-gc-fmv-tech-demo/). It gives the year of the show as 2003 in the text, but 2000 with its video
3. Disc: the three films, strings of `main.dol`, `OBJECTS.bin`

Categories: The build, Unused content
