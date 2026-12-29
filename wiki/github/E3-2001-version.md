# E3 2001 version

| E3 2001 version | |
| --- | --- |
| Title | *Star Fox Adventures: Dinosaur Planet* |
| Shown | E3, May 2001 |
| Planned release | November 2001 |
| Missions | ThornTail Hollow, CloudRunner Fortress, Dark Ice Mines Boss, Test of Fear |
| On this disc | Mission menu, script, title picture, voices of one scene |

The **E3 2001 version** of the game was shown a year before the kiosk build on this disc. It still had the second title *Dinosaur Planet* and its own display, menu and dialogue. The very program of the show is not on the disc, but a slightly younger relative of it is, and a surprising part of its contents.

## The show

The first film was out on 16 May 2001 [1]. It begins with an [Arwing](Arwing.md) landing on a blue platform and shows [Peppy, Slippy and ROB](Peppy-Slippy-and-ROB.md), a mission menu, and Fox changing into an orange dinosaur in a column of light. Nintendo planned the release for November [2].

Visitors found a "bit limited" demo that ran less than smoothly: "odd and distracting jitters, presumably from loading, occurred every few seconds" [3][4]. The space flights could not be played, and one more level was held back as "very buggy" [4]. Which one is not known.

## Display

| Part | What it looked like |
| --- | --- |
| Top left | A portrait of [Fox](Fox-McCloud.md) in a frame with the word "status", three round emblems for his health, two numbered bars |
| Top right | A T-shaped panel with three pictures, for left, down and right on the C-stick. Beside it the A and B buttons with a word when they do something, such as "lift", "fire" or "cancel" |
| Bottom right | Number of [Scarabs](Scarab.md), three digits; a square window with the word "active" for the item in use |
| Top right, list open | A tall blue panel with the things of one kind, the chosen one between four corners. A blue window tells its name and use: "HOLOGRAM PROJECTOR / Transforms your spectral image. / PRESS A" |
| Bottom left | A flat yellow map |
| Over a locked enemy | A white, glassy point that turns. In the kiosk build it is a heart |
| Message | A blue panel with the name in capitals, a short line and "PRESS" with the A button |

The target was held with the Y button [3]. ROB's message in the [debug executable](Debug-executable.md) says the same: "Lock on to the baddies with the Y button and press A to use your staff."

## Test of Fear

The fourth mission is in one recording from the show, for half a minute. [Fox](Fox-McCloud.md) fights a [SharpClaw](SharpClaw.md) in the green hall of a [Krazoa shrine](Krazoa-Shrines.md), and the enemy goes down in a cloud of red smoke. Then he walks between the columns for about twenty seconds and fires at the round windows; nothing else happens. The great ring at the end of the hall is dark, while the kiosk build fills it with pale, moving water. The kiosk build has a pit with spikes in this shrine; an older landscape file without it is still on the disc.

## What is left of it

| Part | Where on the disc | Certainty |
| --- | --- | --- |
| Mission menu with four briefings | `default.dol` | Proven: Slippy's briefing is the same in the film, word for word |
| Script | `GAMETEXT.bin` | Proven: item texts and dialogue agree with the films |
| Title picture | `splashScreen.bin` | Proven: the film begins with it |
| Voices of the queen's scene | `streams/CRF/cf03a_gn` to `cf03i_gn` | Proven: heard in a recording from the show |
| Older landscapes of ThornTail Hollow | `Copy of swaphol/mod13.bin` is the closest | Probable: near to that of the show, not the same |
| Hall of the Test of Fear | `mmshrine/mod41.bin` | Probable: the same hall without the later pit |
| Marker over a target | `insidegal` and `linklevel`, models 1117 to 1123 | Proven: the shape is that of the recording |
| Pictures of the mission menu, slanted letters | An unused bank, `cloudtreasure/TEX0` | Proven: the same as in the trailer |
| Trigger of the queen's scene | Map 0x0C, in a gap of the wall; switched off | Probable: the scene begins there in the recordings |

The names of all items of this version are in the [old item list](Old-item-list.md).

The script still calls the first area SwapHollow: a [ThornTail](ThornTail.md) is one of the "Inhabitants Of SwapHollow". The kiosk build says [ThornTail Hollow](ThornTail-Hollow.md).

The scene that changed most visibly is that of [Queen CloudRunner](Queen-CloudRunner.md). Before [General Scales](General-Scales.md) she says "My tribe will never join you Scales..." and is shot at; he ends with "Enough. Show the Queen how we deal with traitor's." The kiosk build has a new dialogue in which he asks for Fox.

## Not from E3 2001

The silent trailer `crap starfox.h4m` on the disc has the same title but another display, without the portrait and the T-shaped panel. That display belongs to the [Space World 2001 version](Space-World-2001-version.md). (Probable)

## More

- [The E3 2001 version, in detail](https://github.com/GamingFanboy365/sfa-e32002-disasm/blob/main/docs/e3_2001.md), with the evidence
- [Rebuilding it](https://github.com/GamingFanboy365/sfa-e32002-disasm/blob/main/docs/reconstruction.md) from your own disc, with the game of 2002
- [Running the program of 2001](https://github.com/GamingFanboy365/sfa-e32002-disasm/blob/main/docs/program_2001.md) that is still on the disc

## Sources

1. News, 16 May 2001, [Gaming Intelligence Agency](http://archive.thegia.com/news/0105/n16i.html)
2. Joe Fielder, 17 May 2001, [GameSpot](https://www.gamespot.com/articles/e3-2001-first-look-at-star-fox-adventures/1100-2761432/)
3. David Trammell, 21 May 2001, [Nintendo World Report](https://www.nintendoworldreport.com/hands-on-preview/2598/star-fox-adventures-gamecube)
4. Jonathan Metts, 28 May 2001, [Nintendo World Report](https://www.nintendoworldreport.com/hands-on-preview/2609)
5. Disc: `default.dol`, `GAMETEXT.bin`, `splashScreen.bin`, `streams/CRF`, `swaphol`, `Copy of swaphol`
6. The E3 2001 trailer and recordings from the show

Categories: The build
