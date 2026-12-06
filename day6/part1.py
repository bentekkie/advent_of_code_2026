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
sides = [t for t in wires.keys() if len(wires[t]) == 3]
seen = set()


grid = [[corners[0]]]
for i in range(width - 2):
    grid[0].append(
        next(
            k
            for k in wires[grid[0][-1]]
            if k not in corners and len(wires[k]) == 3 and k not in grid[0]
        )
    )
grid[0].append(next(k for k in wires[grid[0][-1]] if k in corners))
seen.update(grid[0])
for i in range(1, width - 1):
    row = [next(k for k in sides if k not in seen and k in wires[grid[-1][0]])]
    seen.add(row[0])
    for i in range(1, width - 1):
        k = next(
            k
            for k in wires[row[-1]]
            if k not in corners and k not in seen and k in wires[grid[-1][i]]
        )
        row.append(k)
        seen.add(k)
    k = next(k for k in sides if k not in seen and k in wires[grid[-1][-1]])
    row.append(k)
    seen.add(k)
    grid.append(row)

row = [next(k for k in corners if k not in seen and k in wires[grid[-1][0]])]
seen.add(row[0])
for i in range(1, width - 1):
    k = next(
        k
        for k in wires[row[-1]]
        if k not in seen and k not in grid[-1] and k in wires[grid[-1][i]]
    )
    seen.add(k)
    row.append(k)
row.append(next(k for k in wires[row[-1]] if k in corners))
grid.append(row)

print(f"Part 1: {grid[width // 2][width // 2]}")
