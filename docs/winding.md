# Winding the motors

For the shop that winds the stators. Wire sizes, lengths and weights: [magnet_wire.csv](../hardware/joint_motors/magnet_wire.csv). The same tables for a machine: [winding.csv](../hardware/joint_motors/winding.csv). Calculated, never wound.

- Every tooth carries one coil. Look at the stator from the side where the wires come out and count the teeth clockwise. Tooth 1 is free to choose.
- **+** means: seen from the air gap, the wire goes round the tooth clockwise. **-** means the other way round.
- A row is wound in series: the end of one coil goes to the start of the next, in the order written here. A row starts at the phase wire and ends at the star point.
- Motors with two rows for a phase: both starts go to the same phase wire, both ends to the star point.
- Star point: the ends of A, B and C are soldered together inside the motor and insulated. No wire of it comes out.
- Enamel: grade 2, class 200, polyester imide with a coat of polyamide imide. Slot insulation: aramid or polyimide 0.15 mm, or powder coating 0.2 mm. Both core ends need it too.
- Three switches PTC 130 C, one in each phase, and one PT1000 go into the winding heads where the part `coils` shows them. Impregnate after the tests below.
- **EXPERT, motor winder:** S and XS have no room to spare in the slot. Wind one test tooth first.

Tests before the stator goes into the housing:

1. Resistance of A to B, B to C, C to A with a milliohm meter: twice the value of the table, all three within 3 %.
2. 500 V DC between winding and core for one minute: more than 100 megohm. High voltage test 1,000 V AC for one second.
3. Surge test, if the shop has one: the three curves lie on each other.
4. Later, with the rotor in: turn the shaft by hand or with a drill and look at the three voltages. They have the same height and are 120 degrees apart. If the motor turns the wrong way, that is no fault: the first set-up finds the direction.

## Motor L

36 teeth, 42 magnets. 6 turns, 4 wires side by side, 0.63 mm (0.679 over enamel). Layers in the slot from the tooth outwards: 13+12+2. One phase has 0.0161 ohm at 20 C.

| Tooth | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 to 12 | A+ | C+ | C- | B- | B+ | A+ | A- | C- | C+ | B+ | B- | A- |
| 13 to 24 | A+ | C+ | C- | B- | B+ | A+ | A- | C- | C+ | B+ | B- | A- |
| 25 to 36 | A+ | C+ | C- | B- | B+ | A+ | A- | C- | C+ | B+ | B- | A- |

- A: 2 rows side by side: 36- 1+ 12- 13+ 24- 25+, and 6+ 7- 18+ 19- 30+ 31-
- B: 2 rows side by side: 4- 5+ 16- 17+ 28- 29+, and 10+ 11- 22+ 23- 34+ 35-
- C: 2 rows side by side: 2+ 3- 14+ 15- 26+ 27-, and 8- 9+ 20- 21+ 32- 33+

## Motor F

36 teeth, 42 magnets. 6 turns, 3 wires side by side, 0.63 mm (0.679 over enamel). Layers in the slot from the tooth outwards: 8+7+4. One phase has 0.0201 ohm at 20 C.

| Tooth | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 to 12 | A+ | C+ | C- | B- | B+ | A+ | A- | C- | C+ | B+ | B- | A- |
| 13 to 24 | A+ | C+ | C- | B- | B+ | A+ | A- | C- | C+ | B+ | B- | A- |
| 25 to 36 | A+ | C+ | C- | B- | B+ | A+ | A- | C- | C+ | B+ | B- | A- |

- A: 2 rows side by side: 36- 1+ 12- 13+ 24- 25+, and 6+ 7- 18+ 19- 30+ 31-
- B: 2 rows side by side: 4- 5+ 16- 17+ 28- 29+, and 10+ 11- 22+ 23- 34+ 35-
- C: 2 rows side by side: 2+ 3- 14+ 15- 26+ 27-, and 8- 9+ 20- 21+ 32- 33+

