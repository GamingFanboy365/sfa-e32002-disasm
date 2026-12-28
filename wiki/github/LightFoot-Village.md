# LightFoot Village

| LightFoot Village | |
| --- | --- |
| Role | Level |
| Map | 0x0E "LightFoot Village", 7 x 5 blocks, 871 placements |
| Folder | `lightfoot` (`mod22`) |
| Text set | `LightFoot` |
| Object prefix | `SC_`, for SwapStone Circle |
| Older name | SwapStone Circle |

**LightFoot Village** is the home of the [LightFoot](LightFoot.md): "Misty swamps and ancient trees create a mysterious home for this reclusive dinosaur tribe" (message 0x3EC). It lies between [ThornTail Hollow](ThornTail-Hollow.md) and [Cape Claw](Cape-Claw.md), and it hides the entrance to a [Krazoa shrine](Krazoa-Shrines.md).

## In this build

All 32 landscape blocks are on the disc.

| Objects | Number | Note |
| --- | --- | --- |
| `SC_babylightfoo` (713) | 20 | |
| `SC_lightfoot` (712) | 6 | |
| `SC_musclelightf` (717), `SC_chieflightfo` (711) | 1 each | Musclefoot and the Chief |
| `SC_totempole` (731) | 6 | Tall pole with carved heads and a winged figure on top |
| `SC_totempuzzle` (732) | 6 | Log pieces |
| `SC_totembond` (733), `SC_totemstrengt` (739) | 1 each | The pole where Fox is tied up, and the test of strength |
| `SC_throne` (740) | 1 | Seat of the Chief, with three coloured feathers |
| `SC_paypoint` (724), `SC_capeclawdoor` (723) | 1 each | The toll and its door |
| `SC_blockplace` | 3 | For the triangle, square and circle blocks (727 to 729) |

Passages: 0x47 "LinkG - hollow to lightfoot" and 0x48 "LinkH - lightfoot to capecl".

## What happens here

1. **The trap.** A whimpering LightFoot turns out to be a lure (0xB8). The Chief takes Fox for a thief who gave their treasure to the SharpClaw, and ties him to a pole (0xB9). Tricky has to help with the Flame command.
2. **Totem Pole Test.** All four poles have to be activated, faster than Musclefoot's record of "4m 30secs" (0x2F8). The code starts a timer of 270 seconds, which is just that. (Proven)
3. **Strength test.** A pushing match against the muscular LightFoot. The player presses A again and again; the opponent gets stronger with time. (Proven from the code at 0x801D49D8, not played)
4. **The totem puzzle.** Six log pieces have to be turned right to open the way to the shrine: "Can you see the image within the sections of the Totem Pole?" (task text 0x15F). The code sets bit 0x639 when all six fit. (Proven)
5. **The lost babies.** A mother asks for her young, in three groups of three: in the trees, in the forest and underground (0x448 and following).

### The toll

The door to Cape Claw costs 60 [scarabs](Scarab.md): "Pay 60 Scarabs to Enter CapeClaw" (0x312). The price is not in the code but in the placement of `SC_paypoint`, and it is 60 there too. Paying sets bit 0x92E, for which the door beside it waits. (Proven)

## From SwapStone Circle to LightFoot Village

| Where | What it says |
| --- | --- |
| *Dinosaur Planet* ROM of December 2000, map 0x0E | "SwapStone Circle", 6 x 5 blocks, 445 objects |
| `LEVELNAMES.bin` | "SwapStone Circle" |
| Folder `swapcircle` | An older landscape file `mod22.bin` with the same block number; its name is in neither executable |
| Unused `GAMETEXT.bin` | Two signs: "SWAPSTONE CIRCLE / Land of the trespassing lightfoots" and "LIGHTFOOT / VILLAGE" |

`GAMETEXT.bin` holds the [2001 script](Text-files.md). So the renaming is recorded in one file. That file also has the scene at the pole in its older form, with [Krystal](Krystal.md) and [Kyte](Kyte.md) in the places of Fox and Tricky. Task text 0x15B of this build kept a piece of it: "Use the Cloudrunner's flame power to help you", though Tricky, an [EarthWalker](EarthWalker.md), makes the flame now.

`SC_CloudrunnerA` (742, DLL 0x1E5), a CloudRunner with a flame, is still in the object list and in no map. (Not placed: Proven; left from that scene: Probable)

## Sources

- Disc: `MAPINFO.bin`, `MAPS.bin`, `OBJECTS.bin`, `LEVELNAMES.bin`, `GAMETEXT.bin`, `gametext`, models of the folder `lightfoot`, code of DLLs 0x1E1 to 0x1E9 in `main.dol`
- Map names in the *Dinosaur Planet* ROM of December 2000

Categories: Places, Dinosaur Planet leftovers
