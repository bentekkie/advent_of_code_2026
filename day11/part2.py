from pathlib import Path

script_dir = Path(__file__).resolve().parent


def parse_line(line: str):
    line = line.removeprefix("acc = ")
    parts = line.split(" if ")
    if len(parts) == 1:
        if " - acc" in parts[0]:
            val = int(parts[0].removesuffix(" - acc"))
            return lambda ns: [(val - upper, val - lower) for lower, upper in ns]
        else:
            val = int(parts[0].removeprefix("acc + "))
            return lambda ns: [(lower - val, upper - val) for lower, upper in ns]
    else:
        if "<" in parts[1]:
            lt = int(parts[1].removeprefix("acc < "))
            if " - acc" in parts[0]:
                val = int(parts[0].removesuffix(" - acc"))

                def f(ns):
                    ret = []
                    for lower, upper in ns:
                        if upper >= lt:
                            ret.append((lt if lower < lt else lower, upper))
                        k_lower, k_upper = val - upper, val - lower
                        if k_lower < lt:
                            ret.append((k_lower, k_upper if k_upper < lt else lt - 1))
                    return ret

                return f
            else:
                val = int(parts[0].removeprefix("acc + "))

                def f(ns):
                    ret = []
                    for lower, upper in ns:
                        if upper >= lt:
                            ret.append((lt if lower < lt else lower, upper))
                        k_lower, k_upper = lower - val, upper - val
                        if k_lower < lt:
                            ret.append((k_lower, k_upper if k_upper < lt else lt - 1))
                    return ret

                return f
        else:
            gt = int(parts[1].removeprefix("acc > "))
            if " - acc" in parts[0]:
                val = int(parts[0].removesuffix(" - acc"))

                def f(ns):
                    ret = []
                    for lower, upper in ns:
                        if lower <= gt:
                            ret.append((lower, upper if upper <= gt else gt))
                        k_lower, k_upper = val - upper, val - lower
                        if k_upper > gt:
                            ret.append((gt + 1 if k_lower <= gt else k_lower, k_upper))
                    return ret

                return f
            else:
                val = int(parts[0].removeprefix("acc + "))

                def f(ns):
                    ret = []
                    for lower, upper in ns:
                        if lower <= gt:
                            ret.append((lower, upper if upper <= gt else gt))
                        k_lower, k_upper = lower - val, upper - val
                        if k_upper > gt:
                            ret.append((gt + 1 if k_lower <= gt else k_lower, k_upper))
                    return ret

                return f


def merge_ranges(ranges):
    ranges.sort()
    ret = []
    last_lower, last_upper = ranges[0]
    for lower, upper in ranges[1:]:
        if last_upper >= lower - 1:
            if upper > last_upper:
                last_upper = upper
        else:
            ret.append((last_lower, last_upper))
            last_lower, last_upper = lower, upper
    ret.append((last_lower, last_upper))
    return ret


with open(script_dir / "input.txt") as f:
    fs = [parse_line(line.strip()) for line in f.readlines()]

ns = [(2026, 2026)]
for f in reversed(fs):
    ns = merge_ranges(f(ns))
print(f"Part 2: {sum(u - lo + 1 for lo, u in ns)}")
