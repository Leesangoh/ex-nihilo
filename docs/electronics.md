# Electronics: what is there and what is missing

**No circuit has been designed.** The CAD holds the outline of each drive board with blocks where the switches and chips would sit, and the parts lists hold the electrical requirements. No chip was chosen, no schematic or board layout exists, and nobody has checked that the real parts fit into the space.

## What the robot needs

The candidates are starting points found in the makers' public data. They are not selected, simulated or tested.

| Function | Where | Needed | Candidate |
|---|---|---|---|
| Motor controller | one per joint motor, one per wrist, one or more per hand | fast current control, CAN-FD | ST [STM32G474](https://www.st.com/en/microcontrollers-microprocessors/stm32g474ve.html), 170 MHz, 3 FDCAN. Take the 125 °C version, the boards sit in warm motors |
| Gate driver, body | one per joint motor and wrist motor | 40 to 60 V supply, 100 V parts | TI [DRV8353](https://www.ti.com/product/DRV8353), three phases, current amplifiers built in |
| Power switches, body | 12 per motor in L, F and M, 6 in S and XS | 100 V, at most 1.0 mm high. Peak phase current L 150 A, F 139 A, M 108 A, S 53 A, XS 7 A | open. This is the hardest choice, because current, height and heat all count |
| Driver with switches, hand | 16 per hand | 24 V, 1.8 A for a finger motor, 3.0 A for a palm motor | TI [DRV8316](https://www.ti.com/product/drv8316), 4.5 to 35 V, 8 A peak, switches inside, 7 x 5 mm. Whether 16 fit on the palm board was not checked |
| Angle sensor | motor side and output side of each joint | 14 bit, read beside a ring magnet, 3 x 3 mm in the hand | MPS [MA600](https://www.monolithicpower.com/en/ma600-use-case-precision-robotics), 3 x 3 mm, can sit beside the shaft |
| Temperature | in each winding and housing | stops the motor on its own, without firmware | PTC or NTC, open |
| Main computer | trunk, no space drawn yet | cameras, planning, networks, several CAN-FD lines | NVIDIA [Jetson T5000](https://www.nvidia.com/en-sg/autonomous-machines/embedded-systems/jetson-thor/), 40 to 130 W, 4 CAN. The networks in this repository are small and would run on far less |
| Motion sensor (IMU) | pelvis | the balance network reads tilt and turning speed | open |
| Battery, protection, fuses, emergency stop, 24 V supply | trunk, not designed | see [safety_review.md](safety_review.md), points 1 and 2 | open |

For a first bench test of one motor L, the parts list names the ODrive Pro as a board to buy. It reaches 120 A, which is about 258 Nm of the 300.

## Order of work for someone who wants to do this

1. One board for motor S on a bench: controller, driver, six switches, one angle sensor.
2. The winding short on lost power and the temperature cut-off, both working without firmware.
3. The same circuit with 12 switches for L, F and M, then heat measurements.
4. The hand board, then the battery and the emergency stop.

This needs an electronics engineer. High current from a battery pack can burn and start fires.
