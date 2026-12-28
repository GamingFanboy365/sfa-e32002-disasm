# Moon Mountain Pass

| Moon Mountain Pass | |
| --- | --- |
| Role | Level between ThornTail Hollow and the Volcano Force Point |
| Map | 0x12 "Moon Mountain Pass", 10 x 8 blocks, 899 placements |
| Folder | `mmpass` |
| Text set | `MMPass` |
| Object prefix | `MMP_` |

**Moon Mountain Pass** is a place where a moon fell. "Millions of years ago, the second moon of Dinosaur Planet came crashing to the ground", bringing "strange creatures from space" and creating the [SharpClaw](SharpClaw.md) (message 0x3F1). It is the only text on the disc that we found about the origin of the SharpClaw.

## In this build

All 25 landscape blocks are on the disc. The plants are of a kind of their own: 96 `AlienGrassClump` and 25 `AlienTreePatch`.

| Objects | Number | Note |
| --- | --- | --- |
| `MMP_CraterFlame` (596) | 14 | |
| `Kaldachom` (38) | 14 | Enemy that hides in the ground. The source name in the code is `MMP_cratercritter` |
| `MoonSeedBush`, `MoonSeedPlantin`, `MoonSeedVine` | 8 each | Seeds are planted in soft soil and grow to vines |
| `MMP_gyservent` (607) | 6 | Gas vents, DLL 0x1AB |
| `MMP_moonrock` (608) | 3 | Rocks to put on the vents, DLL 0x1AA |
| `MMP_asteroid_re` (604) | 1 | The meteor, DLL 0x1A8 |
| `CFTreasWindLift` | 5 | Named after [CloudRunner Fortress](CloudRunner-Fortress.md) |

Two passages join it to its neighbours: 0x45 "LinkE - hollow to moon pass" and 0x46 "LinkF - moonpass to volcano". The second one has the cogs, the fire holes and `MMP_barrel`, the rolling barrels of task text 0x12E ("Dodge the barrels and use the key").

## The meteor

A meteor blocks the way, and "there are some gas holes in front of the meteor" (task text 0x135). The six vents each have a game bit of their own, 0x88E to 0x893. A rock on a vent sets its bit, two counters follow, and the height and the sound of the meteor depend on one of them. A cutscene then changes the stars and the light and sets bit 0x87B. (Proven from the code, not played) So closing holes drives the gas under the meteor until it lifts. (Probable)

## The dying Krazoa

A voice asks for help here: "I need Krazoa Spirits or I will not survive" (0x2F3). It also says that Krystal did its test first, and is now in danger. The scene tells Fox to collect the other [Spirits](Krazoa-Spirit.md). Behind it lies the [shrine](Krazoa-Shrines.md) of the Test Of Combat: task text 0x136 says "Many MoonSeeds will lead to the shrine entrance."

The recorded lines of this scene are in the folder `MMP`. Their file names end in short codes for the speakers, such as `kr`, `sa`, `tr` and `ka`. `sa` is a trace of [Sabre](Sabre.md), whose place Fox took, see [Voices](Voices.md). (Probable)

## Not in any map

| Object | Number | Note |
| --- | --- | --- |
| `MMP_telescope` | 600 | Has a model (337) but no DLL, so it could not do anything |
| `MMP_Bridge` | 610 | Shares its models with the bridge of [Walled City](Walled-City.md) |
| `MMP_Key` | 735 | |
| `MMP_OrganicLigh` | 597 | |
| `MMP_asteroid_fl` | 606 | |
| `MMP_Krazoa`, `MMPAnimSharpcla` | 609, 611 | Cutscene objects; not being placed is normal |

## Compared with *Dinosaur Planet*

The area had the same name in the ROM of December 2000, with a slightly smaller map (9 x 8 blocks) and 555 objects.

## Sources

- Disc: `MAPINFO.bin`, `MAPS.bin`, `OBJECTS.bin`, `gametext`, names of the voice files, code of DLLs 0x1A6 to 0x1AB in `main.dol`
- Map data in the *Dinosaur Planet* ROM of December 2000

Categories: Places
