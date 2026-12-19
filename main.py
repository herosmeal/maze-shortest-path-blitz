"""Fastest maze shortest-path solver.

For each maze we first try an excess-layer search: every move either
decreases the Manhattan distance to E ("toward") or increases it
("away"), so a path with k away moves has length Manhattan + 2k.
Layer k is the set of cells reachable with k away moves, closed under
toward moves.  The closure is computed for a whole row at a time with
bit-parallel doubling (Kogge-Stone style) on Python big ints, sweeping
rows toward E's row, so a layer costs O(rows * log cols) big-int ops
instead of a per-cell loop.  Open, random-wall and lattice mazes have
small k and finish in a few layers.  Corridor mazes (wall share above
0.46, e.g. perfect mazes and serpentines) and any maze whose layer
budget runs out fall back to a bidirectional cell BFS on a
wall-padded grid.
"""
# Layer search: paths are grouped by their count of away moves.
import os
import sys

_BITS = bytes.maketrans(b"#.SE", b"0111")
_VIS = bytes(3 if i == 35 else 0 for i in range(256))


def _layers(lines, rows, cols, sr, sc, er, ec, max_k):
    """Return the answer if found within max_k away moves, else None.

    Returns -1 if the reachable region is exhausted (no path).
    """
    open_rows = [int(line.translate(_BITS)[::-1], 2) for line in lines]
    left_open = [o & ((1 << (ec + 1)) - 1) for o in open_rows]
    right_open = [o & ~((1 << ec) - 1) for o in open_rows]
    left_of = (1 << ec) - 1
    right_of = ~((1 << (ec + 1)) - 1)
    shifts = []
    sh = 1
    while sh < cols:
        shifts.append(sh)
        sh <<= 1
    seeds = [0] * rows
    seeds[sr] = 1 << sc
    cum = [0] * rows
    manhattan = abs(er - sr) + abs(ec - sc)
    for k in range(max_k + 1):
        reach = [0] * rows
        prev = 0
        for r in range(er):
            seed = seeds[r] | prev
            if seed:
                ol = left_open[r]
                x = seed & ol
                m = ol
                for sh in shifts:
                    if x == ol or not m:
                        break
                    x |= (x << sh) & m
                    m &= m << sh
                orr = right_open[r]
                y = seed & orr
                m = orr
                for sh in shifts:
                    if y == orr or not m:
                        break
                    y |= (y >> sh) & m
                    m &= m >> sh
                prev = x | y
            else:
                prev = 0
            reach[r] = prev
        above = prev
        prev = 0
        for r in range(rows - 1, er, -1):
            seed = seeds[r] | prev
            if seed:
                ol = left_open[r]
                x = seed & ol
                m = ol
                for sh in shifts:
                    if x == ol or not m:
                        break
                    x |= (x << sh) & m
                    m &= m << sh
                orr = right_open[r]
                y = seed & orr
                m = orr
                for sh in shifts:
                    if y == orr or not m:
                        break
                    y |= (y >> sh) & m
                    m &= m >> sh
                prev = x | y
            else:
                prev = 0
            reach[r] = prev
        seed = seeds[er] | above | prev
        if seed:
            ol = left_open[er]
            x = seed & ol
            m = ol
            for sh in shifts:
                if x == ol or not m:
                    break
                x |= (x << sh) & m
                m &= m << sh
            orr = right_open[er]
            y = seed & orr
            m = orr
            for sh in shifts:
                if y == orr or not m:
                    break
                y |= (y >> sh) & m
                m &= m >> sh
            reach[er] = x | y
        if (reach[er] >> ec) & 1:
            return manhattan + 2 * k
        if k == max_k:
            return None
        new = [0] * rows
        any_new = False
        for r in range(rows):
            rc = reach[r]
            cum[r] |= rc
            t = ((rc & left_of) >> 1) | ((rc & right_of) << 1)
            if (rc >> ec) & 1:
                if ec:
                    t |= 1 << (ec - 1)
                t |= 1 << (ec + 1)
            if r < er - 1:
                t |= reach[r + 1]
            elif r == er - 1:
                t |= reach[er]
            if r > er + 1:
                t |= reach[r - 1]
            elif r == er + 1:
                t |= reach[er]
            t &= open_rows[r] & ~cum[r]
            new[r] = t
            any_new = any_new or bool(t)
        if not any_new:
            return -1
        seeds = new
    return None


