# General Scales

| General Scales | |
| --- | --- |
| Role | Ruler of the [SharpClaw](SharpClaw.md), the main enemy |
| Boss object | `BossGeneralScal` (98), type 0x7A6, DLL 0x0CC, model 77 |
| Scene objects | `generalscales` (142), `WM_GeneralScale` (906), `MMSH_Scales` (989), all model 78 |
| Boss map | 0x28 "BOSS Scales" |
| Source files | `scalesanim.c`, `WMgeneralscales.c` (debug executable) |

**General Scales** leads the SharpClaw against the other tribes. When Krystal meets him on his galleon, he is called "Ruler, tyrant and dictator of Dinosaur Planet." (message 0x4E8B). The press release for the finished game describes the task of [Fox](Fox-McCloud.md) as defeating "the devious General Scales" and mutated dinosaurs [1].

## What the text says about him

| Message | Text set | Content |
| --- | --- | --- |
| 0x4F | `Warlock` | He attacked Krazoa Palace to capture the Krazoa Spirits, and left an evil in it |
| 0x4EF5, 0x52BD | `Sequences` | He broke the seals of the Force Point Temples and took the [SpellStones](SpellStone.md); the planet was torn apart |
| 0x4F3E | `Sequences` | He gave Garunda Te an ultimatum; the GateKeeper's daughter gave in, and Scales enslaved the tribe |
| 0x10 | `CRFort` | He questions the [Queen CloudRunner](Queen-CloudRunner.md) and captures Fox |
| 0x2AB | `WorldMap` | He plans to turn dinosaurs into "powerful killing machines" on Dragon Rock |
| 0x20C | `WallCity` | He gives the order to fire on Fox, until Falco arrives |
| 0x20B | `WallCity` | Tricky reports: "I've just destroyed the evil General Scales, Tricky out!" |

He explains his rule himself: "I must control this planet with fear." (0x4E8B)

## In this build

| Object | Name | Type | DLL | Model | Placed |
| --- | --- | --- | --- | --- | --- |
| 98 | `BossGeneralScal` | 0x7A6 | 0x0CC | 77 | one in map 0x28 "BOSS Scales" |
| 142 | `generalscales` | 0x012 | 0x221 | 78 | maps 0x05 "Rolling Demo - Just In Case" and 0x1E "ZNot Used - Inside Galleon", one each |
| 906 | `WM_GeneralScale` | 0x189 | 0x236 | 78 | one in map 0x2B "CloudRunner - Race" |
| 989 | `MMSH_Scales` | 0x1B2 | 0x1B5 | 78 | no |
| 991 | `scalessword` | 0x1B8 | 0x132 | 136 | no |
| 210 | `CFScalesGalleon` | 0x0CE | 0x165, removed | 142 | no |

- **The boss** uses the DLL of ordinary enemies, 0x0CC, which also runs `GuardClaw` and `GCRobotPatrol`. The map holds him, 8 SharpClaw Assassins and 4 objects for cutscenes. Its landscape folder is `nwshrine`, the name of a Krazoa shrine. (Proven)
- **The sword** is a separate object. The scene commands of DLL 0x236 can create type 0x1B8 and attach it to him, take it away, and make him appear or vanish with an effect and two sounds. (Proven, code at 0x801F6568)
- **CFScalesGalleon** has a DLL number whose code was removed. It is in no map. (Proven)

## Cutscenes

`OBJSEQ.bin` lists the actors of every cutscene, and an object definition lists the cutscenes that it can start.

| Sequence | Started by | Actors besides him |
| --- | --- | --- |
| 0x083 | `SB_Galleon`, map 0x00 | Krystal, `SB_Cloudrunner`, and the prisoner and cage described under [Kyte](Kyte.md). Stream 131 (0x83) is `GB/Meeting`, 104 seconds |
| 0x041 | `CFseqobject`, map 0x0C | `AnimKytesMum`, five SharpClaw, a robot. The scene with the queen |
| 0x11E | `NW_seqobject`, map 0x0A | Garunda Te's story, message 0x4F3E: `NW_guardiandaug` and three SnowHorn |
| 0x3AD | `DFP_seqpoint`, map 0x15 "Ocean Force Point - Bottom" | Tricky, a SpellStone, two SharpClaw |
| 0x110, 0x2E0, 0x2E1 | `MMSH_Shrine`, map 0x20 "Test Of Fear" | none |

In the Test Of Fear he is probably an illusion that the shrine shows to the player. (Actor: Proven; meaning: Probable)

## His voice

The files in the `streams` folder carry a mark for the speaker. The lines of Scales are marked `gn`, for General. Message 0x20C is spoken in ten files from `WC/wc05a_sa` to `wc05j_fa`, and the order fits line by line: Fox, Scales, Fox, Scales, Scales ("Open fire!", 1.8 seconds), then Falco. (Proven for the order)

## Dinosaur Planet

- The names `generalscales`, `MMSH_Scales`, `scalessword` and `CFScalesGalleon` are also in the ROM of December 2000. (Proven)
- There Krystal meets him in the same scene, but he is only "ruler, tyrant and dictator of the Sharpclaw tribe" and calls her "animal girl".
- The older text shows a master above him, [Drakor](Drakor.md). The queen tells him: "You will never get what Drakor has promised you!" The copy of this scene in `GAMETEXT.bin` on the disc has lost that line. (Proven)
- A task there reads "GENERAL SCALES KILLS KYTE'S MOTHER". In this build she is captured and lives.
- In the [storyboards](Storyboards.md) of 1999 he wears a horned helmet and has claws in place of one hand.

## Sources

1. Nintendo of America press release, 23 September 2002, [printed by Nintendo World Report](https://nintendoworldreport.com/pr/7793/star-fox-adventures-ships)
2. Disc: `OBJECTS.bin`, `OBJSEQ.bin`, `OBJSEQ.tab`, `MAPS.bin`, `gametext`, `GAMETEXT.bin`, `audio/data/Streams.bin`; code of `main.dol`; names in `default.dol`
3. Object names and text of the *Dinosaur Planet* ROM of December 2000

Categories: Characters, Enemies
