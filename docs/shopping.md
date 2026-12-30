# Shopping list

[hardware/shopping_list.csv](../hardware/shopping_list.csv) holds everything for one robot in one table. GitHub shows it with a search field. It opens in any spreadsheet program.

| Group | Lines | What |
|---|---|---|
| A | 161 | electronic parts, with maker number and LCSC number |
| B | 19 | bare circuit boards, order files in `hardware/electronics/fab` |
| C | 17 | wire, by the metre, 20 % spare |
| D | 27 | plugs, contacts, lugs, splices, fuses |
| E | 86 | screws and pins, added up over the whole robot |
| F | 114 | bearings, magnets, cells, sensors, other bought parts |
| G | 11 | computer, charger, remote stop |
| H | 22 | copper wire for the windings, glue, grease, small supplies |
| I | 337 | parts that a shop has to make: material, process, number of pieces. Shapes are in the STEP files |
| J | 15 | tools |

**needed** is what is in the robot. **buy** has the spare parts in it. Prices are those of LCSC on 21 December 2026 for this number of pieces, only where they were known. The electronic parts alone come to about 3,400 US dollars. The rest has no price yet.

## What the column `state` says

| State | Meaning |
|---|---|
| order | the number is enough to order it |
| order early | too few in stock at LCSC on 21 December 2026. Digi-Key, Mouser or the maker |
| order, then shorten | the length is not on sale. Buy the next longer one and cut it |
| made to order | a magnet, pin, ring or ball in a size that no catalogue has. Specification and drawing: [made_to_order.md](made_to_order.md) |
| make | goes to a machine shop, printing service or moulder. 3D file and drawing of each part: [hardware/parts](../hardware/parts/README.md) |
| by description | any product with these data works |
| by description, with expert | the same, but somebody who knows the subject has to agree |
| expert first | review before ordering |
| covered twice | stands in another line already, buy 0 |

## Open decisions

1. **Carrier board of the computer.** The chest is drawn for the AVerMedia D333. Its sockets and holes were measured off the picture in the data sheet. Ask AVerMedia for a 3D file before the chest is made.
2. **Data cable.** The thin one (LAPP) has no number of bending cycles. The one tested for 5 million cycles is 6.8 mm thick.
3. **Limb fuses.** PROSEMI sells them itself and through dealers in Asia. Ask for 20 pieces and for the report of the 1,500 A test.
4. **Gas membrane of the battery and heat sink of the computer.** Both are specified in [made_to_order.md](made_to_order.md). A battery expert and a maker of heat sinks have to agree.
5. **Spring pins of the battery socket, SHL contacts, ribbon cable.** Described, the makers have to confirm the fit.

The list is made by `python3 tools/shopping_list.py` from the parts lists of robot, hands, motors, boards and wires, and from three tables of products: `hardware/products.csv`, `products_named.csv` and `products_covered.csv`. The program stops if a line of any list is missing in the result.
