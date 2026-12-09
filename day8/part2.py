from pathlib import Path
from math import isqrt

script_dir = Path(__file__).resolve().parent

with open(script_dir / "input.txt") as f:
    lines = f.readlines()
    seed = lines[0].strip().replace("Seed: ", "")
    start = lines[1].strip().replace("Password start: ", "")
    start = int(start)
    length = lines[2].strip().replace("Password length: ", "")
    length = int(length)


def next_idx(idx):
    n = (isqrt(1 + 8 * (idx - len(seed))) - 1) // 2 + 1
    return int((n * (3 + n)) / 2 - idx + len(seed) - 2)


offset = 100000000000000
pw = ""
for i in range(length):
    idx = i + offset + start - 1
    while (idx := next_idx(idx)) >= len(seed):
        pass
    pw += seed[idx]
print(pw)
