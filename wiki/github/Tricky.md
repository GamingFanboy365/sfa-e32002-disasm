# Tricky

| Tricky | |
| --- | --- |
| Role | Sidekick of Fox |
| Tribe | [EarthWalker](EarthWalker.md); the text calls him a prince |
| Object | `Tricky` (4), type 0x24, DLL 0x0C7 |
| Model number | 3 |
| Source file | `tricky.c` (debug executable) |

**Tricky** is the young EarthWalker who follows [Fox](Fox-McCloud.md). The press release for the finished game describes him as a native triceratops, Prince Tricky [1]. In this build his mother is the Queen EarthWalker
in [ThornTail Hollow](ThornTail-Hollow.md); his father, the king, is held in the Walled City (messages 0x10E, 0x0A6, 0x2AA).

## Commands

Names in messages 0x3F7 to 0x3FC, with the shorter list in message 0x3AB:

| Message | Command | Short name |
| --- | --- | --- |
| 0x3F7 | Call Tricky | Heel |
| 0x3F8 | Throw Ball | Play |
| 0x3F9 | Find Secret | Find |
| 0x3FA | Use Flame | Flame |
| 0x3FB | Decoy Move | Decoy |
| 0x3FC | Tricky Stay! | Stay |

The list on the C-stick has only five of the six. "Decoy Move" is missing, although Tricky can still do it and [Galdon](Galdon.md) can only be hurt that way. The [E3 2001 version](E3-2001-version.md) still had it; the [old item list](Old-item-list.md) calls it "DISTRACT: GuardClaws cannot resist this". (Proven)

He is fed [Blue GrubTub Fungus](GrubTub.md), 15 [scarabs](Scarab.md) each in the shop. With no food at all he stays where he is; with a full stomach (20 of 20) he runs after Fox. (Proven in an emulator, in ThornTail Hollow) His ball costs 25.

## In this build

| Object | Name | DLL | Placed |
| --- | --- | --- | --- |
| 4 | `Tricky` | 0x0C7 | no |
| 9 | `AnimTricky` | 0x0C9 | one in map 0x17 "Ice Mountain" |
| 636 | `NW_tricky` | 0x1CD | one in map 0x0A "SnowHorn Wastes" |
| 672 | `SH_tricky` | 0x1D1 | one in map 0x07 "ThornTail Hollow" |
| 396 | `DIM_tricky` | 0x1FC | one in map 0x13 "DarkIce Mines - Top" |
| 1236 | `TrickyWarp` | 0x107 | 2079, in 16 maps |
| 1238 | `TrickyGuardSpot` | 0x126 | four in map 0x07 |
| 1237 | `TrickyGuard` | 0x108 | no |
| 5, 6 | `TrickyBadge`, `TrickyBadgeChea` | none | no |
| 11, 12, 13 | `TrickyExclamati`, `TrickyQuestion`, `TrickyFood` | none | no |

- `TrickyFood` is a small red mushroom that hops beside Fox for some seconds when Tricky is hungry. Its model is almost without colours, so it looks unfinished. (Seen in an emulator; that hunger starts it is Probable)
- `TrickyWarp` makes up more than a tenth of all 18,313 placements in the game. By its name and number it is a grid of points where he may reappear near the player. (Probable)
- `TrickyGuard` has code of its own but is in no map, while `TrickyGuardSpot` is. (Proven; whether code creates `TrickyGuard` was not checked)

## How he finds his way

Error messages in both executables show that he moves inside numbered "walk groups" joined by "patches", for example "Tricky is neither in a walkgroup or in a patch" and "moveTricky: out of water". The debug executable adds "Tricky's target object has been
unloaded while STATE_ONLY_MOVEMENT". Put down outside of any walk group, he does not move. (Proven in an emulator)

## Internal names

`Tricky`, `AnimTricky` and `TrickyWarp` are also object names in the *Dinosaur Planet* ROM of December 2000. There he went with [Sabre](Sabre.md); Krystal had a flying companion named [Kyte](Kyte.md) [2]. Kyte's objects are still in this build: `AnimKyte` (10), `SB_CageKyte` (764) and
`SB_KyteCage` (760), the last two in map 0x50 "galleonship", and `KytesMum` (143) in [CloudRunner Fortress](CloudRunner-Fortress.md).

## Sources

1. Nintendo of America press release, 23 September 2002, [printed by Nintendo World Report](https://nintendoworldreport.com/pr/7793/star-fox-adventures-ships)
2. Interview with Phil Tossell of Rare, [Time Extension](https://www.timeextension.com/features/the-making-of-star-fox-adventures-nintendo-was-really-trusting-of-our-ability-to-make-a-great-game)
3. Disc: `OBJECTS.bin`, `MAPS.bin`, `gametext`, `main.dol`, `default.dol`

Categories: Characters
