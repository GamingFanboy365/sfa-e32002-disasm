# Queen CloudRunner

| Queen CloudRunner | |
| --- | --- |
| Role | Queen of the CloudRunner tribe and a GateKeeper |
| Objects | `KytesMum` (143), `AnimKytesMum` (144), `CCqueen` (513) |
| Models | 9 in the fortress, 453 in [Cape Claw](Cape-Claw.md) |
| Home | [CloudRunner Fortress](CloudRunner-Fortress.md) |

The **Queen CloudRunner** rules the flying dinosaurs of [CloudRunner Fortress](CloudRunner-Fortress.md). The text gives her no other name. Inside the files she is still "Kyte's mum": [Kyte](Kyte.md), her daughter, was [Krystal](Krystal.md)'s companion in *Dinosaur Planet*.

## Her part in the story

| Step | Where | Source |
| --- | --- | --- |
| [Fox](Fox-McCloud.md) and [Tricky](Tricky.md) find her locked up. She is the tribe's queen "and also its GateKeeper"; General Scales used her powers to open the way to the fortress | Cape Claw | Message 0x4B, task 0x142 |
| She returns to the fortress and is caught again. [General Scales](General-Scales.md) questions her about Fox, who gives himself up | Fortress | Message 0x10 |
| She is locked in her own royal chamber "as an example to the rest of the tribe" | Fortress | Message 0x11, task 0x149 |
| She asks Fox to call back her four children, who are hiding | Fortress | Message 0x15, task 0x14A |
| As a reward she tells him that the SpellStone is inside the treasure rooms | Fortress | Message 0x13 |
| She thanks him once the stone is won back | Fortress | Message 0x16 |

She and Tricky do not get on: "He is an EarthWalker, I am a CloudRunner. Our tribes do not see eye to eye." He stays in ThornTail Hollow.

## In this build

| Object | Name | Type | DLL | Model | Placed |
| --- | --- | --- | --- | --- | --- |
| 143 | `KytesMum` | 0x0BC | 0x2AE | 9 | one in map 0x0C "CloudRunner Fortress" |
| 144 | `AnimKytesMum` | 0x5E4 | 0x0C9 | 9 | no, for cutscenes |
| 513 | `CCqueen` | 0x086 | 0x1AF | 453 | one in map 0x1D "Cape Claw" |

- Model 9 is also the only model of `AnimKyte`. The mother and the daughter are the same model at different sizes. (Proven)
- `KytesMum` can start sequence 0x462. The speech stream with that number is `CRF/cf08h_qu`, and `qu` is also the mark on lines of the Queen EarthWalker in `streams/TTH`. So `KytesMum` is the queen of the text. (Probable, close to certain)
- `CCqueen` sets game bit 0x1C2 when the player comes near, after bit 0x0A3 is set. When bit 0x1C3 is set she disappears. (Proven, code at the start of DLL 0x1AF)

## Cutscenes

| Sequence | Actors | Started by |
| --- | --- | --- |
| 0x17C | `AnimKytesMum`, the landed Arwing. Stream `CRF/landing`, 29 seconds | `CFLandingPad_se`, map 0x0C |
| 0x041 | `AnimKytesMum`, `generalscales`, five SharpClaw, a robot | `CFseqobject`, map 0x0C |
| 0x477 | `AnimKytesMum`, `AnimCFGuardian`, four babies, six [CloudRunners](CloudRunner.md) | `CFseqobject`, map 0x0C |

The last one looks like the end of the level, with the whole tribe present. (Actors: Proven; meaning: Probable)

## An older version of the interrogation

Nine speech files in a row, `cf03a_gn` to `cf03i_gn`, do not fit message 0x10. They are the scene of the [E3 2001 version](E3-2001-version.md): all nine are heard in a recording from that show, in this order. (Proven, by comparing the sound) Their text is in `GAMETEXT.bin`, the script of that time, which is
still on the disc:

| File | Seconds | Line in `GAMETEXT.bin` |
| --- | --- | --- |
| `cf03a_gn` | 7.2 | "You dare to bring the Fox here?" "It is something you will live to regret my Queen!" |
| `cf03b_qu` | 4.2 | "My tribe will never join you Scales..." |
| `cf03c_qu` | 2.4 | "...you're just a fool." |
| `cf03d_kt` | 1.8 | "She's the Queen?" |
| `cf03e_gn` | 8.4 | "I assure you Queen, now I have all of the SpellStones, ..." |
| `cf03f_qu` | 1.8 | "Aaaaah!" |
| `cf03g_gn` | 2.4 | "For the last time, surrender your Fortress!" |
| `cf03h_qu` | 1.2 | "Never." |
| `cf03i_gn` | 6.0 | "Enough. Show the Queen how we deal with traitor's. ..." |

`qu` is the queen and `gn` is General Scales; `kt` is discussed in [Kyte](Kyte.md). Which line belongs to which file follows from order, speaker and length. (Probable) The files are in the stream list, but whether anything plays them was not checked.

At the show the scene began when Fox reached a gap in the wall. The trigger in that gap is still in the map and would still start the scene, but it is switched off; the kiosk build starts the scene at the beginning of the courtyard. (Trigger: Proven; that it is the one of 2001: Probable)

## Dinosaur Planet

She dies there. The task list of the December 2000 ROM has "GENERAL SCALES KILLS KYTE'S MOTHER", and a later line there tells Kyte how proud her mother would have been. The [storyboards](Storyboards.md) of March 1999 draw that scene. The line "She's dead... she's... dead!" is still in `GAMETEXT.bin` on the disc, right after the milder
"Take her away!": the file was changed from one story to the other and not cleaned up. (Text: Proven; reason: Probable)

`KytesMum` is in the ROM too; `AnimKytesMum` and `CCqueen` are not. (Proven)

## Sources

- Disc: `OBJECTS.bin`, `OBJSEQ.bin`, `OBJSEQ.tab`, `MAPS.bin`, `gametext`, `GAMETEXT.bin`, `audio/data/Streams.bin`; code of `main.dol`
- Object names and text of the *Dinosaur Planet* ROM of December 2000

Categories: Characters
