# Storyboards

| Storyboards | |
| --- | --- |
| Role | 92 drawn sheets for the cutscenes of CloudRunner Fortress |
| Files | `STORYBOARD.bin`, `STORYBOARD.tab`, `STORYBOARD.ind` |
| Date | 22 March 1999, in the file listing `out` |
| Format | 320 x 240, 8 levels of grey |
| Used by the game | No; the trigger command for storyboards is switched off |

The **storyboards** are scans of 92 hand-drawn sheets from the time when the game was *Dinosaur Planet* for the Nintendo 64. They tell the story of [CloudRunner Fortress](CloudRunner-Fortress.md) with [Krystal](Krystal.md), [Kyte](Kyte.md) and [General Scales](General-Scales.md), long
before Fox McCloud came into it. Kev Bayliss, formerly of Rare, remembers "big plans for making a lot of cinematic cutscenes and plenty of dialogue" for that game [1].

## The sheets

Each sheet has a drawing and, nearly always on its right, a column filled in by hand: "Action", "Dialogue" and often "Camera". A scene number stands at the top. Arrows show movements, and a smaller frame inside the picture shows where the camera moves in. Some sheets are finished in black and grey, others are
quick pencil sketches. Handwriting that runs off the scan is lost.

| Scene | Sheets in the file | Count |
| --- | --- | --- |
| 1 | 0 to 3, 26 to 39 | 18 |
| 3 | 40 | 1 |
| 4 | 4 to 25 | 22 |
| 5 | 41 to 43 | 3 |
| 8 | 44 to 48 | 5 |
| 11 | 49 to 54 | 6 |
| 12 | 55 to 63 | 9 |
| 13 | 64 to 70 | 7 |
| 14 | 71 to 83 | 13 |
| 15 | 84 | 1 |
| 16 | 85, 86 | 2 |
| 18 | 87 to 91 | 5 |

Sheets are counted from 0. Sheets 45, 56, 66 and 76 have no readable number; they are placed by their neighbours. Scenes 2, 6, 7, 9, 10 and 17 are missing. Later sheets speak of events that no sheet shows, such as Krystal helping a prisoner to escape, so the missing numbers may have been
played by the player instead of drawn. (Probable)

## The story

**Scene 1, the canyon.** Krystal and Kyte walk through a deep canyon when a CloudRunner flies towards them. A spaceship follows and fires lasers. He dodges a few times, is hit and spirals down in front of them; the ship turns round and leaves. Lying on the ground, he is glad that the
princess is safe and tells them that General Scales has come to the fortress with his army, and with something else. Kyte's mother needs her. Kyte flies ahead, and Krystal runs after her.

**Scene 3, a passage.** Krystal sees something move at the far end of a tunnel: "Something strange is going on Kyte."

**Scene 4, the courtyard.** From behind a fallen arch the two watch Scales and a SharpClaw stand over the wounded [Queen CloudRunner](Queen-CloudRunner.md). He wants to know where the SpellStone is kept. She calls him a coward and says that he will never get it. Then she
is beaten, and asked again; "You will never know." is her answer. Kyte cannot hold back and flies to her mother. With her last words the queen tells Krystal that her time has come and that she must "revive the Krazoa", and adds "remember the Krazoa". "She's dead!" cries Kyte. SharpClaw catch her in a net, a hovering robot stuns Krystal, and Scales has both taken away.

**Scene 5, the cell.** Krystal wakes up on a bench behind bars, rubs her head and sits up.

**Scene 8, the Guardian.** Krystal has come back for another prisoner, a dinosaur with horns and a row of spikes along his back. Why did he not free himself? He had to know that she could be trusted. She asks whether he is the Guardian of the SpellStone. All in good time, he says; it is cold here, and he is blind.

**Scene 11, the royal chamber.** Kyte lies in a pool of light. She explains who the other CloudRunner was: her uncle, thrown out of the tribe long ago because he wanted the fortress for himself, and now a helper of Scales. Krystal has just freed him from his cell. Kyte's brothers were
hidden when the attack began and must be found, and the SharpClaw have blasted their way into the treasure rooms.

**Scene 12, through the grate.** The camera moves through a floor grate into the dark room below. A SharpClaw salutes and reports that the treasure rooms are open. Scales has the treasure taken out. The uncle hopes to keep it and to rule the fortress; once he has helped them to the SpellStone, "we'll kill him". They leave laughing. A bundle of
dynamite stays behind, and Kyte thinks that it will be useful.

