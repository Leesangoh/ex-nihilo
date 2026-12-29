#!/usr/bin/env python3
"""Writes a program and the number of the board into a chip, through an ST-LINK/V3 and OpenOCD.

    python tools/flash.py joint 17        joint drive, node number 17 (list in docs/assembly_manual.md)
    python tools/flash.py hand right 2    hand controller, block 2 of the right hand (four per hand)
    python tools/flash.py box             power box

A board that was set up already keeps its calibration: the last 4 kB of the chip are not touched. --wipe erases them too.
"""
import os, subprocess, sys, tempfile
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "firmware", "build"); NODE = 0x0801EFF8


def main(a):
    wipe = "--wipe" in a; dry = "--dry" in a; a = [x for x in a if x[:2] != "--"]
    if not a or a[0] not in ("joint", "hand", "box"): sys.exit(__doc__)
    if a[0] == "joint": n = int(a[1]); f = "joint_drive.bin"; assert 0 <= n < 30, "node numbers go from 0 to 29"
    elif a[0] == "hand": b = int(a[2]); assert 0 <= b < 4; n = 4 * ("left", "right").index(a[1]) + b; f = "hand.bin"
    else: n = 255; f = "power_box.bin"
    f = os.path.join(H, f)
    if not os.path.exists(f): sys.exit("build the programs first: cd firmware && make headers chips")
    assert os.path.getsize(f) <= 123 * 1024 - 8
    with tempfile.NamedTemporaryFile(suffix=".bin", delete=False) as t: t.write(bytes([n]) + b"\xff" * 7)
    c = ["reset halt", f"flash write_image erase {f} 0x08000000 bin", f"flash write_image erase {t.name} {NODE:#x} bin", f"verify_image {f} 0x08000000 bin", f"verify_image {t.name} {NODE:#x} bin"] + (["flash erase_address 0x0801F000 0x1000"] if wipe else []) + ["reset run", "shutdown"]
    cmd = ["openocd", "-f", "interface/stlink.cfg", "-f", "target/stm32g4x.cfg", "-c", "init"] + [x for y in c for x in ("-c", y)]
    if dry: print(" ".join(cmd)); return
    r = subprocess.run(cmd, capture_output=True, text=True); os.unlink(t.name)
    if r.returncode: print(r.stderr[-1500:]); sys.exit("NOT written. Is the board powered with 3.3 V, and the plug the right way round?")
    print(f"written and read back, number {n}")


if __name__ == "__main__": main(sys.argv[1:])
