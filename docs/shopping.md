# Shopping list

[hardware/shopping_list.csv](../hardware/shopping_list.csv) holds everything for one robot in one table. GitHub shows it with a search field. It opens in any spreadsheet program.

| Group | Lines | What |
|---|---|---|
| A | 161 | electronic parts, with maker number and LCSC number |
| B | 19 | bare circuit boards, order files in `hardware/electronics/fab` |
| C | 17 | wire, by the metre, 20 % spare |
| D | 26 | plugs, contacts, lugs, splices, fuses |
| E | 84 | screws and pins, added up over the whole robot |
| F | 113 | bearings, magnets, cells, sensors, other bought parts |
| G | 6 | computer, charger |
| H | 20 | copper wire for the windings, glue, grease, small supplies |
| I | 335 | parts that a shop has to make: material, process, number of pieces. Shapes are in the STEP files |
| J | 14 | tools |

**needed** is what is in the robot. **buy** has the spare parts in it. Prices are those of LCSC on 21 December 2026 for this number of pieces, only where they were known. The electronic parts alone come to about 3,400 US dollars. The rest has no price yet.

## What the column `state` says

| State | Meaning |
|---|---|
| order | the number is enough to order it |
| order early | too few in stock at LCSC on 21 December 2026. Digi-Key, Mouser or the maker |
| order, then shorten | the length is not on sale. Buy the next longer one and cut it |
| made to order | a magnet, pin or ring in a size that no catalogue has |
| make | goes to a machine shop, printing service or moulder |
| choose | any product with these data works |
| choose with expert | somebody has to decide who knows the subject |
| expert first | review before ordering |
| does not fit yet | see below |
| covered twice | stands in another line already, buy 0 |

## Open decisions

1. **Carrier board of the computer.** AVerMedia D333 does everything electrically, but it is 120 x 120 mm and the chest has room for about 106 mm in height. The chest needs about 15 mm more, or the robot needs its own carrier board.
2. **Knee bearing 75 x 95 x 10.** No catalogue number was found.
3. **Data cable.** The thin one (LAPP) has no number of bending cycles. The one tested for 5 million cycles is 6.8 mm thick.
4. **Limb fuses.** Can they break the short circuit current of the battery?
5. **Burst membrane of the battery**, charger, spring pins of the battery socket, ribbon cable.
6. **Fixing of computer and power boards.** Their tray has no holes yet.

The list is made by `python3 tools/shopping_list.py` from the parts lists of robot, hands, motors, boards and wires, and from three tables of products: `hardware/products.csv`, `products_named.csv` and `products_covered.csv`. The program stops if a line of any list is missing in the result.