**Scene 13, the uncle.** Scales and the "evil uncle" step out of a tunnel. The uncle greets Kyte sweetly, and says that the death of her mother was an accident. For more than 200 years he has waited to take control. When he hesitates, Scales seizes him by the throat with his hook, flings him down
and tells him to take what is his.

**Scene 14, the dynamite.** Krystal stands over the uncle with her staff. "Go on Krystal you can do it", Scales mocks, it would save him the trouble. She steps back. Scales sneers that he never meant to keep his promise. The uncle tells Kyte that he is sorry, takes the dynamite from her claws and sends them away. "Scales!!! I'm coming
for you!!!" Scales runs, the uncle flies after him into the tunnel, and it explodes.

**Scenes 15 and 16, the test.** Kyte tells the player that everything is collected. Krystal lays the things before the Guardian. She has proven herself, but one last test remains: the trap rooms, where the SpellStone is.

**Scene 18, Scales returns.** He is alive, unlike her "favourite uncle", and his SharpClaw have caught the Guardian. "I couldn't stop them", says the Guardian. Without him Krystal cannot activate the stone. Scales has him led into a tunnel, and the camera follows them into the dark.

## How the characters look

- Krystal has pointed ears, a bushy tail and dark hair that covers her head like a cap. She wears a dress with short sleeves and a dark front, and carries a long staff.
- Scales stands a good deal taller than his SharpClaw. He has a horned helmet, wide shoulder plates, a large belt buckle and a claw with two long prongs in place of one hand.
- The CloudRunners are pterosaurs with a pointed crest on the head and a long tail.

## What became of it

| Storyboard | Later |
| --- | --- |
| Scales calls for the SpellStone, the queen calls him a coward and a fool, and dies | Nearly the same scene in the ROM of December 2000. In the kiosk text she survives (message 0x10) |
| "General Scales doesn't have technology like this" | "Scales doesn't have technology like this." in the ROM and in `GAMETEXT.bin` on the disc |
| The robot | `GCRobotPatrol` (47), 13 in map 0x0C; `AnimRobotPatrol` in the cutscene with the queen |
| The Guardian, tested, freed from the dungeon, needed to activate the stone | `CFGuardian` (181), in the fortress and in the dungeon. In the ROM a "Bonehead" is freed and activates the SpellStone. In the kiosk text the engineer Gradabug has a similar place |
| The uncle in a cell | `CFPrisonUncle` (176), still in map 0x10 "CloudRunner - Dungeon", with the CloudRunner model 12 |
| Kyte's hidden brothers | "my mother hid my five brothers" in the ROM; four children in the kiosk text (message 0x15) |
| Treasure rooms and trap rooms | Maps 0x0F and 0x11, both marked "ZNot Used" here |

(Objects and texts: Proven; that they go back to these drawings: Probable)

No text of the kiosk build mentions an uncle, dynamite or a blind Guardian. (Proven for the English text)

## The files

- `STORYBOARD.tab` has the 92 offsets and the end of the data, `STORYBOARD.ind` counts up from 0.
- Every picture is a packed block with its size in front. Unpacked it is width, height and 3 bits for each pixel.
- Neither executable contains the file name. (Proven)

The game once had a command to show them. In the [debug executable](Debug-executable.md), action 14 of the trigger objects (`newtrigger.c`) only prints "Storyboard disabled, please remove trigger"; the *Dinosaur Planet* ROM has the same message. The advice was followed: none of the triggers placed in
the kiosk maps uses action 14. The debug executable also has "STORYBOARD" among the names it prints for the events of a cutscene. (Message, action number and maps: Proven; that the command showed these sheets in place of unfinished cutscenes: Probable)

The disassembly has a tool that writes the sheets from your own copy of the disc: `python3 tools/unused.py storyboard OUT_FOLDER`. See [Unused content](Unused-content.md).

## Sources

1. Article by Kev Bayliss, formerly of Rare, 23 February 2021, [Video Games Chronicle](https://www.videogameschronicle.com/features/opinion/dinosaur-planet-leak/)
2. Disc: `STORYBOARD.bin`, `STORYBOARD.tab`, `STORYBOARD.ind`, `out`, `OBJECTS.bin`, `MAPS.bin`, `gametext`, `GAMETEXT.bin`
3. Text of the *Dinosaur Planet* ROM of December 2000

Categories: Unused content, Dinosaur Planet leftovers
