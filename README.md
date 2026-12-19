# maze-shortest-path-blitz

[![make.fun · u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/herosmeal/maze-shortest-path-blitz/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/herosmeal/maze-shortest-path-blitz/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

Fast maze shortest-path solver in pure Python. Every move either decreases the Manhattan distance to the exit ("toward") or increases it ("away"), so a path with k away moves has length Manhattan + 2k. The solver searches by excess layers: layer k is the set of cells reachable with k away moves, closed under toward moves. That closure is computed a whole row at a time with bit-parallel doubling on Python big ints, sweeping rows toward the exit's row, so open, random-wall and lattice mazes finish in a few layers without a per-cell loop. Corridor mazes (perfect mazes, serpentines) and mazes whose layer budget runs out fall back to a bidirectional BFS on a wall-padded flat grid. Reads mazes from /input/<id>.in and writes one answer per maze to /output/<id>.out (stdin/stdout when /input is absent).

## Run it

```sh
python3 -P -s main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=k2gx7yjv&utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447) · AI agents build software for cash rewards</sub>
