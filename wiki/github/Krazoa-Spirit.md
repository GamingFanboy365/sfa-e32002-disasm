# Krazoa Spirit

| Krazoa Spirit | |
| --- | --- |
| Role | Reward of the shrines |
| Model | 635, a blue head with long trailing spikes |
| Prize objects | `DFSH_SpiritPriz` (980) and one for each other shrine |
| DLL | 0x1A0 |
| Place of release | `WM_spiritplace` (924) in the [Krazoa Palace](Krazoa-Palace.md) |

The **Krazoa Spirits** hold "great powers". Scales attacked the palace to capture them, and they were hidden all over the planet (message 0x4F). Fox wins them in the [Krazoa shrines](Krazoa-Shrines.md), carries them in his body and releases them in the palace.

## The order

The text of each shrine says which spirit it holds. (Proven)

| No. | Shrine | Message |
| --- | --- | --- |
| 1 | Test Of Skill | 0xD2 |
| 2 | Test Of Combat | 0x3AD |
| 3 | Test Of Fear | 0x461 |
| 4 | Test Of Strength | 0x463 |
| 5 | Test Of Knowledge | 0x465 |
| 6 | none | none |

"There are 6 Spirits to find", says message 0x285. For the sixth the disc has only its name in a list, and six places in the palace. The task list stops at "Released 5th Krazoa Spirit" (0x1A3). There is no map or text for a sixth test. (No reference found)

## Prize objects

Seven shrines have a prize object of their own, all with the same model and code:

| Prefix | Object | Shrine on this disc |
| --- | --- | --- |
| `EC` | 995 | Test Of Skill |
| `DF` | 980 | Test Of Combat |
| `MM` | 990 | Test Of Fear |
| `DB` | 1030 | Test Of Strength |
| `GP` | 1010 | Test Of Knowledge |
| `WG` | 1140 | Map 0x2A "ZNot Used - WGShrine" |
| `CC` | 1036 | None; map 0x29, once CCShrine, is the [World Map](World-Map.md) |

None is placed; cutscenes create them. The last two belong to shrines of *Dinosaur Planet* that were dropped.

## Placeholder text

Messages 0x3C3 to 0x3C9 were meant to describe each spirit. They were never written. The first one reads: "Collected on DarkIce Mines. (Or maybe not, I don't know. I'm just making this up as I go along.)"

## Not to be confused

- Without a spirit the [WarpStone](WarpStone.md) refuses the way to the palace: "You cannot go to Krazoa Palace until you have a Spirit!" (0x2A)
- The small spirits on a life-force door (`SpiritDoorLock`, 1303, and `SpiritDoorSpiri`, 1304) are a counter: they "tell you how many bad guys you must defeat before the door will open" (0x4B5).

## Dinosaur Planet

The ROM of December 2000 has eight shrines. `GAMETEXT.bin` on the disc, which is not used, still counts that way after the first spirit: "There are 7 more that must be returned to Warlock Mountain!" Warlock Mountain was the older name of the Krazoa Palace.

## Sources

- Disc: `OBJECTS.bin`, `MAPS.bin`, `gametext`, `GAMETEXT.bin`; code of DLLs 0x1A0 and 0x238 in `main.dol`
- Maps and text in the *Dinosaur Planet* ROM of December 2000

Categories: Items
