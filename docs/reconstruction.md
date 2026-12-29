# Rebuilding the earlier versions from your own disc

`tools/rebuild_2001.py` reads **your own image** of the E3 2002 disc and writes a new image that looks and plays like an earlier version of the game:

```
python3 tools/rebuild_2001.py your_disc.iso build/e32001.iso
python3 tools/rebuild_2001.py your_disc.iso build/spaceworld2001.iso --tier spaceworld2001
python3 tools/rebuild_2001.py your_disc.iso build/test.iso --without hud --with letterbox
```

It needs Python only and takes some seconds. It accepts only the image with SHA-1 `f315f7e80e5bc6d37acfaa3442c4762d3b73719b`, because it changes the program at fixed places. `--help` lists all parts.

| Tier | Version | State |
|---|---|---|
| `early2001` | The version of a B-roll film of 2001, probably from before E3 | A first look: display and texts only. Runs in the emulator |
| `e32001` | [Playable at E3, May 2001](e3_2001.md) | Runs in the emulator: level select and four missions |
| `spaceworld2001` | [Space World, August 2001](spaceworld_2001.md) | Runs in the emulator: menu and all three missions can be started |
| - | E3, May 2002 | This is the disc itself |

There is a second way to see the E3 2001 version: the disc also has an original program of that time, see [program_2001.md](program_2001.md). That one is authentic code with few pictures left; this one is the finished game of 2002 in older clothes.

## What `e32001` changes

