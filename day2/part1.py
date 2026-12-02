from pathlib import Path


script_dir = Path(__file__).resolve().parent

with open(script_dir / "input.txt", "r") as f:
    insts = f.readline().strip()
locs = {c:i for (i,c) in enumerate("roygbv")}


def calc_dist(insts):
    dist = 0
    for inst in insts:
        dist += (locs[inst] - (dist % 6) + 6) % 6 or 6
    return dist


print(f"Part 1: {calc_dist(insts)}")