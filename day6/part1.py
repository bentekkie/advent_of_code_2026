from pathlib import Path
from collections import defaultdict
from math import sqrt

script_dir = Path(__file__).resolve().parent

wires = defaultdict(list)

with open(script_dir / "input.txt") as f:
    for line in f.readlines():
        f, ts = line.strip().split("-")
        for t in ts.split(","):
            wires[f].append(t)
            wires[t].append(f)

width = int(sqrt(len(wires)))

corners = [t for t in wires.keys() if len(wires[t]) == 2]
dists = {}
for corner in corners:
    corner_set = {corner}
    corner_dists = {}
    for i in range(1, width * 2):
        corner_set |= {k for t in corner_set for k in wires[t]}
        for k in corner_set:
            if k in corner_dists:
                continue
            corner_dists[k] = i
    dists[corner] = corner_dists

for k in wires:
    if all(ds.get(k) == dists[corners[0]].get(k) for ds in dists.values()):
        print(f"Part 1: {k}")
