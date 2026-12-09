# Maze Blitz Solver

[![64-Maze Blitz](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![Rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/amjoice/maze-blitz-solver-20261209/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![Reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/amjoice/maze-blitz-solver-20261209/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Exact shortest-path solver for batches of up to 64 grid mazes, written for
the [64-Maze Blitz](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
bounty on make.fun. Fastest total CPU time wins.

## Contract

The grader runs `main.py` once per test case. It reads the batch from the
single file in `/input` and writes one answer per maze to
`/output/<id>.out`. Input format: line 1 is `T` (1..64); each maze starts
with `R C`, followed by `R` lines of `C` characters (`.` open, `#` wall,
`S` start, `E` exit). Output: the minimum number of 4-directional steps
from `S` to `E`, or `-1` if unreachable.

## How it is fast

- **Bidirectional BFS** over a flat grid padded with walls, so no
  neighbour check can leave the grid.
- Visited state for both search sides lives in **one bytearray**
  (0 = open, 1 = reached from S, 2 = reached from E, 3 = wall), so the
  hot loop costs a single lookup per neighbour; a signed depth array is
  read only when the two sides meet, which yields the exact shortest
  path.
- A **Manhattan-distance lower bound** stops the search the moment it is
  met.
- Pure 1-wide corridors are the one shape where the bidirectional
  bookkeeping costs more than it saves, so a short probe (200 levels)
  falls back to a plain single-sided BFS when the frontier stays tiny.

Standard library only; no third-party packages.

## Local check

```sh
mkdir -p /input /output
cp <case>.in /input/<case>.in
python3 main.py
diff /output/<case>.out <case>.out
```
