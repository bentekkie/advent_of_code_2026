from pathlib import Path
from itertools import combinations


script_dir = Path(__file__).resolve().parent

with open(script_dir / "ex.txt", "r") as f:
    trees = []
    for (row, line) in enumerate(f.readlines()):
        rowset = set()
        for (col, c) in enumerate(line.strip()):
            if c == "#":
                rowset.add(col)
        trees.append(rowset)

sqs = 0
for (row, rowset) in enumerate(trees):
    for comb in combinations(rowset, 2):
        diff = abs(comb[0] - comb[1])
        if row+diff >= len(trees):
            continue
        if comb[0] in trees[row+diff] and comb[1] in trees[row+diff]:
            sqs += 1

print(f"Part 2: {sqs}")

