# Staff

| Staff | |
| --- | --- |
| Role | Weapon and tool of the player |
| Objects | `staff` (15), `staffAnim` (17), `staffEnd` (18), `SH_staff` (670) |
| Type | 0x69 |
| DLLs | 0x0E4 (weapon), 0x122 (things it works on), 0x1DD (lying in the Hollow) |
| Model | 120; `staffEnd` uses 121 to 125 |
| Source file | `staffaction.c` (debug executable) |

The **staff** belongs to [Krystal](Krystal.md) and is found by [Fox McCloud](Fox-McCloud.md): "KRYSTAL'S STAFF", "Weapon of magical power." (message 0x2814). He fights with it, and with upgrades it shoots fire, freezes, shakes the ground and lifts him onto ledges.

## Finding it

Krystal loses it in the storm at the start of the game ("My staff!", 0x4E89). `SH_staff` is placed once, in map 0x07 [ThornTail Hollow](ThornTail-Hollow.md). Picking it up sets game bit 0x18B, and the object does not appear again. (Proven) A recorded message from Krystal follows (0x529F). The task text is "Discovered Krystal's staff." (0xFE).

Another set of texts, in CloudRunner Fortress, calls it "FOX'S STAFF" and "Ultimate in weapon technology." (0x277C).

## Upgrades

Names from the texts of the magic caves and of the menu:

| Upgrade | Message | Use |
| --- | --- | --- |
| Fire Blaster | 0x24D | "your first Staff Upgrade" |
| Rocket Boost | 0x342 | Lifts Fox from a boost pad |
| Portal Device | 0x343 | Opens magical doorways (0x3B7) |
| Ice Blast | 0x344 | |
| Ground Quake | 0x3E5 | Breaks switches, knocks enemies over (0x3C2) |
| Super Ground Quake | 0x3AB | Only a name in the list of the menu |
| Staff Hit Booster | 0x4A0 | More damage. Sold in the shop, `SPStaffHitBoost` (959) |

The caves are map 0x36, with six `MCUpgrade` objects and nine `MCStaffEffect` (1191, DLL 0x307). The upgrades use staff energy, which comes from gems (0x248) and from [Magic Plants](Magic-Plant.md) (0x98).

## What it works on

DLL 0x122 runs everything that the staff is pushed into. (Proven)

| Object | Number | Placed | Model |
| --- | --- | --- | --- |
| `StaffBoostPad` | 1459 | 30 | 128 |
| `StaffBoulderLif` | 1460 | 18 | 129 |
| `StaffBoulderLif` | 1461 | 8 | 130 |
| `StaffBoulderFli` | 1462 | 2 | 131 |
| `StaffLeverOneWa` | 1463 | 45 | 132 |
| `StaffLeverTwoWa` | 1464 | 14 | 133 |
| `LINKStaffLeverO` | 480 | 1 | 1244 |

Object names are cut to 15 characters: one-way and two-way levers, and boulders to lift or flip. (The last two words are Probable)

## The sword next to it

Object 14 is a `sword`, run by the same DLL 0x0E4 as the staff. The *Dinosaur Planet* ROM of December 2000 has both as well (objects 7 and 8). There [Sabre](Sabre.md) was the second hero. In this build `sword` uses model 1139, which control objects without a shape of their own also use. (Proven) Nothing was seen that gives Fox a sword.

## Compared with *Dinosaur Planet*

The ROM has the staff, but none of the names `StaffBoostPad`, `StaffBoulder...` or `StaffLever...`, and no `MCUpgrade`. It has other lever objects instead, such as `DIMLever` and `CCLever`. Levers worked by the staff belong to the later version of the game. (Probable)

## Not in any map

- `staff` and `staffAnim` are not placed, which is normal: code and cutscenes create them.
- `StaffAction` (1458) is a member of DLL 0x122 that no map uses.

## Sources

- Disc: `OBJECTS.bin`, `OBJINDEX.bin`, `MAPS.bin`, `gametext`, code of DLLs 0x0E4, 0x122 and 0x1DD in `main.dol`, strings of `default.dol`
- Object names in the *Dinosaur Planet* ROM of December 2000

Categories: Items
