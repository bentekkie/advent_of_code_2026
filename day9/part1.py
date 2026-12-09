from pathlib import Path
from itertools import combinations
from collections import deque


def exactly_one(literals):
    """Return CNF clauses enforcing that exactly one literal in the list is True."""
    clauses = [list(literals)]  # At least one
    for a, b in combinations(literals, 2):
        clauses.append([-a, -b])  # At most one (pairwise)
    return clauses


script_dir = Path(__file__).resolve().parent

with open(script_dir / "input.txt") as f:
    points = {
        (row, col): c
        for row, line in enumerate(f.readlines())
        for col, c in enumerate(line.strip())
    }

max_col = max(p[1] for p in points)
max_row = max(p[0] for p in points)

pipes = ["|", "-", "F", "7", "L", "J"]

dirs = {
    "|": {"u", "d"},
    "-": {"l", "r"},
    "F": {"d", "r"},
    "7": {"d", "l"},
    "L": {"u", "r"},
    "J": {"u", "l"},
}

dir_to_sym = {"".join(sorted(v)): k for k, v in dirs.items()}

to_check = deque(p for p, c in points.items() if c == ".")


def valid_dirs(r, c):
    res = set()
    if r > 0 and points[(r - 1, c)] in dirs and "d" in dirs[points[(r - 1, c)]]:
        res.add("u")
    if r < max_row and points[(r + 1, c)] in dirs and "u" in dirs[points[(r + 1, c)]]:
        res.add("d")
    if c > 0 and points[(r, c - 1)] in dirs and "r" in dirs[points[(r, c - 1)]]:
        res.add("l")
    if c < max_col and points[(r, c + 1)] in dirs and "l" in dirs[points[(r, c + 1)]]:
        res.add("r")
    return res


def invalid_dirs(r, c):
    res = set()
    if (
        r == 0
        or (r > 0 and points[(r - 1, c)] == "#")
        or (
            r > 0 and points[(r - 1, c)] in dirs and "d" not in dirs[points[(r - 1, c)]]
        )
    ):
        res.add("u")
    if (
        r == max_row
        or (r < max_row and points[(r + 1, c)] == "#")
        or (
            r < max_row
            and points[(r + 1, c)] in dirs
            and "u" not in dirs[points[(r + 1, c)]]
        )
    ):
        res.add("d")
    if c == 0 or (
        c > 0
        and points[(r, c - 1)] == "#"
        or (
            c > 0 and points[(r, c - 1)] in dirs and "r" not in dirs[points[(r, c - 1)]]
        )
    ):
        res.add("l")
    if c == max_col or (
        c < max_col
        and points[(r, c + 1)] == "#"
        or (
            c < max_col
            and points[(r, c + 1)] in dirs
            and "l" not in dirs[points[(r, c + 1)]]
        )
    ):
        res.add("r")
    return res


def possible_dirs(r, c):
    res = {"u", "d", "l", "r"}
    return (res - invalid_dirs(r, c)) | valid_dirs(r, c)


rounds_since_change = 0
while len(to_check) * 2 > rounds_since_change:
    r, c = to_check.popleft()
    if points[(r, c)] != ".":
        continue
    if r == 0 and c == 0:
        points[(r, c)] = "F"
        rounds_since_change = 0
        for p in [(r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)]:
            if 0 <= p[0] <= max_row and 0 <= p[1] <= max_col and points[p] == ".":
                to_check.append(p)
    elif r == 0 and c == max_col:
        points[(r, c)] = "7"
        rounds_since_change = 0
        for p in [(r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)]:
            if 0 <= p[0] <= max_row and 0 <= p[1] <= max_col and points[p] == ".":
                to_check.append(p)
    elif r == max_row and c == 0:
        points[(r, c)] = "L"
        rounds_since_change = 0
        for p in [(r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)]:
            if 0 <= p[0] <= max_row and 0 <= p[1] <= max_col and points[p] == ".":
                to_check.append(p)
    elif r == max_row and c == max_col:
        points[(r, c)] = "J"
        rounds_since_change = 0
        for p in [(r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)]:
            if 0 <= p[0] <= max_row and 0 <= p[1] <= max_col and points[p] == ".":
                to_check.append(p)
    else:
        vds = valid_dirs(r, c)
        if len(vds) == 2:
            points[(r, c)] = dir_to_sym["".join(sorted(vds))]
            rounds_since_change = 0
            for p in [(r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)]:
                if 0 <= p[0] <= max_row and 0 <= p[1] <= max_col and points[p] == ".":
                    to_check.append(p)
        elif len(vds) < 2:
            pds = possible_dirs(r, c)
            if len(pds) == 2:
                points[(r, c)] = dir_to_sym["".join(sorted(pds))]
                rounds_since_change = 0
                for p in [(r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)]:
                    if (
                        0 <= p[0] <= max_row
                        and 0 <= p[1] <= max_col
                        and points[p] == "."
                    ):
                        to_check.append(p)
        else:
            rounds_since_change += 1
            to_check.append((r, c))
    print(len(to_check), rounds_since_change)


cost = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}

tc = 0

for (r, c), ch in points.items():
    if ch not in cost:
        continue
    print(r, c, cost[ch] * (r + 1000 * c))
    tc += cost[ch] * (1 + r + 1000 * c)


for row in range(max_row + 1):
    for col in range(max_col + 1):
        print(points[(row, col)], end="")
    print()

print(tc)
