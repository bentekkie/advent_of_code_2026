from pathlib import Path
from collections import deque
from dataclasses import dataclass

from abc import abstractmethod


class Rule:
    @abstractmethod
    def needs() -> set[str]:
        pass

    @abstractmethod
    def calculate(d: dict[str, complex]) -> complex:
        pass


@dataclass
class Between(Rule):
    var: str
    a: str
    b: str

    def needs(self) -> set[str]:
        return {self.a, self.b}

    def calculate(self, d: dict[str, complex]) -> complex:
        return d[self.a] + (d[self.b] - d[self.a]) / 2


@dataclass
class At(Rule):
    var: str
    offset: complex
    rel: str

    def needs(self) -> set[str]:
        return {self.rel}

    def calculate(self, d: dict[str, complex]) -> complex:
        return d[self.rel] + self.offset


script_dir = Path(__file__).resolve().parent


known = {}

rules = deque()

with open(script_dir / "input.txt") as f:
    for line in f.readlines():
        var, rest = line.strip().split(" is ")
        if "between" in rest:
            a, b = rest.replace("between", "").strip().split(" and ")
            rules.append(Between(var, a, b))
        elif "at" in rest:
            a, b = rest.replace("at", "").strip().split(",")
            known[var] = complex(int(a), int(b))
        else:
            coords, rel = rest.strip().split(" from ")
            x, y = coords.strip().split(",")
            rules.append(At(var, complex(int(x), int(y)), rel))

while "SHOVEL" not in known:
    rule = rules.popleft()
    if all(k in known for k in rule.needs()):
        known[rule.var] = rule.calculate(known)
    else:
        rules.append(rule)
print(f"Part 1: {int(known['SHOVEL'].real)},{int(known['SHOVEL'].imag)}")
