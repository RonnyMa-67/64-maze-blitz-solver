"""Fastest exact maze solver (Python 3.13, stdlib only).

Entry for make.fun "64-Maze Blitz: Fastest Python Solver Wins".

Reads one batch from /input/<id>.in and writes the answers to
/output/<id>.out. Standard input is closed and standard output is not read.

Input format: first line T (1..64); each maze starts with "R C"
(2 <= R, C <= 120), then R lines of C characters: '.' open, '#' wall,
'S' start, 'E' exit. Output: T lines, one per maze in input order, the
minimum number of 4-directional steps from S to E, or -1 if unreachable.

Method: one level-synchronous breadth-first search per maze, over a flat
grid padded with a one-cell wall border so neighbour checks need no
bounds tests. Walls and visited cells live in a single bytearray built
with one C-level translate, so each neighbour costs one lookup; the four
neighbours are unrolled and the search stops the moment E is generated.
A maze with no interior walls is answered by Manhattan distance without
any search, and a start or exit walled in on all four sides is answered
-1 up front. Exact integers throughout; S or E missing is answered -1.

A bidirectional BFS was tried and dropped: it was slower on every
structured worst case (barrier, split halves, winding corridor) because
both sides explore large regions plus per-cell overhead, while the
single search wins there and the random-maze cases are far from the cap
either way.
"""

import os

WALL = 35  # ord('#')
# translate table: '#' -> 1 (blocked), every other byte -> 0 (open).
_TO_BLOCKED = bytes([0] * WALL + [1] + [0] * (256 - WALL - 1))


def solve_maze(rows, r_count, c_count):
    """Minimum S->E steps for one maze, or -1. rows: list of bytes."""
    w = c_count + 2
    # Padded flat grid: border of walls, rows copied in with slice assigns.
    grid = bytearray(b"#" * ((r_count + 2) * w))
    for r in range(r_count):
        base = (r + 1) * w + 1
        grid[base:base + c_count] = rows[r]
    grid = bytes(grid)

    s = grid.find(b"S")
    e = grid.find(b"E")
    if s < 0 or e < 0:
        return -1

    # No interior walls: shortest path is Manhattan distance.
    if grid.count(b"#") == (r_count + 2) * w - r_count * c_count:
        sr, sc = divmod(s, w)
        er, ec = divmod(e, w)
        d = sr - er
        if d < 0:
            d = -d
        d2 = sc - ec
        if d2 < 0:
            d2 = -d2
        return d + d2

    # Walled in on all four sides (and not next to the other endpoint,
    # which is not a wall): unreachable without any search.
    if grid[s - 1] == WALL and grid[s + 1] == WALL \
            and grid[s - w] == WALL and grid[s + w] == WALL:
        return -1
    if grid[e - 1] == WALL and grid[e + 1] == WALL \
            and grid[e - w] == WALL and grid[e + w] == WALL:
        return -1

    # One bytearray holds walls and visited cells together.
    blocked = bytearray(grid).translate(_TO_BLOCKED)
    blocked[s] = 1
    q = [s]
    qapp = q.append
    head = 0
    end = 1
    d = 0
    while head < len(q):
        while head < end:
            u = q[head]
            head += 1
            v = u - 1
            if not blocked[v]:
                if v == e:
                    return d + 1
                blocked[v] = 1
                qapp(v)
            v = u + 1
            if not blocked[v]:
                if v == e:
                    return d + 1
                blocked[v] = 1
                qapp(v)
            v = u - w
            if not blocked[v]:
                if v == e:
                    return d + 1
                blocked[v] = 1
                qapp(v)
            v = u + w
            if not blocked[v]:
                if v == e:
                    return d + 1
                blocked[v] = 1
                qapp(v)
        d += 1
        end = len(q)
    return -1


def main():
    in_dir = "/input"
    out_dir = "/output"
    names = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))
    name = names[0]
    stem = name[:-3]
    with open(os.path.join(in_dir, name), "rb") as f:
        toks = f.read().split()

    t = int(toks[0])
    idx = 1
    ans = []
    for _ in range(t):
        r_count = int(toks[idx])
        c_count = int(toks[idx + 1])
        idx += 2
        rows = toks[idx:idx + r_count]
        idx += r_count
        ans.append(str(solve_maze(rows, r_count, c_count)))

    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, stem + ".out"), "wb") as f:
        f.write(("\n".join(ans) + "\n").encode())


if __name__ == "__main__":
    main()