def _bfs(lines, cols, sr, sc, er, ec):
    """Bidirectional BFS on a wall-padded flat grid."""
    width = cols + 2
    padded = b"#" * width + b"#" + b"##".join(lines) + b"#" + b"#" * width
    vis = bytearray(padded.translate(_VIS))
    start = (sr + 1) * width + sc + 1
    goal = (er + 1) * width + ec + 1
    vis[start] = 1
    vis[goal] = 2
    front_a = [start]
    front_b = [goal]
    dist_a = 0
    dist_b = 0
    while front_a and front_b:
        if len(front_a) <= len(front_b):
            dist_a += 1
            nxt = []
            append = nxt.append
            for i in front_a:
                nb = i - 1
                v = vis[nb]
                if v == 0:
                    vis[nb] = 1
                    append(nb)
                elif v == 2:
                    return dist_a + dist_b
                nb = i + 1
                v = vis[nb]
                if v == 0:
                    vis[nb] = 1
                    append(nb)
                elif v == 2:
                    return dist_a + dist_b
                nb = i - width
                v = vis[nb]
                if v == 0:
                    vis[nb] = 1
                    append(nb)
                elif v == 2:
                    return dist_a + dist_b
                nb = i + width
                v = vis[nb]
                if v == 0:
                    vis[nb] = 1
                    append(nb)
                elif v == 2:
                    return dist_a + dist_b
            front_a = nxt
        else:
            dist_b += 1
            nxt = []
            append = nxt.append
            for i in front_b:
                nb = i - 1
                v = vis[nb]
                if v == 0:
                    vis[nb] = 2
                    append(nb)
                elif v == 1:
                    return dist_a + dist_b
                nb = i + 1
                v = vis[nb]
                if v == 0:
                    vis[nb] = 2
                    append(nb)
                elif v == 1:
                    return dist_a + dist_b
                nb = i - width
                v = vis[nb]
                if v == 0:
                    vis[nb] = 2
                    append(nb)
                elif v == 1:
                    return dist_a + dist_b
                nb = i + width
                v = vis[nb]
                if v == 0:
                    vis[nb] = 2
                    append(nb)
                elif v == 1:
                    return dist_a + dist_b
            front_b = nxt
    return -1


def solve_maze(maze):
    lines = maze.split(b"\n")
    cols = len(lines[0])
    rows = len(lines)
    flat = maze.replace(b"\n", b"")
    sr, sc = divmod(flat.find(83), cols)
    er, ec = divmod(flat.find(69), cols)
    cells = rows * cols
    if cells >= 4000 and rows >= 2 and cols >= 2 and rows <= 3000:
        walls = maze.count(b"#")
        if walls * 100 <= cells * 46:
            # Budget the layer search at roughly 60% of the estimated
            # BFS cost so a miss cannot cost much more than BFS alone.
            open_cells = cells - walls
            bfs_est = open_cells * 0.00035
            init_est = rows * 0.0015 + cells * 0.000004
            layer_est = rows * (0.0008 + cols * 0.0000016)
            aspect = max(rows, cols) / min(rows, cols)
            budget = 0.6 if aspect <= 4 else 0.3 if aspect <= 8 else 0.15
            max_k = int((budget * bfs_est - init_est) / layer_est)
            if max_k >= 0:
                if max_k > 48:
                    max_k = 48
                ans = _layers(lines, rows, cols, sr, sc, er, ec, max_k)
                if ans is not None:
                    return ans
    return _bfs(lines, cols, sr, sc, er, ec)


def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join("/input", name), "rb") as fh:
            data = fh.read()
        out_path = os.path.join("/output", name.rsplit(".", 1)[0] + ".out")
    else:
        data = sys.stdin.buffer.read()
        out_path = None
    answers = [str(solve_maze(maze)) for maze in data.rstrip(b"\n").split(b"\n\n")]
    text = "\n".join(answers) + "\n"
    if out_path is not None:
        with open(out_path, "w") as fh:
            fh.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
