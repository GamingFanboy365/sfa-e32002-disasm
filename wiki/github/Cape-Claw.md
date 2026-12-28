# Cape Claw

| Cape Claw | |
| --- | --- |
| Role | Level |
| Map | 0x1D "Cape Claw", 12 x 11 blocks, 906 placements |
| Folder | `capeclaw` |
| Text set | `CapeClaw` |
| Object prefix | `CC` |

**Cape Claw** is "a beach paradise taken over by SharpClaw" (message 0x3F4). It is reached from [LightFoot Village](LightFoot-Village.md), and the [Ocean Force Point](Ocean-Force-Point.md) lies behind it.

## In this build

All 34 landscape blocks are on the disc.

| Objects | Number | Note |
| --- | --- | --- |
| `tallpalmtree`, `FernCurly` | 29, 18 | |
| `sharpclawGrunt`, `CannonClaw` (97) | 5, 1 | [SharpClaw](SharpClaw.md); the cannon beside it is a `DIMCannon` from the Dark Ice Mines |
| `CC_HighTop` (494) | 1 | A [HighTop](HighTop.md), DLL 0x2BA |
| `CClightfoot` (509) | 1 | A captive [LightFoot](LightFoot.md), DLL 0x1B0 |
| `CCqueen` (513) | 1 | The [Queen CloudRunner](Queen-CloudRunner.md), DLL 0x1AF |
| `CCgoldbar` (519) | 4 | |
| `CCgasvent` (515) | 4 | |
| `CCfireCrystal` (508), `CCpedstal` (502) | 1, 3 | |
| `CCSharpclawPad` (507), `CCclawOnlyDoor` (504) | 1 each | For the SharpClaw disguise |
| `CCTestInfotext` (492) | 1 | A test object by its name, but placed |

The passage to the temple is map 0x49 "LinkJ - capeclaw 2 ocean fo".

## What happens here

- **The queen in the cell.** The Queen CloudRunner has been locked in by General Scales. She does not get on with Tricky's tribe: "He is an EarthWalker, I am a CloudRunner. Our tribes do not see eye to eye" (0x4B). Task text 0x142 names the way to free her: "A room full of gas leads to a dino in trouble."
- **Gold for the HighTop.** "The HighTop has a fondness for all things gold" (0x4AF). The code counts the bars that are brought and sets a bit at the fourth. There are four bars in the map. (Proven)
- **The Fire Gem.** It holds "the sacred Krazoa Flame" and has to go back to a Krazoa head, which opens the path to the temple (0x474). Another text of the same build calls it FIRE CRYSTAL, and so does the object.
- **The LightFoot captive.** Freed, he is not grateful: "Me trust no one" (0x56).

## A shrine that is gone

The object list has a whole group for a shrine of Cape Claw, and no map uses it (Not placed: Proven):

| Object | Number |
| --- | --- |
| `CCSHcol` | 1033 |
| `CCSH_Shrine` | 1034, with its own code, DLL 0x1C3 |
| `CCSH_Spirit`, `CCSH_SpiritPriz` | 1035, 1036 |
| `CCSH_ObjCreator` | 1037 |
| `CCSH_Door1` to `CCSH_Door4` | 1038 to 1041 |

The *Dinosaur Planet* ROM of December 2000 has a map "CCShrine" at number 0x29. In this build that number belongs to the [World Map](World-Map.md).

## Sources

- Disc: `MAPINFO.bin`, `MAPS.bin`, `OBJECTS.bin`, `gametext`, code of DLLs 0x1AF to 0x1B3, 0x1C3 and 0x2BA in `main.dol`
- Map names in the *Dinosaur Planet* ROM of December 2000

Categories: Places
