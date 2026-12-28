# GrubTub

| GrubTub Fungus | |
| --- | --- |
| Role | Food for [Tricky](Tricky.md) (blue); medicine (white) |
| Blue GrubTub | `BlueMushroom` (1266), type 0x6A, DLL 0x1D2, model 205 |
| White DocTub | `SH_whitemushroo` (677), type 0x658, model 206 |
| Counters | game bits 0xC1 (blue) and 0x66D (white) |

The **GrubTub Fungus** is a mushroom that runs away. The blue kind is "EarthWalker's favourite food" (message 0x257) and keeps Tricky working. The white **DocTub Fungus** is a medicine for a sick [EarthWalker](EarthWalker.md). In the files both are simply mushrooms.

## Behaviour

The fungus watches the player, creeps away and then runs. If a wall is in the way it tries other directions in steps of 20 degrees. A hit stuns it for a few seconds, and then it can be picked up. (Proven) Tricky hints at this himself: "they're too hard for me to catch. Try stunning them with your staff" (0x3D0).

## Blue GrubTub

181 are placed in 16 maps. Only a few other objects are placed more often.

| Map | Placed |
| --- | --- |
| 0x02 [Dragon Rock](Dragon-Rock.md), top | 30 |
| 0x0A [SnowHorn Wastes](SnowHorn-Wastes.md) | 24 |
| 0x13 and 0x1B [DarkIce Mines](Dark-Ice-Mines.md) | 19 and 18 |
| 0x04 [Volcano Force Point](Volcano-Force-Point.md) | 14 |
| 0x12 [Moon Mountain Pass](Moon-Mountain-Pass.md) | 13 |
| 0x03 "ZNot Used - Krazoa Palace" | 11 |
| 9 other maps | 3 to 9 each |

Two more versions exist: `LINK_BlueMushro` (477, model 1240), three times in map 0x38, and `SPBlueMushroom` (951) in the [ThornTail Store](ThornTail-Store.md).

## White DocTub

Six are placed, all in map 0x08, the caves below [ThornTail Hollow](ThornTail-Hollow.md). That is exactly the number the queen of the EarthWalkers needs: "You need to collect 6 of these and feed them to the Queen EarthWalker." (0x45F) A ThornTail knows the place: they "only grow inside the ancient well" (0x21E).

## Relatives

- `SH_killermushro` (678, DLL 0x1D3, model 204) is a hostile mushroom; 30 are placed, 21 of them in ThornTail Hollow and its caves.
- `ARWMushroomColl` (1340) is a mushroom to collect in the [Arwing levels](Arwing-levels.md). It is in no map. The older trailer on the disc shows a counter with red mushrooms, see [Films](Films.md). (Probable that they belong together)

## How the name changed

| Text | Name |
| --- | --- |
| *Dinosaur Planet* ROM, December 2000 | Blue mushroom, white mushroom |
| `GAMETEXT.bin` on the disc, unused | "BLUE MUSHROOM", "WHITE MUSHROOM"; the medicine is also "Healing Mushrooms" |
| `gametext`, used | "Blue GrubTub Fungus", "White DocTub Fungus" |

The unused file also lists a red mushroom, "Flame Fuel" for Tricky, an old mushroom, three sizes of mushroom bag, and grubs in three colours as food for a CloudRunner. "Grub" and "mushroom" were two kinds of food then. The new name may join them. (Not proven)

## Sources

- Disc: `OBJECTS.bin`, `MAPS.bin`, `gametext`, `GAMETEXT.bin`; code of DLL 0x1D2 in `main.dol`
- Object names and text in the *Dinosaur Planet* ROM of December 2000

Categories: Items
