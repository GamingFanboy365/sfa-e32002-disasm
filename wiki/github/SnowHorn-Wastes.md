# SnowHorn Wastes

| SnowHorn Wastes | |
| --- | --- |
| Role | Level |
| Map | 0x0A "SnowHorn Wastes", 8 x 8 blocks, 1129 placements |
| Folder | `nwastes` |
| Text set | `NWastes` |
| Object prefix | `NW_`, for Northern Wastes |
| Older name | Northern Wastes |

**SnowHorn Wastes** is the snow country of the [SnowHorn](SnowHorn.md), "covered in snow and ice and home to the SnowHorn Tribe" (message 0x3ED). The player crosses it early, on the way to [ThornTail Hollow](ThornTail-Hollow.md), and comes back later for the SnowHorn GateKeeper, Garunda Te (message 0x4F3E).

## In this build

All 35 landscape blocks of the map are on the disc. Only Walled City has more placements.

| Objects | Number | Note |
| --- | --- | --- |
| `SnowTree4`, `SnowTree1` | 84, 68 | |
| `sharpclawSnowcl` | 14 | [SharpClaw](SharpClaw.md) in snow clothing |
| `GuardClaw` (46) | 1 | |
| `ChukChuk`, `Snipluck` | 5, 2 | See [Enemies](Enemies.md) |
| `NW_mammothhelp`, `NW_mammothblue`, `NW_mammothwalk`, `NW_mammothguard` (630 to 633) | 1, 1, 2, 1 | The SnowHorn, all run by DLL 0x1CC |
| `fuelCell` | 9 | See [Fuel Cell](Fuel-Cell.md) |
| `NW_alpineroot` (626) | 2 | Food for a hungry SnowHorn |
| `NW_tricky` (636) | 1 | See [Tricky](Tricky.md) |
| `SC_Shrine_door` | 1 | Door of a [shrine](Krazoa-Shrines.md) |

Two passages belong to the area: map 0x43 "LinkC - Wastes to Hollow" and map 0x38 "LinkB - Ice2Wastes". The second one does not load as shipped, because the folder table sends it to `animtest` (see [Test maps](Test-maps.md)).

## Tasks

| What the player does | Evidence |
| --- | --- |
| Learns Tricky's commands and finds the way to ThornTail Hollow | Task texts 0x107, 0x108, 0x10B |
| Gets past the GuardClaw and frees the GateKeeper | 0x116, 0x117: "A SnowHorn with a full belly can be very strong" |
| Collects frost weeds for a trapped SnowHorn | Message 0x8, code at 0x801C65F8 |
| Brings two alpine roots, one after the other | Message 0x7B: "Bring me another root"; code at 0x801C6EE0 |
| Returns a stolen artifact and blows the Call of the SnowHorn | Messages 0x48 and 0x71 |
| Enters the shrine | Task text 0x17B |

### Six weeds or ten

The trapped SnowHorn says "If you bring me **six** frost weeds". The code counts the tumbleweeds that are brought to it, and is not satisfied before the count is **ten**. (Proven from the code at 0x801C6A5C, not played) The older program on the disc, the [debug executable](Debug-executable.md), is satisfied with **six** (0x8024D9F8), and the [2001 script](Text-files.md) asks for **twelve**. (Proven) So the number went from twelve to six and then to ten, and the text was not changed the last time. (Probable for the order)

### The challenge

The artifact had been stolen "around the same time a strange floating dinosaur visited the Wastes" (0x48). Another line says that the floating dinosaur "tried to sell me the very same object" (0x218), so the thief or his fence is the [Shopkeeper](Shopkeeper.md). (Probable)

In return the player may take the challenge. The control object `NW_levcontrol` starts a countdown of 120 seconds; the horn then has to be blown at a list of points, and each of them adds time. (Proven from DLL 0x1D0, not played)

## Internal names

- The *Dinosaur Planet* ROM of December 2000 calls the map "Northern Wastes", and so does the unread list `LEVELNAMES.bin` on this disc.
- `main.dol` itself still has the debug line "Northern Wastes Act is not 1!!!!!!" at 0x80315FDC.
- The [shrine map](Krazoa-Shrines.md) with the folder `nwshrine` also has its name from here.

## The older story

The unused `GAMETEXT.bin` holds the [2001 script](Text-files.md). For the Wastes it has some things that differ:

- A SnowHorn gives the player a map: "this is a map of SnowHorn Wastes", with the hint that other tribes have maps too.
- Task 268 spells out how to pass the GuardClaw: "Used Distract command to fool Guardclaw". Here the same task only says "You're not alone in this adventure" (0x116). The command itself is still in the text, as message 0x2713.

## Not in any map

| Object | Number | Note |
| --- | --- | --- |
| `NW_guardiandaug` | 634 | The GateKeeper's daughter, called Belina Te in message 0xCA, with the model of `NW_mammothwalk` (174). Run by the cutscene DLL 0x0C9, so not being placed is normal |
| `NW_animmammoth` | 635 | Cutscene mammoth |
| `NW_IcePrisonPie` | 615 | Pieces of `NW_IcePrison`, which is placed |
| `NW_tree`, `NW_AnimGeyser`, `NW_AnimBoulder` | 620, 622, 624 | |
| `NW_trickyball` | 625 | |
| `nw_testobj` | 643 | A test object by its name |

## Sources

- Disc: `MAPINFO.bin`, `MAPS.bin`, `OBJECTS.bin`, `LEVELNAMES.bin`, `GAMETEXT.bin`, `gametext`, code of DLLs 0x1CC and 0x1D0 in `main.dol`
- Map names in the *Dinosaur Planet* ROM of December 2000

Categories: Places, Dinosaur Planet leftovers
