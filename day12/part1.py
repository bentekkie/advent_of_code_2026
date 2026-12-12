from pathlib import Path
from itertools import batched
from collections import deque, defaultdict
import networkx as nx

script_dir = Path(__file__).resolve().parent

size = 19


def find_paths(grid: list[str]):
    starts = (
        {(0, c) for c in range(len(grid[0])) if grid[0][c] == "."}
        | {(len(grid) - 1, c) for c in range(len(grid[-1])) if grid[-1][c] == "."}
        | {(r, 0) for r in range(len(grid)) if grid[r][0] == "."}
        | {(r, len(grid[0]) - 1) for r in range(len(grid)) if grid[r][-1] == "."}
    )
    sides = {
        (0, len(grid[0]) // 2): "top",
        (len(grid) // 2, 0): "left",
        (len(grid) - 1, len(grid[0]) // 2): "bottom",
        (len(grid) // 2, len(grid[0]) - 1): "right",
    }
    paths = defaultdict(list)
    for start in starts:
        visited = {}
        queue = deque([(start, 0)])
        while queue:
            p, dist = queue.popleft()
            if p in visited and visited[p] <= dist:
                continue
            visited[p] = dist
            if p != start and (
                p[0] == 0
                or p[0] == len(grid[0]) - 1
                or p[1] == 0
                or p[1] == len(grid) - 1
            ):
                paths[sides[start]].append((sides[p], dist + 1))
            for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                r, c = p[0] + dr, p[1] + dc
                if 0 <= r < len(grid) and 0 <= c < len(grid[0]) and grid[r][c] == ".":
                    queue.append(((r, c), dist + 1))
    return paths


with open(script_dir / "input.txt") as f:
    lines = [line.strip() for line in f.readlines()]


rooms = {}
rooms_raw = list(batched(lines, size * 2 + 5))
for r in rooms_raw:
    name = r[0].removeprefix('Room "').removesuffix('":')
    recursive = r[2 : 2 + size]
    mundane = r[2 + size + 1 : 2 + 2 * size + 1]
    rooms[name] = (recursive, mundane)


def filled(r, c, room, layers):
    if layers == 0:
        # print(r,c)
        return rooms[room][1][r][c] == "#"
    else:
        rq, rr = divmod(r, size**layers)
        cq, cr = divmod(c, size**layers)
        return filled(rr, cr, rooms[room][0][rq][cq], layers - 1)


#
#      col-0,0  col 0,1   col 0,2   col 0,3   col 0,4
# row-0,0 x row-0,1 x row-0,2 x row-0,3 x row-0,4 x row-0,5
#      col-1,0  col 1,1  col 1,2
# row-1,0 x row-1,1 x row-1,2 x row-1,3 x row-1,4 x row-1,5
#      col-2,0  col 2,1  col 2,2
# row-2,0 x row-2,1 x row-2,2 x row-2,3 x row-2,4 x row-2,5
#      col-3,0  col 3,1   col 3,2   col 3,23  col 3,4
# row-3,0 x row-3,1 x row-3,2 x row-3,3 x row-3,4 x row-3,5
#      col-4,0  col 4,1  col 4,2
# row-4,0 x row-4,1 x row-4,2 x row-4,3 x row-4,4 x row-4,5
#      col-5,0  col 5,1   col 5,2   col 3,23  col 3,4


def gen_paths(room, prev_paths):
    G = nx.Graph()
    for r in range(size):
        for c in range(size + 1):
            fn = f"row-{r},{c}"
            if c < size and "left" in prev_paths[rooms[room][0][r][c]]:
                for t, d in prev_paths[rooms[room][0][r][c]]["left"]:
                    if t == "top":
                        G.add_edge(fn, f"col-{r},{c}", weight=d)
                    elif t == "bottom":
                        G.add_edge(fn, f"col-{r + 1},{c}", weight=d)
                    elif t == "right":
                        G.add_edge(fn, f"row-{r},{c + 1}", weight=d)
            if c > 0 and "right" in prev_paths[rooms[room][0][r][c - 1]]:
                for t, d in prev_paths[rooms[room][0][r][c - 1]]["right"]:
                    if t == "top":
                        G.add_edge(fn, f"col-{r},{c - 1}", weight=d)
                    elif t == "bottom":
                        G.add_edge(fn, f"col-{r + 1},{c - 1}", weight=d)
                    elif t == "left":
                        G.add_edge(fn, f"row-{r},{c - 1}", weight=d)
    for r in range(size + 1):
        for c in range(size):
            fn = f"col-{r},{c}"
            if r < size and "top" in prev_paths[rooms[room][0][r][c]]:
                for t, d in prev_paths[rooms[room][0][r][c]]["top"]:
                    if t == "bottom":
                        G.add_edge(fn, f"col-{r + 1},{c}", weight=d)
            if r > 0 and "bottom" in prev_paths[rooms[room][0][r - 1][c]]:
                for t, d in prev_paths[rooms[room][0][r - 1][c]]["bottom"]:
                    if t == "top":
                        G.add_edge(fn, f"col-{r - 1},{c}", weight=d)

    starts = (
        [f"col-0,{c}" for c in range(size + 1)]
        + [f"col-{size},{c}" for c in range(size + 1)]
        + [f"row-{r},0" for r in range(size + 1)]
        + [f"row-{r},{size}" for r in range(size + 1)]
    )

    sides = {
        f"col-0,{size // 2}": "top",
        f"row-{size // 2},0": "left",
        f"col-{size},{size // 2}": "bottom",
        f"row-{size // 2},{size}": "right",
    }
    # print(room, G.edges)
    # print(sides)
    new_paths = {}
    for s in starts:
        if s in G.nodes and s in sides:
            all_paths = nx.shortest_path_length(G, source=s, weight="weight")
            paths = {
                (sides[t], d) for t, d in all_paths.items() if t != s and t in sides
            }
            # print(s, all_paths)
            if paths:
                new_paths[sides[s]] = paths
    return new_paths


paths = [{name: find_paths(mundane) for name, (_, mundane) in rooms.items()}]

test = gen_paths("T", paths[-1])

for i in range(9):
    paths.append({name: gen_paths(name, paths[-1]) for name in rooms.keys()})

print(f"Part 1: {paths[-1]['T']['left'].pop()[1] - 1}")
