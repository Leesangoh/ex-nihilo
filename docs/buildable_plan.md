# From a design to a robot that runs when it is put together

> **Correction, 30 December 2026:** where this document says 72 kg, the robot now weighs 79 kg. Several limbs had been drawn solid and counted as hollow. They are drawn again. See [strength.md](strength.md) and [assembly_manual.md](assembly_manual.md).

Every part of the robot now has a design, from the motors to the circuits and the wiring list. Nobody has built or measured any of it, so it would be a surprise if it ran at the first attempt. This is the plan from here to a robot that works.

## First measurement: does it fit?

The chest is drawn as a solid block. Made hollow with a 4 mm wall, and with 4 mm around every part inside, 9.3 litres are free.

| | Needed | Found |
|---|---|---|
| Battery, 13 cells in series, 46.8 V nominal, 54.6 V full | 52 cells for 0.94 kWh | with safe spacing, insulation and a vent: 26 cells, 0.47 kWh |
| Computer, power board | about 1 litre | on a tray behind the back lid. Two fans carry away about 63 W at 35 °C, by estimate, so the computer has to stay at 60 W |

13 cells in series and not 14, because 14 full cells give 58.8 V, above the 58 V that the motor boards are specified for.

## Steps

| Step | Done when |
|---|---|
| 1. Hollow chest with battery, computer, power board, motion sensor and emergency stop in place. **Drawn** | no parts touch, weight is counted again (72 kg with the wiring), chest passes the strength tests (1.62 and 4.55 against 1.5) |
| 2. Other frames that are still solid blocks get real walls | the same |
| 3. Wiring. **List and calculation done**, not routed in 3D: main cable, a fuse for each limb, data lines, slack at each joint | each joint turns through its range without pulling a cable |
| 4. Drive board for motor S. **Done on the computer**: circuit, parts, layout, heat | the parts fit on the ring board, the circuit passes simulation |
| 5. The same for L, F, M, XS, the wrist and the hand. **Done on the computer** | the same |
| 6. Safety chain. **Emergency stop designed.** It lets the robot sit down, then cuts the power on two separate lines. Shorted windings did not slow the fall, and there are no brakes, so a tether is required | works in simulation with any single part failed |
| 7. New masses into the simulation, controllers trained again | cup and plate scores at least as good as now |
| 8. Open points of the safety review in [review_followup.md](review_followup.md). Points 14, 15 and 17 are changed in the model, 16 and 18 are answered by the circuits of steps 3 to 6, except in the hand | each has a calculation |
| 9. Programs that do not exist yet: hand board, battery chip settings, calibration, CAN driver of the computer | run against the simulation |
| 10. Review by an electronics engineer and a mechanical engineer | their open points are closed |
| 11. One real motor S with its board on a bench | measured torque, heat and stop behaviour match the calculation |

Steps 1 to 9 can be done on a computer. Step 11 cannot, and without it nobody knows whether the rest is true.