| Part | Restored: it is on the disc | Remade: it is not |
|---|---|---|
| `menu` | Names and briefings from `default.dol`; plate, logo and labels from an unused picture bank; three pictures of Slippy | Window frames; General Pepper and Peppy use the heads of the 2002 map screen (`WORLDpepper`: 428 Slippy, 426 Pepper, 427 Peppy). It has none for ROB; his is the head of his messages in the levels (`crfort`, model 441, moved up). `default.dol` shows Slippy with ROB's text; START opens a small window that leads back. So do Fox's death and the end of the boss level. The copyright line stands only here: the trailer has it over scenes of play too, the recordings of the show do not |
| `levels` | - | Fox's models are read for the boss too, so that this level can be started alone |
| `land` | Older ThornTail Hollow (`Copy of swaphol/mod13.bin`) and older CloudRunner Fortress (`mod19.bin`) | A few pictures that the older files lack; heights of the objects of 2002 on the older ground, 31 of them put out of sight; sky of the Fortress |
| `hud` | Scarab, badge and item pictures; the curled line below the words at the buttons and the picture of the projectile (`cloudtreasure/TEX0`, 400 and 525); the words lift, jump, throw, fire and cancel | Frames, pips, bars and arrows, drawn after the films. Fox's portrait is an older painted head of the disc; the films show a rendered one |
| `window` | - | Blue message window with "PRESS A". While a scene plays, only the words are drawn, as in the recordings, with a small A because the program of 2002 waits for the button. The box for speech is one line high in 2002 and cuts the second line of a longer text, also with the letters of 2002; here it is high enough for three |
| in `hud`: the C-stick lists | Names and descriptions of the things, from `GAMETEXT.bin`, by the numbers that the lists of 2002 still have | The direction of the C-stick chooses the list as the panel shows it: staff left, things right, Tricky down. 2002 opens the list that was open last. Blue frame of the list, drawn after the recordings. "PROJECTILE SPELL" and "HOLOGRAM PROJECTOR / Transforms your spectral image." are read from the recordings; the file has "PROJECTILE" and "SHARPCLAW ILLUSION" |
| in `hud`: the marker over a target | A glassy pyramid upside down with a coloured core, from the old folder `insidegal` (models 1117 to 1119), instead of the heart of 2002 | That the red one is for enemies is taken from its place in the list of models |
| in `hud`: Distract among Tricky's commands | The picture, a dinosaur's head with a question mark in a bubble (`insidegal/TEX0`, 553); name and description; the command itself, see [unused_content.md](unused_content.md#a-command-missing-from-trickys-list) | Its line stands in the place of the ball, which no mission has. At the boss the list has only HEEL and DISTRACT, as in the recording |
| in `menu`: five pictures for the map screen | `gamefront/TEX0`, numbers 337, 362, 528, 1498 and 1530 of `TEXTABLE.bin`: soft lights, clouds, sky | The program asks for them once when it starts, and 2002 starts with the title, whose folder has them. Without them, coloured squares and strips showed inside the boss |
| in `hud`: the box "active" | - | It also shows the command that Tricky follows, as in the recording of the boss level. 2002 has a round picture at the top for it |
| `testoffear` | The hall of the shrine without the pit (`mmshrine/mod41.bin`), name and briefing of the mission | The water in the great ring at the end of the hall is dark, as in the recording; in 2002 it is pale grey. One SharpClaw stands in the hall, as in the recording, and goes in a red cloud when he is beaten. The cloud is made here from the particles of the game (picture 0x605), after the recording. His model and movements are copied from the Fortress; no file places one there. See [below](#test-of-fear) |
| in `scene`: the prison | Fox's staff lies in the locked cell, and he can jump up to the window from the floor. The prison key: definition 171, model in `darkicemines`. A large basket in the empty cage | See [below](#the-way-through-the-prison). The places of key and basket are those of *Dinosaur Planet*. The words of the freed CloudRunner have new time marks. The rest of the hall is that of 2002 |
| `font` | Slanted letters from the unused bank | - |
| `texts` | 160 messages with the words of `GAMETEXT.bin` | "HEEL / Returns your Sidekick back to you" and the line of a ThornTail, "Have you woken the Swapstone yet.", are read from the recordings |
| `scene` | Nine speech files of the queen's scene and their texts; the trigger in the gap of the wall, which 2002 has switched off, see [e3_2001.md](e3_2001.md#where-the-queens-scene-starts) | Camera and movements are those of 2002. 16 floating crates are only loaded near Fox, because each keeps one of the 20 places for running scenes |

Options: `letterbox` (black bars in a fight, as in the trailer), `ytarget` (lock on with Y, as reports describe it), `power` (a guess: the lift behind the last door of the prison works, see [below](#behind-the-last-door)).

## State of `e32001`

| Seen in the emulator | Not working or not tried |
|---|---|
| Level select, names and briefings | The heads of General Pepper and Peppy are those of 2002, and whether ROB's was seen in 2001 is not known. A head that is missing for a moment is no fault: the map screen of 2002 leaves it out at random, in one of 26 frames |
| ThornTail Hollow with Fox, Tricky, map and item window; "lift" and "cancel" at a boulder, "fire" and "cancel" with the projectile | The "PRESS A" window |
| CloudRunner Fortress: walk to the gap in the wall, the queen's scene with the words of 2001, Fox wakes up in the prison, pushes the stone out, climbs through the window, takes his staff, climbs back and goes to the hall, where the caged CloudRunner talks to him. All four levers, the guard, the prison key and the door behind the hall work, and the large basket can be smashed, see [below](#the-hall-the-guard-and-the-key) | What came after the hall at the show |
| The three lists of the C-stick: staff powers, items, Tricky's commands. The list needs game bit 0xA7B, which 2002 gives later in the story | "CloudRunner Call" plays its scene in the prison, but nothing comes of it there. Other things of the lists were not used |
| The whole boss fight, won by a test program that only uses stick and buttons, with and without help for Fox's health: Distract, a blow on the tail, three on the tonsil, three on the head, four on the tonsil | Nobody has won it with a controller yet. "Boss Galdon" appears once, at the start; it was not seen in the recording |
| START and A, Fox's death and the end of the boss level lead back to the level select | - |
| Test of Fear: Fox stands in the hall, the SharpClaw attacks, blows hit on both sides, and he can be beaten with the staff. He goes in a red cloud, as in the recording | - |
| Options: the bars stand through the arrival of the boss and the first part of the fight; Y holds the camera as L does in 2002, and L acts as Y; with Y held, Fox keeps facing a SharpClaw and hits him | - |

The way to the queen was walked with control stick input from a file; nobody has played it with a controller in the hand yet. In the prison the stone, the climbs, the staff and the levers were done with buttons and stick, the walks between them by a test program.

### The way through the prison

An earlier version of this page said that the cell cannot be left in the files of 2002. **That was wrong.** The way out is there and works in the unchanged demo: one stone of the wall (`CFDungeonBlock`, placement 2665 of map 0x10, a little paler than the rest) can be pushed into the next room. Stand before it, **hold** A and push the stick forward.

The recording shows this way, and the rebuilt version follows it:

| Step | In the files of 2002 | In the rebuilt version |
|---|---|---|
| Push the stone out, go through the hole and the open door to the corridor | The same | Not changed |
| In the open cell at the end of the corridor, jump up to the window and pull yourself through | The line for pulling up starts at 1341, the top of a second stone (294161) that has to be pushed below the window first | The line starts at the floor (1307). The sill is 67 above it, and the line is 63 high, the most Fox can reach |
| Take the staff from the floor of the locked cell behind it | The staff (274564) lies in the room of the guard, and only when game bit 0x95 is set | Moved to the cell; the exact place is estimated from the recording. Game bit 0x94E takes the staff from Fox at the start |
| Back over the stone below the window | The same | Not changed |
| Along the corridor to the hall: the CloudRunner in the cage talks to Fox, levers open the cages | The same. The levers need the staff (bit 0x94F) | Not changed |

The recording cuts from the locked cell to the hall, so the way between them is the one that the level offers, not one that was seen.

### The hall, the guard and the key

The recording of the hall shows two things that the level of 2002 does not have: Fox's list has "PRISON KEY / CloudRunner Fortress", and a window says "LARGE BASKET / Smash to open" before a basket in one of the cages. In 2002 this cage is empty, and no level has the key. The rest of the key is still there (**Proven**):

- Its definition, `CFPrisonKey` (171), with its text number, and its model in the folder `darkicemines`. The lock for it, `CFPrisonLock`, has no definition any more, so the key opens nothing in 2002.
- The guard still asks for it: while Fox has the key (game bit 0x44), the guard does not catch him. The cages accept it too, in the code of `CFPrisonCage`.
- The messages "Grab the key, but don't wake the Sharpclaw." (649) and "Use Prison Key" (1029) of `CRFort`.

The *Dinosaur Planet* of December 2000 has the key beside the guard and a basket in this cage; the rebuilt version puts them there. That they stood there in May 2001 is **Probable** for the basket, which the recording shows in this cage, and a guess for the key, which the recording only shows in the list.

| What Fox does in the hall | What happens |
|---|---|
| Comes near the guard as Fox | The guard catches him, and he is back in the first cell |
| Comes near as a SharpClaw (C-stick left, "HOLOGRAM PROJECTOR") | A scene: the guard wakes up, talks to him and walks off, and the key can be taken. The scene is on the disc of 2002 and needed no change |
| Pulls the lever of the CloudRunner's cage | The CloudRunner is free, gives him the key of the power room, and the guard is no longer a danger |
| Goes on to the door behind the hall | A light above it has to be hit with the projectile. It turns green and the door goes up |

**A fault of 2002, repaired here.** The words of the freed CloudRunner (message 11: "The power is down all over the city.") have no time marks, and their speech, stream 75, is not on the disc. The program then takes the number of letters of a line for its second: the first line comes after 36 seconds, when the scene of 25 seconds is over (**Proven**). The rebuilt version gives the lines seconds that follow his mouth; the exact ones are an estimate.

### Behind the last door

No recording shows this part. In the level of 2002 it is a dead end, and the rebuilt version leaves it so (all of it tried in an emulator with a test program at the buttons):

- **The long shaft.** A wind lift goes up to the Fortress, 475 units higher. It needs the generator (game bit 0x57) and its own switch (0x58). The `TriggerPlane` at the foot of the shaft (placement 2390) should set that bit when Fox walks in, but it never did in the tests, not even the second time, and not with the landscape of 2002 either. Its twin at the top (2391) works. The lever beside the door (0x5B) only chooses the direction: set is down.
- **The side room.** A barrel put on the grating of a second wind lift rides up when Fox steps on the pressure switch, and its explosion breaks the cover of a round hole in the ceiling. Then [Slippy calls](unused_content.md#slippys-silent-call). With a second barrel on the switch, Fox himself is carried up to three magic gems. The hole is out of his reach, and no level lies above it.

A wind lift lets a thing hover at 0.6 times the height in its placement (s16 at 0x1A), less 11 (**Proven** from `CFWindLift_liftObject`): 475 for the shaft (0x32A) and 229 for the side room (0x190). Both were measured as well.

With `--with power` the bits 0x57 and 0x58 are set when Fox wakes up in the prison. The lift then carries him up into the Fortress. That is a guess to give the level a way out, not something the show is known to have had.

### Test of Fear

One recording of the show has half a minute from a green Krazoa shrine: Fox fights a SharpClaw in a hall of columns, then walks around and fires the projectile at the windows. This is the Test Of Fear (map 0x20): of the shrines only this one has the green
light, the columns that stand in urns, the round windows and the tiled border of the floor (**Proven** by comparing the pictures).

The shrine of 2002 has a pit with water and spikes behind the hall. `mmshrine/mod41.bin` is an older landscape without it: eight blocks instead of thirteen, one closed building with a solid floor. Its blocks lie in the opposite order: number 0 is
number 12 of the later file, 7 is 5 (**Proven** by position). Its lists of pictures have the same order as the later ones, so each old number has a clear partner. 21 objects of the pit have no ground there and are put out of sight, and so is the
spirit (`MMSH_Shrine`), which would start the test of 2002.

Nothing happens after the fight, and that seems to be right: in the recording Fox walks around for about twenty seconds after it. ROB's briefing asks for no more than a fight, too.

The ring at the end of the hall is dark in the recording, with faint lights inside. The old file marks this disc, the pool and the falling water on the walls as water and names no picture for it, because the program of that time had one built in (**Proven**: these lists name no surface). The water of 2002 is pale grey
and hides the ring's inside; it takes no colour from the level. So the disc is drawn as an ordinary see-through surface in a dark colour chosen by eye (`dark_ring` in `tools/rebuild/land.py`).

### The window for things nearby

In the recordings a window opens when Fox stands before something he can use: "FOX'S STAFF / Ultimate in Weapon Technology / PRESS A", "LARGE BASKET / Smash to open", "THORNTAIL / Inhabitants Of SwapHollow". The demo of 2002 has no such window, but both halves of it are left (**Proven**):

- the definitions of objects still hold the number of the text in the [old list](../wiki/github/Old-item-list.md), see [formats.md](formats.md#numbers-in-an-object-definition);
- the camera module still looks this number up for the thing it marks (`camcontrolDrawMarker`, kept at 0x803C5358), and a function returns it (`camcontrolGetTargetText`). Nothing calls that function.

The rebuilt version only draws the window. It therefore opens for everything that had a text in 2001, not just for the things in the recordings.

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

## Banner, icon and loaders

The kiosk disc has no `opening.bnr`. All tiers get one (`tools/rebuild/label.py`): the early logo "StarFox Adventures: Dinosaur Planet" (`cloudtreasure/TEX0`, 457) on a blue ground, and texts that say that this is a rebuilt version. The save file on the memory card gets the same banner and Fox's head from `card/foxicon2` as its icon. No code was changed for that, see [unused_content.md](unused_content.md#banner-and-icon-of-the-save-file). A save that is already on the card keeps its empty pictures, because the program only writes them when it makes the file.

**"File is a bad dump and is not playable. Please attempt recovery using NKit."** This is a message of the loader [Swiss](https://github.com/emukidid/swiss-gc) on a real GameCube, and nothing is wrong with the image. The disc of 2002 has the number of the finished Japanese game, `GSAJ01`, revision 0. Swiss finds that number in its list, expects the size of that game, and refuses a disc with streamed sound if the size does not fit (**Proven** from its source, `swiss.c` and `nkit.c`, December 2026). An image of the kiosk disc that ends behind its last file is refused in the same way. Two things help, and the builders do both (that of *Dinosaur Planet* only the first):

- the length in the header (0x434 and 0x438) is the true one. Then Swiss at most warns;
- there is a banner of its own. Swiss compares its check sum with the list too, so that the disc is no longer taken for the finished game.

Swiss then asks which program to start, because the disc has a second one, `default.dol`. B starts the normal one.

On a real GameCube `e32001` started this way, but stopped after the logos. The cause was a mistake of 2002 in the routine that unpacks files, and the builders now correct it; since then it works there. [hardware.md](hardware.md) tells how it was found, and what the lines mean that come up when the game stops.

## Rules

- **No game data in this repository.** The script takes everything from your disc. Finished images are game data: do not put them here.
- **Restored and remade are kept apart**, as in the table above.
- A tier is a reconstruction. It shows what a version looked like, and is no evidence of how it worked inside.

The code that is added to the program is `tools/rebuild/payload_2001.c`; `payload_2001.bin` beside it is its compiled form. `payload_sw.c` and `payload_sw.bin` are the same for Space World. `tools/rebuild/land.py` converts the older landscapes.
