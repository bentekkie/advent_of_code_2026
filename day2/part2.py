from pathlib import Path

script_dir = Path(__file__).resolve().parent

with open(script_dir / "input.txt", "r") as f:
    dist = 6 * (len(f.readline().strip())) - 5

print(f"Part 1: {dist}")
