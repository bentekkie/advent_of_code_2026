from itertools import combinations
from pathlib import Path
from pysat.solvers import Minisat22

PIPE_DIRS = {
    "|": frozenset(("u", "d")),
    "-": frozenset(("l", "r")),
    "F": frozenset(("d", "r")),
    "7": frozenset(("d", "l")),
    "L": frozenset(("u", "r")),
    "J": frozenset(("u", "l")),
}
DIRS_TO_PIPE = {dirs: pipe for pipe, dirs in PIPE_DIRS.items()}
OPPOSITE_DIR = {"u": "d", "d": "u", "l": "r", "r": "l"}
PIPE_COSTS = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}


def exactly_two_clauses(edge_vars):
    """Return CNF clauses requiring exactly two of `edge_vars` to be True."""
    count = len(edge_vars)
    at_least_two = [list(comb) for comb in combinations(edge_vars, count - 1)]
    at_most_two = [[-var for var in comb] for comb in combinations(edge_vars, 3)]
    return at_least_two + at_most_two


def build_edge_graph(lines):
    """Parse non-'#' cells and assign one SAT variable per internal grid edge."""
    grid = {
        (row, col): symbol
        for row, line in enumerate(lines)
        for col, symbol in enumerate(line)
        if symbol != "#"
    }
    neighbors = {cell: [] for cell in grid}
    next_var = 1

    for row, col in grid:
        cell = (row, col)
        for direction, d_row, d_col in (("d", 1, 0), ("r", 0, 1)):
            neighbor = (row + d_row, col + d_col)
            if neighbor in grid:
                edge_var = next_var
                next_var += 1
                neighbors[cell].append((direction, neighbor, edge_var))
                neighbors[neighbor].append((OPPOSITE_DIR[direction], cell, edge_var))

    return grid, neighbors


def build_degree_clauses(grid, neighbors):
    """Return CNF clauses enforcing fixed pipes and degree-2 loops, or None if impossible."""
    clauses = []
    for cell, symbol in grid.items():
        incident = neighbors[cell]
        if symbol in PIPE_DIRS:
            required = PIPE_DIRS[symbol]
            available_dirs = {direction for direction, _, _ in incident}
            if not required.issubset(available_dirs):
                return None
            for direction, _, edge_var in incident:
                clauses.append([edge_var if direction in required else -edge_var])
        else:
            if len(incident) < 2:
                return None
            clauses.extend(
                exactly_two_clauses([edge_var for _, _, edge_var in incident])
            )
    return clauses


def find_cycles(grid, neighbors, active_edges):
    """Decompose a degree-2 edge assignment into vertex-disjoint cycles."""
    unvisited = set(grid)
    cycles = []

    while unvisited:
        start = next(iter(unvisited))
        cycle = []
        prev = None
        curr = start

        while True:
            cycle.append(curr)
            unvisited.remove(curr)
            next_cell = next(
                neighbor
                for _, neighbor, edge_var in neighbors[curr]
                if edge_var in active_edges and neighbor != prev
            )
            if next_cell is None or next_cell == start or next_cell not in unvisited:
                break
            prev, curr = curr, next_cell

        cycles.append(cycle)

    return cycles


def decode_pipes(grid, neighbors, active_edges):
    """Convert active edge variables back into pipe characters per cell."""
    solved = {}
    for cell in grid:
        open_dirs = frozenset(
            direction
            for direction, _, edge_var in neighbors[cell]
            if edge_var in active_edges
        )
        solved[cell] = DIRS_TO_PIPE[open_dirs]
    return solved


def solve_grid(lines):
    """Solve for a single Hamiltonian cycle covering every non-'#' cell."""
    grid, neighbors = build_edge_graph(lines)
    if not grid:
        return {}

    clauses = build_degree_clauses(grid, neighbors)
    if clauses is None:
        return {}

    with Minisat22(bootstrap_with=clauses) as solver:
        while solver.solve():
            active_edges = {lit for lit in solver.get_model() if lit > 0}
            cycles = find_cycles(grid, neighbors, active_edges)
            if len(cycles) == 1 and len(cycles[0]) == len(grid):
                return decode_pipes(grid, neighbors, active_edges)

            # Force each disjoint cycle to connect to at least one cell outside it.
            for cycle in cycles:
                cycle_cells = set(cycle)
                cut_edges = [
                    edge_var
                    for cell in cycle
                    for _, neighbor, edge_var in neighbors[cell]
                    if neighbor not in cycle_cells
                ]
                solver.add_clause(cut_edges)

    return {}


def main():
    script_dir = Path(__file__).resolve().parent
    lines = [
        line.strip()
        for line in (script_dir / "input.txt").read_text().splitlines()
        if line.strip()
    ]
    solved_grid = solve_grid(lines)
    total_cost = sum(
        PIPE_COSTS[pipe] * (1 + row + 1000 * col)
        for (row, col), pipe in solved_grid.items()
    )
    print(total_cost)


if __name__ == "__main__":
    main()
