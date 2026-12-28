# Maps of the old game world

The texture banks `frontend/TEX0` and `swapcircle/TEX0` of the disc hold 133 small yellow maps in a row, numbers 884 to 1016. They show the places of *Dinosaur Planet*. Confidence is one of **Proven**, **Probable** and **Unknown**, as in [unused_content.md](unused_content.md).

## How the places were found

- The Nintendo 64 ROM of *Dinosaur Planet* has the same pictures as its textures 912 to 1044, in the same order: 132 of the 133 agree but for rounding of the colours (**Proven**).
- Its module 59, `minimap`, holds a table: a box in the world for each piece of a map, a game bit that must be set, and the number of the picture. So the table names the places (**Proven**).
- `default.dol`, the older program on this disc, still holds 146 of the 188 boxes of that table, with 20 instead of 18 bytes each. But its list of maps has two entries only: 12, CloudRunner Fortress, and 7, SwapStone Hollow. Both were [levels of E3 2001](e3_2001.md) (**Proven**; that the list was made short for the show is Probable).
- `main.dol` does not hold these boxes; its own map function reads other tables.

## The pictures

Names and numbers of the maps are those of the Nintendo 64 game.

| Pictures | Place |
|---|---|
| 884-889 | Volcano Force Point (4) |
| 890-896 | DarkIce Mines Level 1 (19), DarkIce Mines - Caves (46) |
| 897 | BOSS Galdon DIM3 (28) |
| 898-903 | DarkIce Mines Level 2 (27) |
| 904-906, 908 | Northern Wastes (10) |
| 907 | Northern Wastes (10), NewIceMt3 (25) |
| 909-913 | CloudRunner Fortress (12), CloudRunner - Dungeon (16), CloudRunner - Treasure (15) |
| 914-916 | SwapStone Circle (14) |
| 917-920 | SwapStone Hollow (7) |
| 921-922 | SwapStone Hollow 2 (8) |
| 923-928 | Discovery Falls (6) |
| 929-930 | CloudRunner - Race (43) |
| 931-935 | Dragon Rock - Top (2) |
| 936-938 | Dragon Rock - Bottom (52) |
| 939-942 | Golden Plains (9) |
| 943-950 | BlackWater Canyon (38) |
| 951-957 | Krazoa Palace (3) |
| 958-963 | Willow Grove (37) |
| 964 | Desert Force Point Top (50) |
| 965-966 | Desert Force Point Bottom (21) |
| 967-977 | Walled City (13) |
| 978-988 | CapeClaw (29) |
| 989-997 | NewIceMt1 (23) |
| 998-1006 | Warlock Mountain (11) |
| 1007-1010 | Diamond Bay (35) |
| 1011-1014 | Moon Mountain Pass (18) |
| 1015-1016 | in no entry of the table |

**One picture is newer than the ROM.** Number 890, in DarkIce Mines, is 96 x 176 on this disc and 48 x 80 in the ROM of 1 December 2000. So this map was still worked on afterwards.

## The display that went with them

The same bank has the parts of an older status display:

| Pictures | What they are |
|---|---|
| 527 | Painted head of Fox on a patterned card. 528 is a card of the same kind with a dinosaur, 526 one with a green, long-nosed head |
| 540 to 544 | A star with six points, from dark to bright |
| 513, 514 | A thin bar with a knob, dark and bright |

A B-roll film of 2001 shows exactly this display: the head, three stars and the bar in a fight, and the yellow maps while walking. In ThornTail Hollow the map is number 918, in CloudRunner Fortress number 913 (**Proven** by their shapes). In a snowy place it is probably 906, a piece of Northern Wastes, the later SnowHorn Wastes: size and outline agree, but the film is blurred (**Probable**).

The tier `early2001` of [the rebuild tool](reconstruction.md) puts this display back.
