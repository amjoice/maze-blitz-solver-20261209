import os
import sys

# 64-Maze Blitz: exact shortest-path solver for batches of grid mazes.
# Grading contract (program/v1): read the single file in /input, write
# answers to /output/<same basename>.out. Standard input is only a
# fallback for the listing's sample check; grading never uses it.
#
# Speed strategy: bidirectional BFS over a flat grid padded with walls.
# Visited state for both search sides lives in one bytearray (0 = open,
# 1 = reached from S, 2 = reached from E, 3 = wall), so the hot loop
# costs a single lookup per neighbour; a signed depth array is read only
# when the two sides meet, which yields the exact shortest path. A
# Manhattan-distance lower bound lets the search stop the moment it is
# met. Pure 1-wide corridors are the one shape where the bidirectional
# bookkeeping costs more than it saves, so a short probe (120 levels) of
# the search falls back to a plain single-sided BFS when the frontier
# stays tiny throughout.

# Translate table for the padded grid bytes: '.' -> 0, 'S' -> 1,
# 'E' -> 2, anything else (incl. '#') -> 3.
_TAB = bytearray([3]) * 256
_TAB[46] = 0  # '.'
_TAB[83] = 1  # 'S'
_TAB[69] = 2  # 'E'
_TAB = bytes(_TAB)

INF = 1 << 30

# Corridor probe: how many combined search levels to watch, and the
# widest frontier that still counts as corridor-like. A 1-wide corridor
# keeps a frontier of 1-2 cells forever; a branching maze widens well
# past this within 60 levels per side.
PROBE_LEVELS = 200
PROBE_CAP = 6


def _padded_grid(rows, C):
    """Flat grid, one wall cell of padding all round. Returns (bytearray, width)."""
    W = C + 2
    pad = b'#' * W
    body = b'##'.join(rows)
    return bytearray(pad + b'#' + body + b'#' + pad), W


def _solve_plain(g, W, s):
    """Single-sided level BFS. g is the padded grid (walls 35); returns steps or -1."""
    wall = 35
    ex = 69
    g[s] = wall
    front = [s]
    dist = 0
    while front:
        dist += 1
        nxt = []
        ap = nxt.append
        for p in front:
            q = p - 1
            v = g[q]
            if v != wall:
                if v == ex:
                    return dist
                g[q] = wall
                ap(q)
            q = p + 1
            v = g[q]
            if v != wall:
                if v == ex:
                    return dist
                g[q] = wall
                ap(q)
            q = p - W
            v = g[q]
            if v != wall:
                if v == ex:
                    return dist
                g[q] = wall
                ap(q)
            q = p + W
            v = g[q]
            if v != wall:
                if v == ex:
                    return dist
                g[q] = wall
                ap(q)
        front = nxt
    return -1


