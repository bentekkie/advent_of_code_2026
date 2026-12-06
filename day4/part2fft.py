from pathlib import Path
import numpy as np

script_dir = Path(__file__).resolve().parent

with open(script_dir / "input.txt") as f:
    barcode = "".join(line.strip() for line in f.readlines())


def smallest_wildcard_period(s: str) -> int:
    n = len(s)
    chars = sorted(set(s) - {"?"})
    if len(chars) <= 1:
        return 1
    # Center non-wildcard values around 0 to minimize floating -point error
    offset = len(chars) // 2
    mapping = {c: (i - offset) or (len(chars) - offset) for i, c in enumerate(chars)}
    w = np.fromiter((0.0 if c == "?" else 1.0 for c in s), dtype=np.float64, count=n)
    v = np.fromiter(
        (0.0 if c == "?" else float(mapping[c]) for c in s), dtype=np.float64, count=n
    )
    # Zero -pad to power of 2 >= 2n - 1 to prevent circular wrap -around
    size = 1 << (2 * n - 1).bit_length()
    W = np.fft.rfft(w, size)
    V1 = np.fft.rfft(v, size)
    V2 = np.fft.rfft(v * v, size)

    spectrum = 2.0 * np.real(np.conj(W) * V2) - 2.0 * (V1.real**2 + V1.imag**2)
    mismatches = np.fft.irfft(spectrum, size)[:n]
    bad_dist = mismatches > 0.5
    for k in range(1, n + 1):
        if not bad_dist[k::k].any():
            return k
    return n


print(f"Part 2: {smallest_wildcard_period(barcode)}")
