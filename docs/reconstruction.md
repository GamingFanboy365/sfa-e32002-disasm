# Rebuilding the earlier versions from your own disc

`tools/rebuild_2001.py` reads **your own image** of the E3 2002 disc and writes a new image that looks and plays like an earlier version of the game:

```
python3 tools/rebuild_2001.py your_disc.iso build/e32001.iso
python3 tools/rebuild_2001.py your_disc.iso build/spaceworld2001.iso --tier spaceworld2001
python3 tools/rebuild_2001.py your_disc.iso build/test.iso --without hud --with letterbox,testoffear
```

It needs Python only and takes some seconds. It accepts only the image with SHA-1 `f315f7e80e5bc6d37acfaa3442c4762d3b73719b`, because it changes the program at fixed places. `--help` lists all parts.

| Tier | Version | State |
|---|---|---|
| `early2001` | The version of a B-roll film of 2001, probably from before E3 | A first look: display and texts only. Runs in the emulator |
| `e32001` | [Playable at E3, May 2001](e3_2001.md) | Runs in the emulator: level select and all three missions |
| `spaceworld2001` | [Space World, August 2001](spaceworld_2001.md) | Runs in the emulator: menu and all three missions can be started |
| - | E3, May 2002 | This is the disc itself |

There is a second way to see the E3 2001 version: the disc also has an original program of that time, see [program_2001.md](program_2001.md). That one is authentic code with few pictures left; this one is the finished game of 2002 in older clothes.

## What `e32001` changes

| Part | Restored: it is on the disc | Remade: it is not |
|---|---|---|
| `menu` | Names and briefings from `default.dol`; plate, logo and labels from an unused picture bank; three pictures of Slippy | Window frames; General Pepper, Peppy and ROB use the heads of the 2002 map screen; START opens a small window that leads back |
| `levels` | - | Fox's models are read for the boss too, so that this level can be started alone |
| `land` | Older ThornTail Hollow (`Copy of swaphol/mod13.bin`) and older CloudRunner Fortress (`mod19.bin`) | A few pictures that the older files lack; heights of the objects of 2002 on the older ground, 31 of them put out of sight; sky of the Fortress |
| `hud` | Scarab, badge and item pictures | Frames, pips, bars and arrows, drawn after the films. Fox's portrait is an older painted head of the disc; the films show a rendered one |
| `window` | - | Blue message window with "PRESS A" |
| `font` | Slanted letters from the unused bank | - |
| `texts` | 160 messages with the words of `GAMETEXT.bin` | - |
| `scene` | Nine speech files of the queen's scene and their texts | Camera and movements are those of 2002 |

Options: `testoffear` (fourth mission; whether visitors could choose it is **Unknown**), `letterbox` (black bars in a fight, as in the trailer), `ytarget` (lock on with Y, as reports describe it).

## State of `e32001`

| Seen in the emulator | Not working or not tried |
|---|---|
| Level select, names and briefings | The queen's scene was seen with a test start only; walking to its trigger did not work yet |
| ThornTail Hollow with Fox, Tricky, map and item window | The C-stick opens no list. Cause **Unknown** |
| CloudRunner Fortress with the status display | Prison and hall of the Fortress, the "PRESS A" window, the display in a fight |
| Arrival scene of the boss | The fight itself |
| START, then A, back to the level select | The three options |

The older Hollow is the closest one on the disc, not the exact one: the recordings have plain masonry where the file has carvings, so a similar picture is used there. Which Fortress was shown is **Unknown**; `mod19.bin` is the oldest that fits.

## What `early2001` changes

| Part | Restored: it is on the disc | Remade: it is not |
|---|---|---|
| `earlyhud` | Painted head of Fox, stars for his health, thin bar for the staff, yellow maps of SwapStone Hollow, CloudRunner Fortress and Northern Wastes, see [minimaps.md](minimaps.md) | Their places on the screen, measured in the film. Black bars in a fight, as in the film |
| `window`, `font`, `texts` | The same as in `e32001`; whether the older version had them is **Unknown** | |

Seen in the emulator: the display in the Hollow and in Northern Wastes. Not tried: a fight. The game starts with the title screen of 2002, and the places are those of 2002. The Hollow of the film is `BLOCKS.bin`, with palms and pines all over the meadow (**Probable**), but its pictures are not on the disc.

## What `spaceworld2001` changes

This tier is one part, `spaceworld`, and cannot be mixed with the parts of the other tiers. Its code is `tools/rebuild/spaceworld.py`.

| Restored: it is on the disc | Remade: it is not |
|---|---|
| Emblems for health and staff, bar, button panel, Scarab counter, flight display, window frame (`insidegal/TEX0`) | Their places on the screen, measured in `crap starfox.h4m` and in the recording of the show |
| Menu panels, winged plate, slanted font (`cloudtreasure/TEX0`), yellow map (`Copy of swaphol/TEX0`) | "Arwing Stage" and "Boss: Tyrannosaurus", translated from the Japanese names |
| Pepper's briefing for the Hollow (`gametext/WorldMap`, text 991) | The briefings of the other two missions: sentences of the disc, but nothing shows that the show had them |
| Krystal's message with the staff, in the older recording (`streams/TTH/th01g_kr` to `th01k_kr`), instead of the one of 2002 | The pauses between the five speech files |
| Five of the seven subtitle lines | The other two, translated from the Japanese ones |
| - | The white screen after the landing that leads straight to the staff; the clock stands at noon; Krystal's floating head and the queen's door are hidden, and the scene of the guards at her gate is skipped |

| Seen in the emulator | Not working or not tried |
|---|---|
| Menu with three missions, Pepper's briefing, START and A back to the menu | The message window was never seen on the screen |
| The Hollow: landing, staff scene with subtitles, walking | Tricky did not appear within 900 frames after the staff scene. "ThornTail Hollow" is still written over the landing |
| The queen's scene, with a test start only | It has the English text and the cameras of 2002; the show had the signs of the dinosaur language. Walking to it is not tried |
| Start of the Tyrannosaurus level, some steps with Fox | He stands still for about 25 seconds first, then the floor is one flat colour. Both happen in the game of 2002, too, when it starts in this level. The chase itself is not tried |
| Start of the flight, with the display of the show | It asks for one ring; the film shows about ten |
| - | The new speech was not listened to; the files were matched by a program. The landscape of the Hollow is that of 2002 |

## Rules

- **No game data in this repository.** The script takes everything from your disc. Finished images are game data: do not put them here.
- **Restored and remade are kept apart**, as in the table above.
- A tier is a reconstruction. It shows what a version looked like, and is no evidence of how it worked inside.

The code that is added to the program is `tools/rebuild/payload_2001.c`; `payload_2001.bin` beside it is its compiled form. `payload_sw.c` and `payload_sw.bin` are the same for Space World. `tools/rebuild/land.py` converts the older landscapes.
