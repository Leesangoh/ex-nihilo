# From a design to a robot that runs when it is put together

The robot would not run if someone built it today. Motors, gears, bones, hands and covers are designed, and battery and computer have their place. Power supply, wiring and circuits are not designed. This is the plan to close that gap.

## First measurement: does it fit?

The chest is drawn as a solid block. Made hollow with a 4 mm wall, and with 4 mm around every part inside, 9.3 litres are free.

| | Needed | Found |
|---|---|---|
| Battery, 13 cells in series, 46.8 V nominal, 54.6 V full | 52 cells for 0.94 kWh | room for 52, but not as one pack that can be taken out. Built in: 39 cells, 0.70 kWh |
| Computer, power board | about 1 litre | on a tray behind the back lid. The closed chest gets rid of about 40 W of the computer's heat, by estimate |

13 cells in series and not 14, because 14 full cells give 58.8 V, above the 58 V that the motor boards are specified for.

## Steps

| Step | Done when |
|---|---|
| 1. Hollow chest with battery, computer, power board, motion sensor and emergency stop in place. **Drawn** | no parts touch, weight is counted again (71.2 kg), chest passes the strength tests (1.63 and 5.09 against 1.5) |
| 2. Other frames that are still solid blocks get real walls | the same |
| 3. Wiring: main cable, a fuse for each limb, data lines, slack at each joint | each joint turns through its range without pulling a cable |
| 4. Drive board for motor S: circuit, parts, layout, heat | the parts fit on the ring board, the circuit passes simulation |
| 5. The same for L, F, M, XS, the wrist and the hand | the same |
| 6. Safety chain: emergency stop, winding short without power, brakes at hip and knee | works in simulation with any single part failed |
| 7. New masses into the simulation, controllers trained again | cup and plate scores at least as good as now |
| 8. Open points of the safety review in [review_followup.md](review_followup.md). Points 14, 15 and 17 are changed in the model, 16 and 18 wait for the circuits and fuses of steps 3 to 6 | each has a calculation |
| 9. One real motor S with its board on a bench | measured torque, heat and stop behaviour match the calculation |

Steps 1 to 8 can be done on a computer. Step 9 cannot, and without it nobody knows whether the rest is true.
