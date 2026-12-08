from pathlib import Path

script_dir = Path(__file__).resolve().parent

with open(script_dir / "input.txt") as f:
    lines = f.readlines()
    seed = lines[0].strip().replace("Seed: ", "")
    start = lines[1].strip().replace("Password start: ", "")
    start = int(start)
    length = lines[2].strip().replace("Password length: ", "")
    length = int(length)

n = 0
while len(seed) < start + length:
    seed += "".join(reversed(seed[n : n + 1 + n]))
    n += 1

pw = seed[start - 1 : start - 1 + length]
print(f"Part 1: {pw}")
