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

grid = [[None] * width for _ in range(width)]
grid[0][0] = next(t for t in wires.keys() if len(wires[t]) == 2)
grid[0][1] = wires[grid[0][0]][0]
grid[1][0] = wires[grid[0][0]][1]

for c in range(2, width):
    grid[0][c] = next(
        k for k in wires[grid[0][c - 1]] if k != grid[0][c - 2] and len(wires[k]) <= 3
    )
    grid[c][0] = next(
        k for k in wires[grid[c - 1][0]] if k != grid[c - 2][0] and len(wires[k]) <= 3
    )

for r in range(1, width):
    for c in range(1, width):
        grid[r][c] = next(
            k
            for k in wires[grid[r - 1][c]]
            if k in wires[grid[r][c - 1]] and k != grid[r - 1][c - 1]
        )


def rotate(grid):
    return list(zip(*grid[::-1]))


def flip_v(grid):
    return list(list(row) for row in reversed(grid))


def flip_h(grid):
    return [list(reversed(row)) for row in grid]


def print_grid(grid, name):
    with open(script_dir / f"grid_+{name}.txt", "w") as f:
        for row in grid:
            f.write(" ".join(f"{k:5}" for k in row) + "\n")


flips = [grid, flip_v(grid), flip_h(grid)]
orientations = []
for flip in flips:
    orientations.append(flip)
    for i in range(3):
        orientations.append(rotate(orientations[-1]))


def get_coords_of_id(grid, k_want):
    for r, row in enumerate(grid):
        for c, k in enumerate(row):
            if k == k_want:
                return r * 1j + c


for orientation in orientations:
    one, two, three = (
        get_coords_of_id(orientation, "1"),
        get_coords_of_id(orientation, "2"),
        get_coords_of_id(orientation, "3"),
    )
    diff = one - 47j - 30
    if two - diff == 29j + 59 and three - diff == 56j + 35:
        res = get_coords_of_id(orientation, "2026") - diff
        print(f"Part 2: {int(res.imag)},{int(res.real)}")
        break
