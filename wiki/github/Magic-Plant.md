# Magic Plant

| Magic Plant | |
| --- | --- |
| Role | Source of energy for the [staff](Staff.md) |
| Object | `MagicPlant` (1296), type 0x2C0 |
| DLL | 0x105 |
| Models | 689 and 690 |
| Placed | 139, in 23 maps |

The **Magic Plant** is a thin stalk with a bud on top. When it is struck, it bursts and throws out a gem that fills the staff. A ThornTail explains it in message 0x98: "chop them down and collect the energy that they drop. And don't worry they'll soon grow back."

## How it works

The plant grows, is ripe, hums when the player is near, bursts when hit, fades, and grows again. The time it needs is stored with each plant. A freezing hit does not break it, it only stops it for a while. (Proven)

Two bits in the placement choose the gem:

| Gem | Object | Energy | Plants that give it |
| --- | --- | --- | --- |
| Small | `MagicDustSmall`, type 0x2C4 | 10 | 28 |
| Middle | `MagicDustMid`, type 0x2CD | 20 | 63 |
| Large | `MagicDustLarge`, type 0x2CE | 50 | 40 |
| Huge | `MagicDustHuge`, type 0x2CF | 100 | 8 |

Gems also lie in the maps by themselves: 15 small, 51 middle, 15 large, 4 huge. All are run by DLL 0x106. On the first one the game says "You picked up a STAFF ENERGY GEM!" (message 0x248).

## Where it grows

| Map | Plants |
| --- | --- |
| 0x12 [Moon Mountain Pass](Moon-Mountain-Pass.md) | 19 |
| 0x0A [SnowHorn Wastes](SnowHorn-Wastes.md) | 14 |
| 0x0D [Walled City](Walled-City.md), 0x0E [LightFoot Village](LightFoot-Village.md) | 11 each |
| 0x1B [DarkIce Mines](Dark-Ice-Mines.md), bottom | 9 |
| 0x0B [Krazoa Palace](Krazoa-Palace.md), 0x13 DarkIce Mines, top | 8 each |
| 0x07 [ThornTail Hollow](ThornTail-Hollow.md) | 7 |
| 15 other maps | 1 to 6 each |

Three of them grow in the [ThornTail Store](ThornTail-Store.md). Seven are in maps marked "ZNot Used": four in the old Krazoa Palace (0x03), three in Ice Mountain 3 (0x19).

## Magic or staff energy

In *Dinosaur Planet* the gems were magic for spells. Here the spells are upgrades of the staff, and the new text says "staff energy". The files kept the old word (Proven):

- The objects are still `MagicPlant` and `MagicDust`.
- The help text of the plant is "Grows magic energy." (0x2769).
- `GAMETEXT.bin`, which is not used, calls it a "MAGIC CRYSTAL PLANT" and already has the player chop it "with your staff". It also still sells a "MAGIC HOLDER!" for more gems.

The ROM places 120 of these plants.

## Sources

- Disc: `OBJECTS.bin`, `MAPS.bin`, `gametext`, `GAMETEXT.bin`; code of DLLs 0x105 and 0x106 and the table at 0x803C5750 in `main.dol`
- Objects and maps in the *Dinosaur Planet* ROM of December 2000

Categories: Items
