# Kyte

| Kyte | |
| --- | --- |
| Role | Krystal's companion in *Dinosaur Planet*; only leftovers in this build |
| Cutscene object | `AnimKyte` (10), type 0x25A, DLL 0x0C9, model 9 |
| Cage objects | `SB_KyteCage` (760), `SB_CageKyte` (764) |
| Source file | `cagekyte.c` (debug executable) |

**Kyte** is a young [CloudRunner](CloudRunner.md), a flying dinosaur. In *Dinosaur Planet* she was the sidekick of [Krystal](Krystal.md), as [Tricky](Tricky.md) was the sidekick of [Sabre](Sabre.md) [1]. The *Dinosaur Planet* ROM calls her "Princess Kyte": her mother is the [Queen CloudRunner](Queen-CloudRunner.md).

No `gametext` file of the kiosk build has her name, in any language, at least not in Latin letters. (Proven) Her objects and cutscenes were left in.

## The cage on the galleon

| Object | Name | Type | DLL | Model | Placed |
| --- | --- | --- | --- | --- | --- |
| 760 | `SB_KyteCage` | 0x120 | 0x21C | 166 | one in map 0x50 "galleonship" |
| 764 | `SB_CageKyte` | 0x121 | 0x21E | 10 | one in map 0x50 "galleonship" |

Map 0x50 is a movable piece: the deck of General Scales' ship in map 0x00 "Ship Battle", where the player is Krystal.

- `SB_KyteCage` looks for the object of type 0x121 and holds on to it. (Proven)
- It has four cutscenes. Number 3 starts by itself once, and game bit 0x92A remembers that. After that it starts number 1 when the player talks to it, and number 2 every further time. (Order: Proven, code at 0x801DADA8; that the button is A: Probable)
- Cutscenes 1 and 2 of the cage are the sequences 0x0EC and 0x4CB. Both numbers belong to the same speech stream in the list, `GB/Bird`, 4.8 seconds. (Proven)
- `SB_CageKyte` makes a sound at random intervals while the player is near. (Proven, code at 0x801DB140)

The text of the galleon does not tell who sits in the cage. Message 0x47C, "By pressing A you were able to talk to me.", seems to be the prisoner speaking. In the ROM the same prisoner asks Krystal to "Find the wizard and get me out of here."

Model 10 is shared with `CFCloudBaby` (230), the queen's young in [CloudRunner Fortress](CloudRunner-Fortress.md). (Proven)

## Cutscenes with AnimKyte

`AnimKyte` is an actor in 16 sequences of `OBJSEQ.bin`. An object must have a sequence in its own list to start it.

| Sequences | Who lists them | State |
| --- | --- | --- |
| 0x00F, 0x016, 0x02E, 0x02F, 0x039, 0x03C, 0x067, 0x068, 0x06A, 0x167, 0x2AD | no object | No reference found |
| 0x43B, 0x43C, 0x43D, 0x43F | `KP_sequences`, with `KP_AnimKrazoa` | The object is in no map |
| 0x29E | `RD_seqobj` | One in map 0x05 "Rolling Demo - Just In Case" is set to it |

Whether code starts one of the eleven by number was not checked. All but 0x039 also name type 0x1F, which is Krystal's player object.

## Voice

Five speech files in `streams/CRF` end in `_kt`: `cf01b_kt`, `cf03d_kt`, `cf04c_kt`, `cf04e_kt` and `cf04f_kt`. All five are in the stream list. The endings mark the speaker, and here `kt` is probably Kyte: `cf03d_kt` stands where the older text of the queen's scene has an onlooker's short line, "We've got to help her!" in the ROM and "She's the Queen?" in `GAMETEXT.bin` on the disc. (Order: Proven; name: Probable; not listened to)

Message 9, "This is CloudRunner Fortress. I'll fly ahead and check if it's safe.", fits her as well, and `cf01b_kt` is the first of the five. [Tricky](Tricky.md) is an EarthWalker and has no wings. (Probable)

## In the older data

- `GAMETEXT.bin`, the Nintendo 64 text on the disc, names her in four lines, among them "I think you'll make a wonderful queen Kyte," and "Close your eyes Kyte." The kiosk build loads this file but takes its text from `gametext`.
- The [debug executable](Debug-executable.md) prints "KYTE TRAPPED" and "KYTE ESCAPPED", and two of its trigger messages about her flight end with "please remove". `main.dol` does not contain her name. (Proven)
- The [storyboards](Storyboards.md) of March 1999 show her in most scenes.

## Dinosaur Planet

The ROM of December 2000 has more of her:

| There | Here |
| --- | --- |
| Object `Kyte`, with messages such as "Performing Kyte action" and "cleaning Up Kyte" | Gone |
| Objects `kyteFireFlys`, `CFKyteGoldPerch`, `KyteCurveCreate`, `FindKyteObject` | Gone |
| Tasks "FOUND PRINCESS KYTE", "RESCUED PRINCESS KYTE" | Not in the task texts |
| "KYTE'S FLAME COMMAND WILL GET YOU OUT" | "Use Flame" is a command for Tricky |

## Sources

1. Interview with Phil Tossell of Rare, [Time Extension](https://www.timeextension.com/features/the-making-of-star-fox-adventures-nintendo-was-really-trusting-of-our-ability-to-make-a-great-game)
2. Disc: `OBJECTS.bin`, `OBJSEQ.bin`, `OBJSEQ.tab`, `MAPS.bin`, `gametext`, `GAMETEXT.bin`, `audio/data/Streams.bin`; code of `main.dol`; strings of `default.dol`
3. Object names, strings and text of the *Dinosaur Planet* ROM of December 2000

Categories: Characters, Dinosaur Planet leftovers
