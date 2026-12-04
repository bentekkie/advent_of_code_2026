from pathlib import Path

script_dir = Path(__file__).resolve().parent

with open(script_dir / "input.txt") as f:
    barcodes = [line.strip() for line in f.readlines()]


def min_repeat(code):
    # print(code)
    for i in range(1, len(code) + 1):
        part = code[:i]
        # print(part * (1+(len(code) // i)))
        if (part * (1 + (len(code) // i))).startswith(code):
            return i
    return len(code)


letters = "roygbv"
s = 0
for barcode in barcodes:
    barcode = barcode.strip("?")
    if len(barcode) == 0:
        s += 1
        continue
    codes = {""}
    for c in barcode:
        if c != "?":
            codes = {code + c for code in codes}
        else:
            codes = {code + le for code in codes for le in letters}
    s += min(min_repeat(code) for code in codes)

print(f"Part 1: {s}")
