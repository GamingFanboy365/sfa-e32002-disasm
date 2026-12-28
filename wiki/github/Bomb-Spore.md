# Bomb Spore

| Bomb Spore | |
| --- | --- |
| Role | Grows an exploding plant that breaks walls |
| Plant | `BombPlant` (1306), type 0x36D, DLL 0x1D4, model 207 |
| Spore | `BombPlantSpore` (1307), type 0x198, DLL 0x1D5, model 211 |
| Planting patch | `BombPlantingSpo` (1309), type 0x4B2, DLL 0x1D6 |
| Counter | game bit 0x66C |

A **Bomb Spore** is "full of explosive goodness!" (message 0x456). It comes from the Bomb Plant, a fat yellow fruit in a ring of ferns, and grows into a new plant when it is put into a planting patch.

## The circle

1. A hit makes the plant explode. It throws out three spores.
2. The spores drift in the wind and are collected when they reach the player.
3. At a planting patch the menu offers "Plant Bomb Spore" (0x41C). One spore is used, and the patch sets the game bit of a new plant.
4. That plant explodes next to something the player wants to break.

A plant that grew from a patch throws no spores; it clears its bit, so that the patch can be used again. A freezing hit does not set a plant off. (Proven, from the code)

## Where

| Map | Plants | Patches | Walls |
| --- | --- | --- | --- |
| 0x07 [ThornTail Hollow](ThornTail-Hollow.md) | 7 | 6 | 6 |
| 0x08 ThornTail Hollow, underground | 8 | 5 | |
| 0x17 [Ice Mountain](Ice-Mountain.md) | 1 | 1 | |
| 0x32 [Ocean Force Point](Ocean-Force-Point.md), top | | | 2 |

The walls are `SH_BombWall` (656, DLL 0x171), one object with ten models (217 to 226). `SH_BombWallUnde` (658) is in no map.

The [ThornTail Store](ThornTail-Store.md) sells single spores for 20 scarabs.

## Unused

`ARWSporeCollect` (1341) is a spore to collect in the [Arwing levels](Arwing-levels.md). Nothing places or creates it. (No reference found) The older trailer in [Films](Films.md) shows four counters during a flight, and one of them may be for spores. (Probable)

## Dinosaur Planet

The ROM of December 2000 calls the plant `SHrocketmushroo` and the spore `SHspore`. The unused text file `GAMETEXT.bin` still has an entry that nobody finished: "PLANT SPORE| ?".

## Sources

- Disc: `OBJECTS.bin`, `MAPS.bin`, `gametext`, `GAMETEXT.bin`; code of DLLs 0x1D4 to 0x1D6 in `main.dol`
- Object names in the *Dinosaur Planet* ROM of December 2000

Categories: Items
