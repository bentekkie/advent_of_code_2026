from pathlib import Path

script_dir = Path(__file__).resolve().parent


def parse_line(line: str):
    line = line.removeprefix("acc = ")
    parts = line.split(" if ")
    if len(parts) == 1:
        if " - acc" in parts[0]:
            val = int(parts[0].removesuffix(" - acc"))
            return lambda acc: val - acc
        else:
            val = int(parts[0].removeprefix("acc + "))
            return lambda acc: acc + val
    else:
        if "<" in parts[1]:
            lt = int(parts[1].removeprefix("acc < "))
            if " - acc" in parts[0]:
                val = int(parts[0].removesuffix(" - acc"))
                return lambda acc: (val - acc if acc < lt else acc)
            else:
                val = int(parts[0].removeprefix("acc + "))
                return lambda acc: (acc + val if acc < lt else acc)
        else:
            gt = int(parts[1].removeprefix("acc > "))
            if " - acc" in parts[0]:
                val = int(parts[0].removesuffix(" - acc"))
                return lambda acc: (val - acc if acc > gt else acc)
            else:
                val = int(parts[0].removeprefix("acc + "))
                return lambda acc: (acc + val if acc > gt else acc)


with open(script_dir / "ex.txt") as f:
    fs = [parse_line(line.strip()) for line in f.readlines()]

acc = 2026
for f in fs:
    acc = f(acc)
print(f"Part 1: {acc}")
