from pathlib import Path
from dataclasses import dataclass

script_dir = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Range:
    lower: int
    upper: int

    def __sub__(self, other):
        return Range(self.lower - other, self.upper - other)

    def __rsub__(self, other):
        return Range(other - self.upper, other - self.lower)

    def __add__(self, other):
        return Range(self.lower + other, self.upper + other)

    def __len__(self):
        return self.upper - self.lower + 1

    def __lt__(self, other):
        if not isinstance(other, Range):
            return NotImplemented
        return self.lower < other.lower


def ltf(lt: int, val: int, acc: Range, k: Range, ret: list[Range]):
    if acc.upper >= lt:
        ret.append(Range(max(lt, acc.lower), acc.upper))
    if k.lower < lt:
        ret.append(Range(k.lower, min(lt - 1, k.upper)))


def gtf(gt: int, val: int, acc: Range, k: Range, ret: list[Range]):
    if acc.lower <= gt:
        ret.append(Range(acc.lower, min(gt, acc.upper)))
    if k.upper > gt:
        ret.append(Range(max(gt + 1, k.lower), k.upper))


def parse_line(line: str):
    line = line.removeprefix("acc = ")
    parts = line.split(" if ")
    if len(parts) == 1:
        if " - acc" in parts[0]:
            val = int(parts[0].removesuffix(" - acc"))
            return lambda acc, ret: ret.append(val - acc)
        else:
            val = int(parts[0].removeprefix("acc + "))
            return lambda acc, ret: ret.append(acc - val)
    else:
        if "<" in parts[1]:
            lt = int(parts[1].removeprefix("acc < "))
            if " - acc" in parts[0]:
                val = int(parts[0].removesuffix(" - acc"))
                return lambda acc, ret: ltf(lt, val, acc, val - acc, ret)
            else:
                val = int(parts[0].removeprefix("acc + "))
                return lambda acc, ret: ltf(lt, val, acc, acc - val, ret)
        else:
            gt = int(parts[1].removeprefix("acc > "))
            if " - acc" in parts[0]:
                val = int(parts[0].removesuffix(" - acc"))
                return lambda acc, ret: gtf(gt, val, acc, val - acc, ret)
            else:
                val = int(parts[0].removeprefix("acc + "))
                return lambda acc, ret: gtf(gt, val, acc, acc - val, ret)


def merge_ranges(ranges: list[Range]):
    ranges = sorted(ranges)
    ret = [ranges[0]]
    for r in ranges[1:]:
        if ret[-1].upper >= r.lower - 1:
            ret[-1] = Range(ret[-1].lower, max(ret[-1].upper, r.upper))
        else:
            ret.append(r)
    return ret


with open(script_dir / "input.txt") as f:
    fs = [parse_line(line.strip()) for line in f.readlines()]

ns = {Range(2026, 2026)}
for i, f in enumerate(reversed(fs)):
    ret = []
    for n in ns:
        f(n, ret)
    ns = merge_ranges(ret)
print(f"Part 2: {sum(len(n) for n in ns)}")
