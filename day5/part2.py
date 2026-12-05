from collections import deque
from pathlib import Path

script_dir = Path(__file__).resolve().parent


def parse_button(text: str):
    cmd = text.strip("[]")
    if "->" in cmd:
        src, dst = cmd.split("->")
        return lambda n: int(str(n).replace(src, dst))
    if cmd.startswith("*"):
        val = int(cmd[1:])
        return lambda n: n * val
    if cmd.startswith("/"):
        val = int(cmd[1:])
        return lambda n: n // val
    if cmd == "oct":
        return lambda n: int(f"{n:o}")
    if cmd == "bksp":
        return lambda n: n // 10
    val = int(cmd)
    return lambda n: 10 * n + val


with open(script_dir / "input.txt") as f:
    buttons = [parse_button(token) for token in f.read().split()]

nums = {0}
queue = deque([0])

while queue:
    curr = queue.popleft()
    for btn in buttons:
        if (nxt := btn(curr)) <= 9999 and nxt not in nums:
            nums.add(nxt)
            queue.append(nxt)

print(f"Part 2: {sum(nums)}")
