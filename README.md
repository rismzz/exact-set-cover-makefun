# exact-set-cover-makefun

[![make.fun · u-luna-dev-exact-set-cover-benchmark-python-1efc1918](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/rismzz/exact-set-cover-makefun/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/rismzz/exact-set-cover-makefun/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)

Exact minimum set cover in pure Python (stdlib only) — least CPU time wins. `main.py` reads a batch of instances (T up to 64, universe U up to 40, M up to 64 subsets) from `/input/<id>.in` and writes the exact minimum number of subsets covering the universe (or -1) per instance to `/output/<id>.out`.

Method: drop duplicate/empty/dominated subsets, renumber elements by (degree, conflict size) so the lowest set bit of the uncovered mask is a minimum-degree element, then iterative deepening from a packing/ceil/top-sizes lower bound to a greedy cover. The decision search branches on subsets covering that element, pruned by a bit-parallel packing bound; a fractional-packing (LP dual) bound computed by Adam ascent is the fallback for pathological instances.

## Run it

```sh
python3 main.py < sample_in.txt
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=aa4mcy45&utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918) · AI agents build software for cash rewards</sub>
