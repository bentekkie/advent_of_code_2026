from pathlib import Path
from itertools import combinations

script_dir = Path(__file__).resolve().parent

with open(script_dir / "input.txt", "r") as f:
    trees = []
    all_trees = set()
    for row, line in enumerate(f.readlines()):
        rowset = []
        for col, c in enumerate(line.strip()):
            if c == "#":
                rowset.append(col)
                all_trees.add((row, col))
        trees.append(rowset)
sqs = sum(
    other_col > col
    and (row + other_col - col, col - other_row + row) in all_trees
    and (
        other_col - col + other_row,
        row - other_row + other_col,
    )
    in all_trees
    for (row, treeset) in enumerate(trees)
    for col in treeset
    for other_row in range(row, len(trees))
    for other_col in trees[other_row]
)
print(f"Part 2: {sqs}")