## Motor M

24 teeth, 28 magnets. 6 turns, 5 wires side by side, 0.425 mm (0.466 over enamel). Layers in the slot from the tooth outwards: 9+9+9+5. One phase has 0.0245 ohm at 20 C.

| Tooth | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 to 12 | A+ | C+ | C- | B- | B+ | A+ | A- | C- | C+ | B+ | B- | A- |
| 13 to 24 | A+ | C+ | C- | B- | B+ | A+ | A- | C- | C+ | B+ | B- | A- |

- A: 2 rows side by side: 24- 1+ 12- 13+, and 6+ 7- 18+ 19-
- B: 2 rows side by side: 4- 5+ 16- 17+, and 10+ 11- 22+ 23-
- C: 2 rows side by side: 2+ 3- 14+ 15-, and 8- 9+ 20- 21+

## Motor S

24 teeth, 28 magnets. 10 turns, 2 wires side by side, 0.425 mm (0.466 over enamel). Layers in the slot from the tooth outwards: 9+8+3. One phase has 0.0962 ohm at 20 C.

| Tooth | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 to 12 | A+ | C+ | C- | B- | B+ | A+ | A- | C- | C+ | B+ | B- | A- |
| 13 to 24 | A+ | C+ | C- | B- | B+ | A+ | A- | C- | C+ | B+ | B- | A- |

- A: 2 rows side by side: 24- 1+ 12- 13+, and 6+ 7- 18+ 19-
- B: 2 rows side by side: 4- 5+ 16- 17+, and 10+ 11- 22+ 23-
- C: 2 rows side by side: 2+ 3- 14+ 15-, and 8- 9+ 20- 21+

## Motor XS

12 teeth, 14 magnets. 24 turns, 2 wires side by side, 0.25 mm (0.284 over enamel). Layers in the slot from the tooth outwards: 9+9+9+9+7+4+1. One phase has 1.2237 ohm at 20 C.

| Tooth | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| coil | A+ | C+ | C- | B- | B+ | A+ | A- | C- | C+ | B+ | B- | A- |

- A: one row of coils: 12- 1+ 6+ 7-
- B: one row of coils: 4- 5+ 10+ 11-
- C: one row of coils: 2+ 3- 8- 9+

## Motor W

12 teeth, 10 magnets. 21 turns, 1 wires side by side, 0.335 mm (0.372 over enamel). Layers in the slot from the tooth outwards: 6+5+6+4+2. One phase has 1.0742 ohm at 20 C.

| Tooth | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| coil | A+ | A- | B- | B+ | C+ | C- | A- | A+ | B+ | B- | C- | C+ |

- A: one row of coils: 1+ 2- 7- 8+
- B: one row of coils: 3- 4+ 9+ 10-
- C: one row of coils: 5+ 6- 11- 12+

## Motor finger

12 teeth, 10 magnets. 33 turns, 1 wires side by side, 0.17 mm (0.201 over enamel). Layers in the slot from the tooth outwards: 9+8+9+7+4+1. One phase has 1.6733 ohm at 20 C.

| Tooth | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| coil | A+ | A- | B- | B+ | C+ | C- | A- | A+ | B+ | B- | C- | C+ |

- A: one row of coils: 1+ 2- 7- 8+
- B: one row of coils: 3- 4+ 9+ 10-
- C: one row of coils: 5+ 6- 11- 12+

## Motor palm

12 teeth, 10 magnets. 20 turns, 1 wires side by side, 0.28 mm (0.315 over enamel). Layers in the slot from the tooth outwards: 7+6+7+3. One phase has 0.5403 ohm at 20 C.

| Tooth | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| coil | A+ | A- | B- | B+ | C+ | C- | A- | A+ | B+ | B- | C- | C+ |

- A: one row of coils: 1+ 2- 7- 8+
- B: one row of coils: 3- 4+ 9+ 10-
- C: one row of coils: 5+ 6- 11- 12+
