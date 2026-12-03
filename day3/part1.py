from pathlib import Path
from itertools import combinations

script_dir = Path(__file__).resolve().parent

with open(script_dir / "input.txt", "r") as f:
    trees = [
        {col for col, c in enumerate(line.strip()) if c == "#"}
        for row, line in enumerate(f.readlines())
    ]

sqs = sum(
    1
    for row, rowset in enumerate(trees)
    for c in combinations(rowset, 2)
    if row + (d := abs(c[0] - c[1])) < len(trees)
    and c[0] in trees[row + d]
    and c[1] in trees[row + d]
)
print(f"Part 2: {sqs}")
