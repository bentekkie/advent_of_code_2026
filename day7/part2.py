from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import lsqr

script_dir = Path(__file__).resolve().parent

var_list = []
var_idx = {}

with open(script_dir / "input.txt") as f:
    lines = list(f.readlines())

for line in lines:
    var, rest = line.strip().split(" is ")
    if var not in var_list:
        var_list.append(var)
        var_idx[var] = len(var_list) - 1
    var_id = var_idx[var]
    if "between" in rest:
        a, b = rest.replace("between", "").strip().split(" and ")
        if a not in var_list:
            var_list.append(a)
            var_idx[a] = len(var_list) - 1
        if b not in var_list:
            var_list.append(b)
            var_idx[b] = len(var_list) - 1
    elif "at" in rest:
        # Avoid adding literal coordinate numbers to var_list
        pass
    else:
        coords, rel = rest.strip().split(" from ")
        if rel not in var_list:
            var_list.append(rel)
            var_idx[rel] = len(var_list) - 1

row = []
col = []
data = []
bs = np.zeros(len(lines), dtype=np.complex64)

for i, line in enumerate(lines):
    var, rest = line.strip().split(" is ")
    var_id = var_idx[var]
    if "between" in rest:
        a, b = rest.replace("between", "").strip().split(" and ")
        # var = (a + b) / 2 => -2*var + a + b = 0
        row.append(i)
        col.append(var_id)
        data.append(-2)
        row.append(i)
        col.append(var_idx[a])
        data.append(1)
        row.append(i)
        col.append(var_idx[b])
        data.append(1)
    elif "at" in rest:
        a, b = rest.replace("at", "").strip().split(",")
        row.append(i)
        col.append(var_id)
        data.append(1)
        bs[i] = int(a) + int(b) * 1j
    else:
        coords, rel = rest.strip().split(" from ")
        x, y = coords.strip().split(",")
        row.append(i)
        col.append(var_id)
        data.append(1)
        bs[i] = int(x) + int(y) * 1j
        row.append(i)
        col.append(var_idx[rel])
        data.append(-1)

eqs = csr_matrix((data, (row, col)), shape=(len(lines), len(var_list)))

# Using lsqr with high accuracy to solve integer system from sparse matrix
sol_real = lsqr(eqs, bs.real, atol=1e-12, btol=1e-12)[0]
sol_imag = lsqr(eqs, bs.imag, atol=1e-12, btol=1e-12)[0]

val_real = sol_real[var_idx["X"]]
val_imag = sol_imag[var_idx["X"]]
print(f"Part 2: {round(val_real)},{round(val_imag)}")
