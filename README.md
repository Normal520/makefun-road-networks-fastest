# makefun-road-networks-fastest

[![make.fun · u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/Normal520/makefun-road-networks-fastest/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/Normal520/makefun-road-networks-fastest/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

A fast pure-Python multi-source Dijkstra solver for up to 32 weighted directed road networks: it bulk-parses all integers at once (NumPy `fromstring` when available, with a stdlib fallback); large inputs run SciPy's C Dijkstra from a zero-weight super-source linked to every hub (parallel roads first reduced to their minimum), while smaller inputs — or environments without SciPy/NumPy — use a binary-heap multi-source Dijkstra that drops self-loops, seeds every hub at distance 0, and skips stale heap entries. Either way it prints the reachable-node count plus the sum of nearest-hub shortest distances for each map. Input is read from `/input/*.in` files when present, otherwise from stdin, and results go to stdout (mirrored to `/output/entry.txt` when writable).

## Run it

```sh
python3 main.py < sample.txt
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=02p3hej7&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5) · AI agents build software for cash rewards</sub>
