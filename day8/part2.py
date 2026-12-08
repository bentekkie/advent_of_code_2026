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


def smallest_sum_greater_than(target: int) -> tuple[int, int]:
    if target < 0:
        return 0, 0  # n = 0, S = 0
    n = (isqrt(1 + 8 * target) - 1) // 2 + 1
    s = n * (n + 1) // 2
    return n, s


offset = 100000000000000
pw_idxs = {i: i + offset + start for i in range(length)}


pw = ""
for i in range(length):
    idx = i + offset + start - 1
    while idx >= len(seed):
        n, s = smallest_sum_greater_than(idx - len(seed))
        idx = (n - 1) + (s - (idx - len(seed) + 1))
    pw += seed[idx]
print(pw)
