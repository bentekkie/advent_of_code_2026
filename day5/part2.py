from pathlib import Path
from abc import ABC, abstractmethod
from dataclasses import dataclass


script_dir = Path(__file__).resolve().parent


class Button(ABC):
    @abstractmethod
    def press(self, prev_num):
        pass


@dataclass
class Num(Button):
    num: int

    def press(self, prev_num):
        return 10 * prev_num + self.num


@dataclass
class Mul(Button):
    num: int

    def press(self, prev_num):
        return prev_num * self.num


@dataclass
class Div(Button):
    num: int

    def press(self, prev_num):
        return prev_num // self.num


@dataclass
class Trans(Button):
    f: int
    t: int

    def press(self, prev_num):
        return int(str(prev_num).replace(str(self.f), str(self.t)))


class Oct(Button):
    def press(self, prev_num):
        return int(oct(prev_num)[2:])


class Bksp(Button):
    def press(self, prev_num):
        return prev_num // 10


with open(script_dir / "input.txt") as f:
    buttons = []
    for text in f.readline().strip().split(" "):
        if "->" in text:
            f, t = text[1:-1].split("->")
            buttons.append(Trans(int(f), int(t)))
        elif "*" in text:
            buttons.append(Mul(int(text[2:-1])))
        elif "/" in text:
            buttons.append(Div(int(text[2:-1])))
        elif text == "[oct]":
            buttons.append(Oct())
        elif text == "[bksp]":
            buttons.append(Bksp())
        else:
            buttons.append(Num(int(text[1:-1])))

nums = {0}
new_nums = {0}
while len(new_nums):
    new_nums = [
        new_num
        for num in nums
        for btn in buttons
        if (new_num := btn.press(num)) <= 9999 and new_num not in nums
    ]
    nums.update(new_nums)


print(f"Part 2: {sum(nums)}")
