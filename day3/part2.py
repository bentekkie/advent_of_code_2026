from pathlib import Path
from itertools import combinations

script_dir = Path(__file__).resolve().parent

with open(script_dir / "input.txt") as f:
    trees = {
        (r, c)
        for r, line in enumerate(f.readlines())
        for c, char in enumerate(line.strip())
        if char == "#"
    }

sqs = sum(
    (r1 + dc, c1 - (r2 - r1)) in trees and (r2 + dc, c2 - (r2 - r1)) in trees
    for (r1, c1), (r2, c2) in combinations(sorted(trees), 2)
    if (dc := c2 - c1) > 0
)


print(f"Part 2: {sqs}")
