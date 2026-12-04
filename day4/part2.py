from pathlib import Path

script_dir = Path(__file__).resolve().parent

with open(script_dir / "input.txt") as f:
    barcode = "".join(line.strip() for line in f.readlines())


def matches(barcode, part):
    while len(barcode):
        if len(barcode) >= len(part):
            barcode_part = barcode[: len(part)]
            barcode = barcode[len(part) :]
        else:
            barcode_part = barcode + "?" * (len(part) - len(barcode))
            barcode = ""
        new_part = ""
        for i in range(len(part)):
            if barcode_part[i] == part[i]:
                new_part += part[i]
            elif barcode_part[i] == "?":
                new_part += part[i]
            elif part[i] == "?":
                new_part += barcode_part[i]
            else:
                return False
        part = new_part
    return True


s = 0
barcode = barcode.strip("?")


def check(barcode):
    for i in range(1, len(barcode)):
        if matches(barcode, barcode[:i]):
            return i
    return len(barcode)


s = check(barcode)


print(f"Part 2: {s}")
