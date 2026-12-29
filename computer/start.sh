#!/bin/sh
# Sets up the four CAN-FD lines and starts the fast program. Run on the robot computer, before run.py:  sudo ./start.sh
cd "$(dirname "$0")" || exit 1
for k in 0 1 2 3; do
    ip link set can$k down 2>/dev/null
    ip link set can$k type can bitrate 1000000 sample-point 0.8 dbitrate 5000000 dsample-point 0.8 fd on restart-ms 100 || exit 1
    ip link set can$k txqueuelen 40 up || exit 1
done
cc -O2 -Wall -o link_socketcan link_socketcan.c link.c -lm || exit 1
exec ./link_socketcan can0 can1 can2 can3 "${1:-/dev/serial/by-id/$(ls /dev/serial/by-id | grep -i xsens | head -1)}"
