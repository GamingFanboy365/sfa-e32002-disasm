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
| `menu` | Names and briefings from `default.dol`; plate, logo and labels from an unused picture bank; three pictures of Slippy | Window frames; General Pepper, Peppy and ROB use the heads of the 2002 map screen; START opens a small window that leads back. So do Fox's death and the end of the boss level. The copyright line stands only here: the trailer has it over scenes of play too, the recordings of the show do not |
| `levels` | - | Fox's models are read for the boss too, so that this level can be started alone |
| `land` | Older ThornTail Hollow (`Copy of swaphol/mod13.bin`) and older CloudRunner Fortress (`mod19.bin`) | A few pictures that the older files lack; heights of the objects of 2002 on the older ground, 31 of them put out of sight; sky of the Fortress |
| `hud` | Scarab, badge and item pictures | Frames, pips, bars and arrows, drawn after the films. Fox's portrait is an older painted head of the disc; the films show a rendered one |
| `window` | - | Blue message window with "PRESS A" |
| in `hud`: the C-stick lists | Names and descriptions of the things, from `GAMETEXT.bin`, by the numbers that the lists of 2002 still have | Blue frame of the list, drawn after the recordings. "PROJECTILE SPELL" and "HOLOGRAM PROJECTOR / Transforms your spectral image." are read from the recordings; the file has "PROJECTILE" and "SHARPCLAW ILLUSION" |
| in `scene`: the prison | Everything in the cell and the hall is that of 2002 | How Fox gets out, see [below](#the-way-out-of-the-prison) |
| `font` | Slanted letters from the unused bank | - |
| `texts` | 160 messages with the words of `GAMETEXT.bin` | - |
| `scene` | Nine speech files of the queen's scene and their texts; the trigger in the gap of the wall, which 2002 has switched off, see [e3_2001.md](e3_2001.md#where-the-queens-scene-starts) | Camera and movements are those of 2002. 16 floating crates are only loaded near Fox, because each keeps one of the 20 places for running scenes |

Options: `testoffear` (fourth mission; whether visitors could choose it is **Unknown**), `letterbox` (black bars in a fight, as in the trailer), `ytarget` (lock on with Y, as reports describe it).

## State of `e32001`

| Seen in the emulator | Not working or not tried |
|---|---|
| Level select, names and briefings | The heads of the briefings are those of 2002, except Slippy's |
| ThornTail Hollow with Fox, Tricky, map and item window | The "PRESS A" window |
| CloudRunner Fortress: walk to the gap in the wall, the queen's scene with the words of 2001, Fox wakes up in the prison, changes into a SharpClaw, and walks out to the hall with the cages | What can be done in the hall: levers, cages, guard, baskets |
| The three lists of the C-stick: staff powers, items, Tricky's commands. The list needs game bit 0xA7B, which 2002 gives later in the story | "CloudRunner Call" plays its scene in the prison, but nothing comes of it there. Other things of the lists were not used |
| The boss: arrival, and the first blows with status display and Scarab counter as in the recording | The fight was not won by playing. Its later stages (swallowed, inside, out again, end) were started by setting their game bits. "Boss Galdon" appears at the start; it was not seen in the recording |
| START and A, Fox's death and the end of the boss level lead back to the level select | The three options |

The way to the queen was walked with control stick input from a file; nobody has played it with a controller in the hand yet. Behind the prison door a test program moved Fox.

### The way out of the prison

In the recording Fox opens the C-stick list in his cell, chooses the hologram projector, stands at the door as a SharpClaw and turns back. After a cut he is in the hall with the cages. How he got there is not shown (**Unknown**).

The files of 2002 give no answer, because the cell cannot be left at all in them (**Proven**, tested in the emulator):

- The door (placement 9240 of map 0x10) opens when game bit 0x47 is set. No trigger, scene or code was found that sets it.
- When it is set by hand the door slides open, but two walls in the doorway stay (`HITS.bin`, block 632, z 204 and 220). They have no number, so the game cannot switch them off. The other prison door has the same two walls.
- The trigger around the cell then switches to the camera of a side room, from which Fox is not seen.

The rebuilt version opens the door when Fox stands at it as a SharpClaw, takes the walls away and brings back the normal camera. This is a guess, not a restoration.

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
| - | The queen's first scene: six lines translated from the recording, with the queen's signs. No speech for it was found, so it is silent; it ends after these lines. The cameras are those of 2002 |
| - | The white screen after the landing that leads straight to the staff; the clock stands at noon; Tricky is put beside Fox after the staff scene, with a full stomach, because he stays where he is without food; the scene of the guards at the queen's gate is skipped |
| - | Krystal's floating head, the door in the queen's gate and the name "ThornTail Hollow" over the landing, all of 2002, are gone |
| - | Ten rings in the flight, as in the film. The level of 2002 asks for one |
| - | The opening scene of the Tyrannosaurus level is skipped: in the recording the chase starts at once |

| Seen in the emulator | Not working or not tried |
|---|---|
| Menu with three missions, Pepper's briefing, START and A back to the menu | The message window was never seen on the screen |
| The Hollow: landing, staff scene with subtitles, the walk through the gate to the queen, her scene, and out again, with Tricky following all the way | The ThornTail that walks in after the lines is missing. The older speech was not listened to; the files were matched by a program. The landscape is that of 2002 |
| The Tyrannosaurus level: Fox runs at once, a floor switch closes a wall of energy and stops the Tyrannosaurus | The fight was not played to its end, and its music was not listened to |
| The flight with ten rings: a crash, too few rings and a success all lead back to the menu, the success after the table of high scores and A | It was flown by a test program with a ship that cannot be destroyed; collecting ten rings by hand is not tried |

The walks were made by a test program that pushes Fox along a list of points, not with a controller.

## Rules

- **No game data in this repository.** The script takes everything from your disc. Finished images are game data: do not put them here.
- **Restored and remade are kept apart**, as in the table above.
- A tier is a reconstruction. It shows what a version looked like, and is no evidence of how it worked inside.

The code that is added to the program is `tools/rebuild/payload_2001.c`; `payload_2001.bin` beside it is its compiled form. `payload_sw.c` and `payload_sw.bin` are the same for Space World. `tools/rebuild/land.py` converts the older landscapes.
