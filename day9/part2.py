from collections import deque
from itertools import combinations
from pathlib import Path
from pysat.solvers import Minisat22


DIRS = {
    "|": {"u", "d"},
    "-": {"l", "r"},
    "F": {"d", "r"},
    "7": {"d", "l"},
    "L": {"u", "r"},
    "J": {"u", "l"},
}
DIR_TO_SYM = {"".join(sorted(v)): k for k, v in DIRS.items()}
COST = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}


def exactly_k_clauses(literals, k):
    """Return CNF clauses enforcing that exactly k literals are True."""
    m = len(literals)
    clauses = []
    if k > 0:
        for comb in combinations(literals, m - k + 1):
            clauses.append(list(comb))
    if k < m:
        for comb in combinations(literals, k + 1):
            clauses.append([-x for x in comb])
    return clauses


def build_edge_graph(lines):
    """Build non-'#' cells and one undirected edge variable per valid neighbor pair."""
    rows = len(lines)
    cols = len(lines[0]) if rows else 0
    cell_id = [[-1] * cols for _ in range(rows)]
    cells = []
    for r, row in enumerate(lines):
        for c, ch in enumerate(row):
            if ch != "#":
                cell_id[r][c] = len(cells)
                cells.append((r, c))

    n = len(cells)
    inc = [[] for _ in range(n)]
    edges = []
    for u, (r, c) in enumerate(cells):
        if r + 1 < rows and cell_id[r + 1][c] != -1:
            v = cell_id[r + 1][c]
            eid = len(edges) + 1
            edges.append((u, v))
            inc[u].append((eid, "d", v))
            inc[v].append((eid, "u", u))
        if c + 1 < cols and cell_id[r][c + 1] != -1:
            v = cell_id[r][c + 1]
            eid = len(edges) + 1
            edges.append((u, v))
            inc[u].append((eid, "r", v))
            inc[v].append((eid, "l", u))

    return cells, inc, edges


def propagate_forced_edges(lines, cells, inc, edges):
    """Fix pipe edges and propagate deterministic degree-2 constraints."""
    n = len(cells)
    edge_val = [None] * (len(edges) + 1)
    q = deque()
    inq = bytearray(n)

    def set_edge(eid, val):
        cur = edge_val[eid]
        if cur is not None:
            return cur == val
        edge_val[eid] = val
        a, b = edges[eid - 1]
        for w in (a, b):
            if not inq[w]:
                q.append(w)
                inq[w] = 1
        return True

    for u, (r, c) in enumerate(cells):
        ch = lines[r][c]
        if ch in DIRS:
            req = DIRS[ch]
            if len({d for _, d, _ in inc[u]} & req) != 2:
                return None
            for eid, d, _ in inc[u]:
                if not set_edge(eid, d in req):
                    return None
        elif len(inc[u]) < 2:
            return None
        elif len(inc[u]) == 2 and not inq[u]:
            q.append(u)
            inq[u] = 1

    while q:
        u = q.popleft()
        inq[u] = 0
        trues = 0
        unk = []
        for eid, _, _ in inc[u]:
            val = edge_val[eid]
            if val is True:
                trues += 1
            elif val is None:
                unk.append(eid)
        need = 2 - trues
        if need < 0 or need > len(unk):
            return None
        if unk and (need == 0 or need == len(unk)):
            val = need == len(unk)
            for eid in unk:
                if not set_edge(eid, val):
                    return None

    return edge_val


def find_cycles(n, base_adj, unk_inc, truth):
    """Decompose the current degree-2 assignment into vertex-disjoint cycles."""
    adj0 = [-1] * n
    adj1 = [-1] * n
    for u in range(n):
        fixed = base_adj[u]
        if len(fixed) == 2:
            adj0[u], adj1[u] = fixed[0], fixed[1]
        elif len(fixed) == 1:
            adj0[u] = fixed[0]
            for sv, v in unk_inc[u]:
                if truth[sv]:
                    adj1[u] = v
                    break
        else:
            for sv, v in unk_inc[u]:
                if truth[sv]:
                    if adj0[u] == -1:
                        adj0[u] = v
                    else:
                        adj1[u] = v
                        break

    visited = bytearray(n)
    cycles = []
    for start in range(n):
        if visited[start]:
            continue
        cyc = []
        prev = -1
        curr = start
        while True:
            visited[curr] = 1
            cyc.append(curr)
            nxt = adj0[curr]
            if nxt == prev:
                nxt = adj1[curr]
            if nxt == start or nxt == -1 or visited[nxt]:
                break
            prev, curr = curr, nxt
        cycles.append(cyc)
    return cycles


def solve_grid(lines):
    """Solve for a single Hamiltonian cycle over all non-'#' grid cells."""
    cells, inc, edges = build_edge_graph(lines)
    n = len(cells)
    if n == 0:
        return {}

    edge_val = propagate_forced_edges(lines, cells, inc, edges)
    if edge_val is None:
        return {}

    sat_id = [0] * (len(edges) + 1)
    nvars = 0
    for eid in range(1, len(edges) + 1):
        if edge_val[eid] is None:
            nvars += 1
            sat_id[eid] = nvars

    clauses = []
    unk_inc = [[] for _ in range(n)]
    base_adj = [[] for _ in range(n)]
    for u in range(n):
        trues = 0
        unk_vars = []
        for eid, _, v in inc[u]:
            val = edge_val[eid]
            if val is True:
                trues += 1
                base_adj[u].append(v)
            elif val is None:
                sv = sat_id[eid]
                unk_vars.append(sv)
                unk_inc[u].append((sv, v))
        if unk_vars:
            clauses.extend(exactly_k_clauses(unk_vars, 2 - trues))

    solved_truth = None
    with Minisat22(bootstrap_with=clauses) as solver:
        while solver.solve():
            print("Solving...")
            truth = bytearray(nvars + 1)
            for v in solver.get_model():
                if v > 0:
                    truth[v] = 1

            cycles = find_cycles(n, base_adj, unk_inc, truth)
            if len(cycles) == 1 and len(cycles[0]) == n:
                solved_truth = truth
                break

            # Require each disjoint cycle to use at least one edge crossing out of it.
            in_cyc = bytearray(n)
            for cyc in cycles:
                for u in cyc:
                    in_cyc[u] = 1
                cut = [sv for u in cyc for sv, v in unk_inc[u] if not in_cyc[v]]
                for u in cyc:
                    in_cyc[u] = 0
                solver.add_clause(cut)

    if solved_truth is None:
        return {}

    solved_grid = {}
    for u, pos in enumerate(cells):
        open_dirs = [
            d
            for eid, d, _ in inc[u]
            if (
                edge_val[eid]
                if edge_val[eid] is not None
                else solved_truth[sat_id[eid]]
            )
        ]
        solved_grid[pos] = DIR_TO_SYM["".join(sorted(open_dirs))]
    return solved_grid


if __name__ == "__main__":
    script_dir = Path(__file__).resolve().parent
    input_lines = [
        line.strip()
        for line in (script_dir / "input.txt").read_text().splitlines()
        if line.strip()
    ]
    solved_grid = solve_grid(input_lines)
    tc = sum(COST[ch] * (1 + r + 1000 * c) for (r, c), ch in solved_grid.items())
    print(tc)
