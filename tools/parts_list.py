#!/usr/bin/env python3
"""Reads the CAD sources of one assembly and writes a list of its parts: number of pieces, how each is made, material, bought part.   python tools/parts_list.py hardware/robot/source out.csv"""
import collections, csv, os, re, sys


def parts(folder):
    n = collections.Counter(); mirrored = set()
    for f in [x for x in os.listdir(folder) if x.endswith(".asm.txt")]:
        for m in re.finditer(r'^\s*use \w+ = part\("([\w]+)\.part"([^\n]*)', open(os.path.join(folder, f), encoding="utf8").read(), re.M):
            c = re.search(r"copies: (\d+)", m[2]); n[m[1]] += int(c[1]) if c else 1; mirrored |= {m[1]} if "mirror" in m[2] else set()
    for p, k in sorted(n.items()):
        t = open(os.path.join(folder, p + ".part.txt"), encoding="utf8").read(); g = lambda r: (re.search(r, t, re.M) or [None, ""])[1]
        yield dict(part=p, name=g(r'^part "([^"]*)"'), pieces=k, mirrored="some mirrored" if p in mirrored else "", made="bought" if re.search(r"^\s*bought", t, re.M) else g(r"^\s*made by ([^\n]*)"), or_made=g(r"^\s*or made by ([^\n]*)"), material=g(r'^\s*material "([^"]*)"'), bought_part=g(r'^\s*designation "([^"]*)"'), mass=g(r"^\s*mass ([^\n]*)"))


if __name__ == "__main__":
    r = list(parts(sys.argv[1])); w = csv.DictWriter(open(sys.argv[2], "w", newline="", encoding="utf8"), r[0].keys()); w.writeheader(); w.writerows(r); print(len(r), "different parts,", sum(x["pieces"] for x in r), "pieces")
