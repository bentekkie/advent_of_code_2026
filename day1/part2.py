from pathlib import Path
from collections import Counter
from math import prod

script_dir = Path(__file__).resolve().parent

with open(script_dir / "input.txt", "r") as f:
    print(
        f"Part 2: {prod((n for (n, _) in sorted(Counter(int(line.strip()) for line in f.readlines()).items(), key=lambda x: x[1])[:3]))}"
    )
