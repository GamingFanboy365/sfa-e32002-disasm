# Krazoa shrines

| Krazoa shrines | |
| --- | --- |
| Role | Hidden places where a test is passed to win a Krazoa Spirit |
| Maps | 0x1F to 0x22, 0x27; also 0x28 "BOSS Scales" |
| Folders | `ecshrine`, `dfshrine`, `mmshrine`, `dbshrine`, `gpshrine`, `nwshrine` |
| Older names | Shrines named after places of *Dinosaur Planet* |

A **Krazoa shrine** hides a [Krazoa Spirit](Krazoa-Spirit.md). Whoever passes its test carries the Spirit away inside his body, and has to release it in [Krazoa Palace](Krazoa-Palace.md). Message 0x285 speaks of six Spirits. This disc has five tests.

## The five tests

| No. | Test | Map | Folder | Placements | What has to be done | Entered from (task texts) |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Observation, or Skill | 0x21 | `ecshrine` | 102 | The Spirit hides in one of six urns, which then move. Find it "three times in a row" (0xD4) | [Krazoa Palace](Krazoa-Palace.md) |
| 2 | Combat | 0x1F | `dfshrine` | 36 | Beat all [SharpClaw](SharpClaw.md), eight Grunts and two Assassins, within a time limit (0x3AC) | [Moon Mountain Pass](Moon-Mountain-Pass.md) |
| 3 | Fear | 0x20 | `mmshrine` | 97 | "You must stand and face your deepest fear" (0x460) | [LightFoot Village](LightFoot-Village.md) |
| 4 | Strength | 0x27 | `dbshrine` | 52 | A pushing match against a SharpClaw (0x462) | [SnowHorn Wastes](SnowHorn-Wastes.md) |
| 5 | Knowledge | 0x22 | `gpshrine` | 126 | "Match the items with the levels" (0x464) | [Walled City](Walled-City.md) |

From the code (Proven, not played): the time limit of the Test Of Combat is 300 seconds, and who fails or leaves is sent back to Moon Mountain Pass (warp 0x40). The match in the Test Of Strength is played with the A button.

### One test, two names

The first test is called "Test Of Skill" in the map list and in task text 0xFB. On the screen it is "Test Of Observation" (0x42D, 0xD4). Both names are in use in this build.

### Knowledge without a test

The Test Of Knowledge is not ready in this build, in two ways:

- **It falls apart.** The block table `gpshrine/mod43.tab` is out of date by 42 entries, so the game finds none of the landscape, and Fox falls through the floor. With a corrected table the shrine appears. (Tested in game)
- **It gives its prize at the door.** The function that runs the shrine (0x801BE168) sets the bit of the fifth Spirit, 0xC85, in every frame in which there is a player, before any part of the test. It also moves the palace on to act 5. (Proven from the code) It looks like a developer's shortcut that was left in. (Probable)

## The sixth test

Task text 0x1A6 names one more: "Beat the Test of Sacrifice", with the hint "Would put yourself before your friends?" No map, no screen text and no object with that name was found.

## The names in the files

The shrines kept their first names in the folders and objects. The ROM of December 2000 has these names for the maps:

| Map | *Dinosaur Planet* | This disc | Prefix |
| --- | --- | --- | --- |
| 0x1F | DFShrine | Test Of Combat | `DFSH`, Discovery Falls |
| 0x20 | MMShrine | Test Of Fear | `MMSH`, Moon Mountain |
| 0x21 | ECShrine | Test Of Skill | `ECSH` |
| 0x22 | GPShrine | Test Of Knowledge | `GPSH`, Golden Plains |
| 0x27 | DBShrine | Test Of Strength | `DBSH`, Diamond Bay |
| 0x28 | NWShrine | BOSS Scales | `NWSH`, Northern Wastes |
| 0x29 | CCShrine | [World Map](World-Map.md) | `CCSH`, [Cape Claw](Cape-Claw.md) |
| 0x2A | WGShrine | ZNot Used - WGShrine | `WGSH`, Willow Grove |

(Map names: Proven; the meaning of the letters follows from the place names of that game and is Probable)

So there were eight shrines, and the sixth became the arena for [General Scales](General-Scales.md): map 0x28 has the object `BossGeneralScal` (98) and eight Assassins.

## Leftovers

| Item | What it is |
| --- | --- |
| Map 0x2A "ZNot Used - WGShrine" | 58 objects and a shrine with its own code (`WGSH_Shrine`, DLL 0x1C5). Its landscape is not on the disc, and nothing was found that uses its warp 0x27 |
| Map 0x14 "ZNot Used - Krazoa Shrine" | 46 objects; no landscape: the old file `dfptop/mod28.bin` is a copy of the [test map](Test-maps.md) Animtest |
| The `CCSH` objects | Nine objects of the [Cape Claw](Cape-Claw.md) shrine, in no map |
| `MMSH_Scales` (989, DLL 0x1B5) | A figure with the model of General Scales for the Test Of Fear, in no map |
| `DFSH_Door1Speci` to `DFSH_Door4Speci` (1514, 1515, 1517, 1518) | Special doors, in no map |

Test Of Fear was one of the missions in the menu of the [debug executable](Debug-executable.md). The [2001 script](Text-files.md), the unused `GAMETEXT.bin`, has another line for it: "Will you stand and fight? Or run like a coward." That fits the [E3 2001 version](E3-2001-version.md): a recording from the show has Fox fighting a [SharpClaw](SharpClaw.md) in the hall of this shrine. The older landscape file `mmshrine/mod41.bin` has only this hall, with a solid floor and without the pit of the kiosk build. (Proven)

## Sources

- Disc: `MAPINFO.bin`, `MAPS.bin`, `OBJECTS.bin`, `GAMETEXT.bin`, `gametext`, code of DLLs 0x19E, 0x1B4, 0x1B7, 0x1BA and 0x1BF in `main.dol`
- Runs of the disc in an emulator, see [unused maps in the game](https://github.com/GamingFanboy365/sfa-e32002-disasm/blob/main/docs/unused_in_game.md)
- Map names in the *Dinosaur Planet* ROM of December 2000

Categories: Places, Dinosaur Planet leftovers
