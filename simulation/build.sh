#!/bin/sh
# compiles the simulated electronics together with the real programs of the robot
cd "$(dirname "$0")" && ${CC:-cc} -O3 -march=native -ffast-math -fno-finite-math-only -fPIC -shared -Wall -Wno-misleading-indentation -o world.so world.c ../firmware/joint_drive/node.c ../firmware/joint_drive/drive.c ../firmware/hand/hand.c ../firmware/power_box/box.c ../firmware/power_box/watch.c ../firmware/power_box/battery.c ../computer/link.c -lm
