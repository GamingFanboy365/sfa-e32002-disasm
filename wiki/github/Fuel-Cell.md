# Fuel Cell

| Fuel Cell | |
| --- | --- |
| Role | Opens the flights of the [Arwing](Arwing.md) |
| Object | `fuelCell` (1317), type 0x176 |
| DLL | 0x129 |
| Model | 238, a blue ball |
| Counter | game bit 0x3F5 |

**Fuel Cells** pay for the flights from planet to planet. "Rob had a few problems getting them down to the surface", says message 0x480, so they lie scattered around. In this build there are not enough of them for all four flights.

## Where they are

| Map | Cells |
| --- | --- |
| 0x07 [ThornTail Hollow](ThornTail-Hollow.md) | 16 |
| 0x0A [SnowHorn Wastes](SnowHorn-Wastes.md) | 9 |
| 0x17 [Ice Mountain](Ice-Mountain.md) | 3 |

That makes 28. Each has a game bit that remembers it was taken. One cell in SnowHorn Wastes and one in Ice Mountain have the same bit, 0x465, so whoever takes one loses the other. Only 27 can be collected. (Proven) Two cells in SnowHorn Wastes appear only after bit 0xD18 is set.

## What a flight costs

The table is at 0x80309EF0 in `main.dol`. The cells are taken away when the player pays. (Proven)

| Flight | Cells | All together |
| --- | --- | --- |
| [DarkIce Mines](Dark-Ice-Mines.md) | 10 | 10 |
| [CloudRunner Fortress](CloudRunner-Fortress.md) | 15 | 25 |
| [Walled City](Walled-City.md) | 20 | 45 |
| [Dragon Rock](Dragon-Rock.md) | 30 | 75 |

With 27 cells the first two flights can be paid and two cells are left. No code or cutscene was found that creates more of them, and nothing else writes the counter. (No reference found) So on this disc the third and fourth flight cannot be reached with cells. The flight levels themselves are there, see [Arwing levels](Arwing-levels.md).

## Text

- "Use Fuel Cells" (0x426) and "You have enough Fuel Cells to reach" (0x443), followed by the name of the place.
- "No fuel cells found." and "Scanning..." (0x459) belong to a search device.
- The task list explains the scattered cells in messages 0x118 and 0x119: "Rob has dropped supplies".

## Not the same

The [CloudRunner Fortress](CloudRunner-Fortress.md) has fuel tanks (`CRFuelTank`, object 277) and fuel barrels. They are other objects with other code.

The object list and texts of the *Dinosaur Planet* ROM have no fuel cell: that game had no Arwing to fly. (No reference found)

## Sources

- Disc: `OBJECTS.bin`, `MAPS.bin`, `gametext`; code of DLL 0x129 and the menu at 0x80125EA4 in `main.dol`
- Object names in the *Dinosaur Planet* ROM of December 2000

Categories: Items
