from pathlib import Path
from math import prod

script_dir = Path(__file__).resolve().parent


def solve_game(game):
    points = {
        (r, c) for r, line in enumerate(game) for c, ch in enumerate(line) if ch != "#"
    }
    start = next(
        (r, c) for r, line in enumerate(game) for c, ch in enumerate(line) if ch == "@"
    )
    end = next(
        (r, c) for r, line in enumerate(game) for c, ch in enumerate(line) if ch == "S"
    )
    paths = [({start}, start)]
    while True:
        new_paths = []
        for path, last in paths:
            if last == end:
                return len(path) - 1
            for n in [
                (last[0] - 1, last[1]),
                (last[0] + 1, last[1]),
                (last[0], last[1] - 1),
                (last[0], last[1] + 1),
            ]:
                if n in points and n not in path:
                    new_paths.append((path | {n}, n))
        paths = new_paths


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
            games.append([line[prev : i + 1] for line in region])
            prev = i
    print(len(games))
    reg_games.append(games)

res = prod(sum(solve_game(game) for game in games) for games in reg_games)
print(f"Part 1: {res}")
