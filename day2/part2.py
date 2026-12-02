from pathlib import Path
from collections import Counter
from itertools import permutations

locs = {c:i for (i,c) in enumerate("roygbv")}

def calc_dist(insts):
    dist = 0
    for inst in insts:
        dist += (locs[inst] - (dist % 6) + 6) % 6 or 6
    return dist

script_dir = Path(__file__).resolve().parent

with open(script_dir / "input.txt", "r") as f:
    line = f.readline().strip()

dist = 6*(len(line)-5) + max(calc_dist(perm) for perm in permutations(set(line)))

print(f"Part 1: {dist}")