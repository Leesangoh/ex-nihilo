# Tools for putting the motors together

Four tools for each of the motors L, F, M, S and XS, drawn by rule from the sizes of the motors by `tools/fab/jigs.py`. Each has a STEP file, an STL file for printing and a drawing. List: [jigs.csv](jigs.csv). Nobody has used them yet, so try them on one motor first.

| Tool | Work |
|---|---|
| `*_comb` | Stands inside the iron ring. Its thin teeth keep the magnets apart while the glue sets. Print it, wax it |
| `*_holder` | Goes onto the rotor plate with the six bell screws, 5 mm longer than the real ones. Its shank M12 carries the rotor |
| `*_ring` | Slides 6 mm over the housing on which the stator sits |
| `*_plate` | Stands on three spacers M6 x 80 above the ring. The M12 nut on it lets the rotor down |

## Rotor in

The magnets pull the rotor onto the stator with a force that can crush fingers. It comes suddenly, about 20 mm before the end.

1. Stator and housing on the bench, open side up. `ring` over the housing, three spacers M6 x 80 in, `plate` on top.
2. `holder` onto the rotor plate from the outside. Put the shank through the hole of the plate from below, washer and M12 nut on top. The rotor now hangs from the nut. Pull test: it must not move by hand.
3. Turn the nut, one turn is 1.75 mm. Keep hands and steel tools away from the gap. The shaft has to find its bearing by itself. If it does not, go back up.
4. When the shaft sits, take out three of the long screws and put in three real ones with thread lock, then the other three. Take the tools away.
5. To get a rotor out, do the same backwards.

For motor W and the hand motors the pull is small. A round rod of plastic in the bore of the rotor is enough.

Buy with them: nine spacers M6 x 80 with a thread inside and one outside, screws M6 x 16, one nut and two washers M12, bell screws 5 mm longer (M2.5 for L and F, M2 for M and S, M1.6 for XS).
