# Voices

| Voices | |
| --- | --- |
| Files | 749 in the folder `streams`, 1.7 hours, music included |
| List | `audio/data/Streams.bin`, 594 entries |
| Files without an entry | 177 |
| Older speech | `MPEG.bin`, 1,037 clips from the Nintendo 64 version |

Most **voices** on the disc are single files in the folder `streams`, sorted by place. Their names tell more than they were meant to: who speaks, in which scene, and in which order.

## How the names work

`cf03g_gn` is a line in `CRF`, [CloudRunner Fortress](CloudRunner-Fortress.md): scene 3, line g, spoken by [General Scales](General-Scales.md). The last two letters mark the speaker. The marks below fit the order of speakers in the texts; the files were compared by name, order and length, and not listened to. (Probable)

| Mark | Speaker | Files |
| --- | --- | --- |
| `sa` | [Fox](Fox-McCloud.md), after [Sabre](Sabre.md), the hero before him | 69 |
| `tl` | [ThornTail](ThornTail.md) | 63 |
| `kr` | [Krystal](Krystal.md) | 40 |
| `pe`, `sl`, `gp`, `rb` | [Peppy, Slippy](Peppy-Slippy-and-ROB.md), General Pepper, ROB | 40, 39, 36, 4 |
| `qu` | A queen: EarthWalker in `TTH`, [CloudRunner](Queen-CloudRunner.md) in `CRF` | 32 |
| `tr` | [Tricky](Tricky.md) | 31 |
| `gn` | General Scales | 24 |
| `sk` | [Shopkeeper](Shopkeeper.md) | 17 |
| `sh` | [SnowHorn](SnowHorn.md) | 15 |
| `gd` | The GateKeeper's daughter, in the DarkIce Mines | 9 |
| `ka` | A Krazoa | 8 |
| `ht` | [HighTop](HighTop.md) | 8 |
| `ke` | The king of the EarthWalkers | 7 |
| `ew` | [EarthWalker](EarthWalker.md) | 7 |
| `kt` | [Kyte](Kyte.md) | 5 |
| `ss` | The [WarpStone](WarpStone.md), once SwapStone | 4 |
| `fa` | Falco | 4 |

Not settled: `bh` (19 files, all in `CRF`), `cr`, `sc`, `sf`, `mt` and `cb`. In *Dinosaur Planet* the guardian of the CloudRunner Fortress is called Bonehead, which would fit `bh`.

Kyte's mark is the odd one. She has no part in the text of this build, yet her five files are in the list.

## Two systems of names

The shopkeeper's 17 lines are on the disc twice: as `SSS/ss01a_sk` and as `SK/shop1a`, and so on. The files are the same, byte for byte, and so are the last letters. (Proven) This shows that files were renamed from plain names to the system with speakers. Which came first is not on the disc, but folders such as `SW` (`mtalkg1`, `trguide1`) keep the plain style.

## Files the game cannot play

177 files are missing in the list, so the game has no number for them. (No reference found)

- 92 are copies of a listed file under another name. All 48 of the messages from the [Great Fox](Great-Fox.md) in `COMM` are there twice, with and without `cm` in the name.
- 85 exist only once and are recordings heard nowhere else. 75 of them are in `TTH`, the folder of [ThornTail Hollow](ThornTail-Hollow.md).
- Three entries point to nothing: `CRF/cf09f_sa`, `IM/arrive` and `LF/mommyhelp3`. The last file does exist, in the folder `LV`.

## The Nintendo 64 speech

`MPEG.bin` is the speech bank of *Dinosaur Planet*, with 1,037 clips. 1,033 of them are in the ROM of December 2000. The other four, 669, 670, 748 and 749, are only here. Nothing in the kiosk game plays the bank. (No reference found)

Some of these recordings are still in use, though, as copies in `streams`. ThornTails (`sh06a_tl`, `sh06e_tl`), the [Shopkeeper](Shopkeeper.md) (`ss01a_sk`, `ss01l_sk`, `ss02f_sk`) and a CloudRunner (`cf07g_cr`) speak with the same takes as in the ROM, and so do the files `dm05a_sa`, `dr01c_sa` and `dr03g_sa`. (Proven) So parts of the speech are older than the change to a Star Fox game.

## Sources

- Disc: `streams`, `audio/data/Streams.bin`, `gametext`, `MPEG.bin`
- `MPEG.bin` and text in the *Dinosaur Planet* ROM of December 2000

Categories: The build, Unused content
