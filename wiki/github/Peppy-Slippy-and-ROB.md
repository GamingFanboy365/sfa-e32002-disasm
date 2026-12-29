# Peppy, Slippy and ROB

| Peppy, Slippy and ROB | |
| --- | --- |
| Role | Crew of the Great Fox, Fox's helpers by radio |
| Communicator heads | `commPeppyHead` (555), `commSlippyHead` (556), `commRobHead` (553), `commPepperHead` (554) |
| On the menu screen | `FrontPeppy` (968), `FrontSlippy` (969), `FrontRob` (970) |
| In the Great Fox | `Animpeppy` (580), `Animrob` (585) |
| Name in the text | The robot is always "Rob" |

**Peppy**, **Slippy** and **ROB** stay on the Great Fox while [Fox](Fox-McCloud.md) is on Dinosaur Planet. The player reaches them, and their client General Pepper, through the communicator. A visitor to E3 2002 already heard Slippy speak: his "annoying voice is admittedly well acted" [1].

## The communicator

Pepper introduces it in message 0x501A: choose a speaker and press A, "Each team member will give you different information." The six entries of the menu are the objects of a table at 0x8030AC50 in `main.dol`, in the same order as the words of message 0x2B1. (Proven)

| Entry | Object | Speaker | Typical message |
| --- | --- | --- | --- |
| "Rob" | `commRobHead`, type 0x6A8 | ROB | "Location confirmed. Transporting supplies." (0x2DB) |
| "Status" | `commPepperHead`, type 0x6A9 | General Pepper | "I'll display your current mission status." (0x2D0) |
| "World Map" | `commPeppyHead`, type 0x6AA | Peppy | "I'll display the World Map." (0x018) |
| "Advice" | `commSlippyHead`, type 0x6AB | Slippy | "Got yourself stuck again?" (0x2C2) |
| "Quit" | `commQuitObj`, type 0x752 | | |
| "Save" | `commMemoryCard`, type 0x6AC | | |

- **Slippy** sells his advice: "Are you going to pay for this clue Fox?" (0x2C5). He also works on a translator for the dinosaurs' language, and translates by himself until it is ready (0x501A, 0x501C).
- **Peppy** has studied the records of the planet, explains the Force Points (0x03F), and gives the briefings for CloudRunner Fortress and the Walled City (0x2A9, 0x2AA).
- **ROB** sends supplies down. His Fuel Cells got lost on the way, which is why they lie about everywhere: "Rob had a few problems getting them down" (0x480).
- **General Pepper** gives the mission and pays for it (0x092).

### A call without words

In the prison of [CloudRunner Fortress](CloudRunner-Fortress.md) Slippy appears for 16 seconds after Fox has blown a hole into the ceiling of a side room. His mouth moves, but nothing is heard or written. (Proven) The [2001 script](Text-files.md) has a text that fits: "Sorry Fox, lost you there for a second. I'm sending you down a new piece of equipment. The hologram Projector will temporarily make you look like one of those sharpclaw guys." (Text: Proven; that it belongs to this scene: Probable)

## Objects

| Object | Name | Type | DLL | Model | Placed |
| --- | --- | --- | --- | --- | --- |
| 553 | `commRobHead` | 0x6A8 | 0x0C9 | 441 | no, made by the menu |
| 554 | `commPepperHead` | 0x6A9 | 0x0C9 | 440 | no, made by the menu and cutscenes |
| 555 | `commPeppyHead` | 0x6AA | 0x0C9 | 442 | no, made by the menu and cutscenes |
| 556 | `commSlippyHead` | 0x6AB | 0x0C9 | 443 | no, made by the menu and cutscenes |
| 968 | `FrontPeppy` | 0x77E | 0x30D | 448 | one in map 0x3F "Game Front" |
| 969 | `FrontSlippy` | 0x77F | 0x30D | 449 | one in map 0x3F "Game Front" |
| 970 | `FrontRob` | 0x780 | 0x30D | 450 | one in map 0x3F "Game Front" |
| 580 | `Animpeppy` | 0x71D | 0x0C9 | 432 | no, for cutscenes |
| 585 | `Animrob` | 0x720 | 0x0C9 | 434 | no, for cutscenes |
| 581 | `GF_PepperHead` | 0x80B | 0x0C9 | 440 | no, for cutscenes |

There is no `Animslippy`. `GF_LevelControl` (583, type 0x71E, model 433) has the type number after `Animpeppy` and a model number between his and ROB's, stands in the cutscenes where Slippy speaks, and is the only object of that model, so it is probably Slippy himself. (Numbers: Proven; that it is Slippy: Probable)

The crew has two cutscenes in map 0x41 "Great Fox", both started by `GF_sequences`:

| Sequence | Content | Extra actors |
| --- | --- | --- |
| 0x4C3 | The opening, message 0x092: Peppy complains about Slippy's music while ROB is repaired, then Pepper calls. Stream `GF/intro`, 108 seconds | `Animspanner`, `GF_PepperHead` |
| 0x4EA | The ending, message 0x00E: Andross is beaten, and Falco joins the team again | `AnimFalco`, `AnimKrystal` |

## Voices

The ends of the file names in `streams` mark the speaker. (Probable for the meaning, since they fit the text sets) All marks are in [Voices](Voices.md).

| Mark | Speaker | Listed files in `streams/COMM` |
| --- | --- | --- |
| `_sl` | Slippy | 19 |
| `_pe` | Peppy | 14 |
| `_gp` | General Pepper | 13 |
| `_rb` | ROB | 2 |

Each of the 48 files is there twice; the copies without `cm` in the name are not in the stream list.

The same marks show what the hero was called when the lines were recorded or named: Fox's own lines end in `_sa`. In the ten files of the last talk with [General Scales](General-Scales.md), `wc05a_sa`, `wc05c_sa` and `wc05h_sa` are Fox's turns. `sa` is most likely [Sabre](Sabre.md). (Order: Proven; meaning: Probable)

## In the debug executable

`default.dol` has a menu of demo levels, each with a briefing by one of the four. ROB's begins "Greetings, Fox McCloud." and ends "I compute a successful outcome." None of these lines is in `main.dol`. See [Debug executable](Debug-executable.md).

## Dinosaur Planet

None of the objects above has a name that is in the ROM of December 2000. (Proven) General Pepper is there in one line of text, spoken by the King EarthWalker.

## Sources

1. E3 2002 impressions, 23 May 2002, [Nintendo World Report](https://nintendoworldreport.com/hands-on-preview/2863)
2. Disc: `OBJECTS.bin`, `OBJSEQ.bin`, `MAPS.bin`, `gametext`, `audio/data/Streams.bin`; code and tables of `main.dol`; strings of `default.dol`
3. Object names and text of the *Dinosaur Planet* ROM of December 2000

Categories: Characters
