# RedEye

| RedEye | |
| --- | --- |
| Role | Tribe of enemies, tyrannosaurs |
| Objects | `RedEye` (63), type 0x6A3, DLL 0x0CC |
| King | `KT_Rex` (132), type 0x3D9, DLL 0x298 |
| Maps | 0x0D [Walled City](Walled-City.md), 0x30 "BOSS TRex" |
| Source files of the king | `TREX_trex.c`, `TREX_levelcontrol.c`, `TREX_Lazerwall.c` (debug executable) |

The **RedEye** are a tribe of tyrannosaurs who have overrun the [Walled City](Walled-City.md), the home of the [EarthWalkers](EarthWalker.md). They are green with dark stripes, and wear guards on their legs. [General Scales](General-Scales.md) has "entrusted the stone to the RedEye king" (message 0x205).

## The common RedEye

| Object | Name | Type | DLL | Model | Placed |
| --- | --- | --- | --- | --- | --- |
| 63 | `RedEye` | 0x6A3 | 0x0CC | 60 | Walled City 4 |
| 313 | `WCTrexStatue` | 0x510 | 0x2DD | 1060, 1061 | Walled City 2 |
| 321 | `WCTrexTooth` | 0x522 | 0x0F4 | 1068, 1069 | In no map |
| 1155 | `RollingTrex` | 0x2DD | 0x13A | 60 | "Rolling Demo - Just In Case" 2 |

A RedEye has a life of 30. An ordinary hit only makes a sound. It has to be knocked over first, and only then do hits take life. (Proven)

What knocks it over is the wave of the [staff](Staff.md) that spreads over the ground, and only if game bit 0xC55 is set. (Proven) This bit makes the wave cost 20 energy in place of 10, so it is the stronger wave, probably the Super Ground Quake.

## The teeth

Their teeth open the way to the king: "Used RedEye teeth to open lower Temple" (0x16D). There is a silver one (0x276C) and a gold one (0x276D), and `WCTrexTooth` has a model for each.

## The king

The king has his own map, 0x30 "BOSS TRex", with the level folder `bosstrex`. His models are 103 and 104, at scale 4. He is blue-green with orange stripes, small horns on his head and leg guards.

He cannot be hurt until he is stunned. "Stand on the switches until the beam is on full", says the hint, and "you'll stun the RedEye!" (0x171).

| Object | Name | Placed |
| --- | --- | --- |
| 136 | `KT_RexFloorSwit` | 8 |
| 137 | `KT_Lazerwall` | 16 |
| 138 | `KT_Lazerlight` | 4 |
| 139 | `KT_Torch` | 4 |

From the code (Proven):

- Four floor switches make a full set. It changes which group of lasers is on.
- The king has states for charging, roaring, turning a corner, being electrocuted, being dazed and getting up.
- Hits count only while he is stunned, and only on two places of his body. Elsewhere they make sparks.
- The fight has four rounds, with three hits in each. One kind of hit takes one of the three, and any other kind that counts ends the round at once.

## Not used

| Object | Name | |
| --- | --- | --- |
| 149 | `Trex1` | In no map, no reference found. Put into a map as a test, it does not show up |
| 295 | `WCTrex` | In no map, and its code is gone (Proven) |

## The older names

In the [2001 script](Text-files.md) (the unused `GAMETEXT.bin`), Peppy reports: "The King of the RedEye Tribe is terrorizing Walled City".

A list of bosses in that file, and in the *Dinosaur Planet* ROM, has "GALADON", "KLANADACK" and "DRAKOR". The first is the boss of the mines ([Galdon](Galdon.md)) and the last is [Drakor](Drakor.md). So Klanadack may have been the RedEye king. (Probable) No text says so.

The ROM also has the tasks "USED REDEYE TEETH TO OPEN BOSS DOOR" and "REDEYE'S NEED GOOD DENTISTRY". It has `WCTrex`, `WCTrexChase`, `WCTrexTooth`, `KT_Rex` and its switches, but no object named `RedEye`.

## Sources

1. Disc: `OBJECTS.bin`, `MAPS.bin`, `gametext`, `GAMETEXT.bin`; code of `main.dol`; file names of the debug executable
2. Object names and text of the *Dinosaur Planet* ROM of December 2000

Categories: Enemies
