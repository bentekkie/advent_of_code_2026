from pathlib import Path
from math import prod
from dataclasses import dataclass
from collections import deque
import heapq


script_dir = Path(__file__).resolve().parent


@dataclass
class Game:
    points: set[tuple[int, int]]
    start: tuple[int, int]
    end: tuple[int, int]


offs = [(1, 0), (-1, 0), (0, 1), (0, -1)]


def solve_region(games: list[Game]):
    dists = {}
    for i, g in enumerate(games):
        dists[(i, g.end)] = 0
        q = deque([g.end])
        while q:
            r, c = q.popleft()
            d = dists[(i, (r, c))]
            for dr, dc in offs:
                n = (r + dr, c + dc)
                if n in g.points and (i, n) not in dists:
                    dists[(i, n)] = d + 1
                    q.append(n)

    def heuristic(state):
        return max(dists[k] for k in enumerate(state))

    end_state = tuple(game.end for game in games)
    start_state = tuple(game.start for game in games)

    pq = [(heuristic(start_state), 0, start_state)]
    seen = {start_state: 0}

    points_list = [g.points for g in games]

    while pq:
        _, moves, state = heapq.heappop(pq)

        if seen[state] < moves:
            continue

        if state == end_state:
            return moves

        for dr, dc in offs:
            new_state = tuple(
                (r + dr, c + dc) if (r + dr, c + dc) in points_list[i] else (r, c)
                for i, (r, c) in enumerate(state)
            )

            new_moves = moves + 1
            if new_state not in seen or new_moves < seen[new_state]:
                seen[new_state] = new_moves
                heapq.heappush(
                    pq, (new_moves + heuristic(new_state), new_moves, new_state)
                )

    return -1


with open(script_dir / "input.txt") as f:
    lines = f.readlines()
    regions = [[]]
    for line in lines:
        if line.strip() == "":
            regions.append([])
        else:
            regions[-1].append(line.strip())
reg_games = []
for region in regions:
    prev = 0
    games = []
    for i in range(1, len(region[0])):
        if all(line[i] == "#" for line in region):
            game_lines = [line[prev : i + 1] for line in region]
            games.append(
                Game(
                    {
                        (r, c)
                        for r, line in enumerate(game_lines)
                        for c, ch in enumerate(line)
                        if ch != "#"
                    },
                    next(
                        (r, c)
                        for r, line in enumerate(game_lines)
                        for c, ch in enumerate(line)
                        if ch == "@"
                    ),
                    next(
                        (r, c)
                        for r, line in enumerate(game_lines)
                        for c, ch in enumerate(line)
                        if ch == "S"
                    ),
                )
            )
            prev = i
    reg_games.append(games)

res = prod(solve_region(games) for games in reg_games)
print(f"Part 2: {res}")