def _solve_bi(vis, W, s, e, manh):
    """Bidirectional level BFS. vis is the translated grid (0/1/2/3).
    Returns (answer, restart): restart is True when the probe found a
    corridor-like maze that plain BFS solves faster."""
    dep = [0] * len(vis)
    dep[s] = 1
    dep[e] = -1
    fa = [s]
    fb = [e]
    da = 0
    db = 0
    best = INF
    levels = 0
    widest = 0
    while fa and fb:
        if len(fa) <= len(fb):
            da += 1
            if da + db >= best:
                break
            nxt = []
            ap = nxt.append
            nd = da + 1
            for p in fa:
                q = p - 1
                t = vis[q]
                if t == 0:
                    vis[q] = 1
                    dep[q] = nd
                    ap(q)
                elif t == 2:
                    cand = da - dep[q] - 1
                    if cand < best:
                        best = cand
                        if best == manh:
                            return best, False
                q = p + 1
                t = vis[q]
                if t == 0:
                    vis[q] = 1
                    dep[q] = nd
                    ap(q)
                elif t == 2:
                    cand = da - dep[q] - 1
                    if cand < best:
                        best = cand
                        if best == manh:
                            return best, False
                q = p - W
                t = vis[q]
                if t == 0:
                    vis[q] = 1
                    dep[q] = nd
                    ap(q)
                elif t == 2:
                    cand = da - dep[q] - 1
                    if cand < best:
                        best = cand
                        if best == manh:
                            return best, False
                q = p + W
                t = vis[q]
                if t == 0:
                    vis[q] = 1
                    dep[q] = nd
                    ap(q)
                elif t == 2:
                    cand = da - dep[q] - 1
                    if cand < best:
                        best = cand
                        if best == manh:
                            return best, False
            fa = nxt
        else:
            db += 1
            if da + db >= best:
                break
            nxt = []
            ap = nxt.append
            nd = -(db + 1)
            for p in fb:
                q = p - 1
                t = vis[q]
                if t == 0:
                    vis[q] = 2
                    dep[q] = nd
                    ap(q)
                elif t == 1:
                    cand = db + dep[q] - 1
                    if cand < best:
                        best = cand
                        if best == manh:
                            return best, False
                q = p + 1
                t = vis[q]
                if t == 0:
                    vis[q] = 2
                    dep[q] = nd
                    ap(q)
                elif t == 1:
                    cand = db + dep[q] - 1
                    if cand < best:
                        best = cand
                        if best == manh:
                            return best, False
                q = p - W
                t = vis[q]
                if t == 0:
                    vis[q] = 2
                    dep[q] = nd
                    ap(q)
                elif t == 1:
                    cand = db + dep[q] - 1
                    if cand < best:
                        best = cand
                        if best == manh:
                            return best, False
                q = p + W
                t = vis[q]
                if t == 0:
                    vis[q] = 2
                    dep[q] = nd
                    ap(q)
                elif t == 1:
                    cand = db + dep[q] - 1
                    if cand < best:
                        best = cand
                        if best == manh:
                            return best, False
            fb = nxt
        levels += 1
        if len(fa) > widest:
            widest = len(fa)
        if len(fb) > widest:
            widest = len(fb)
        if levels >= PROBE_LEVELS and widest <= PROBE_CAP and best == INF:
            return -1, True
    return (best if best != INF else -1), False


def solve_maze(rows, R, C):
    """rows: list of R bytes objects, each C chars. Returns min steps or -1."""
    g, W = _padded_grid(rows, C)
    vis = g.translate(_TAB)
    s = vis.find(1)
    e = vis.find(2)
    sr, sc = divmod(s, W)
    er, ec = divmod(e, W)
    manh = abs(sr - er) + abs(sc - ec)
    ans, restart = _solve_bi(vis, W, s, e, manh)
    if restart:
        return _solve_plain(g, W, s)
    return ans


def solve_all(data):
    lines = data.split(b'\n')
    n = len(lines)
    i = 0
    # First non-empty line: T.
    while i < n and not lines[i]:
        i += 1
    t = int(lines[i])
    i += 1
    out = []
    ap = out.append
    for _ in range(t):
        while i < n and not lines[i]:
            i += 1
        parts = lines[i].split()
        r = int(parts[0])
        c = int(parts[1])
        i += 1
        rows = lines[i:i + r]
        i += r
        ap(str(solve_maze(rows, r, c)))
    return '\n'.join(out) + '\n'


def main():
    in_path = None
    out_path = None
    try:
        names = os.listdir('/input')
        if names:
            name = names[0]
            in_path = '/input/' + name
            base = name[:-3] if name.endswith('.in') else name
            out_path = '/output/' + base + '.out'
    except OSError:
        in_path = None
    if in_path is not None:
        with open(in_path, 'rb') as f:
            data = f.read()
        result = solve_all(data)
        os.makedirs('/output', exist_ok=True)
        with open(out_path, 'wb') as f:
            f.write(result.encode())
    else:
        data = sys.stdin.buffer.read()
        sys.stdout.write(solve_all(data))


if __name__ == '__main__':
    main()
