#!/usr/bin/env python3
"""Fast multi-source Dijkstra for up to 32 weighted directed road networks.

Input (stdin, or every /input/*.in file in sorted order):
    T
    For each map:  N M S / S hub indices / M lines "u v w"
Output, one line per map:  <reachable count> <sum of nearest-hub distances>
"""
import sys
import os
from heapq import heappush, heappop

INF = 1 << 62


def solve_one(it, out):
    """Consume one map from integer iterator `it`, append result line."""
    try:
        n = next(it)
    except StopIteration:
        return False
    m = next(it)
    s = next(it)
    hubs = [next(it) for _ in range(s)]

    adj = [[] for _ in range(n)]
    for _ in range(m):
        u = next(it)
        v = next(it)
        w = next(it)
        if u != v and 0 <= u < n and 0 <= v < n:
            adj[u].append((v, w))

    dist = [INF] * n
    heap = []
    push = heappush
    for h in hubs:
        if 0 <= h < n and dist[h] != 0:
            dist[h] = 0
            push(heap, (0, h))

    pop = heappop
    count = 0
    total = 0
    while heap:
        d, u = pop(heap)
        if d != dist[u]:
            continue
        # First time a node is popped its distance is final: accumulate
        # here instead of rescanning dist[] afterwards, and stop early
        # once every node is settled.
        count += 1
        total += d
        if count == n:
            break
        for v, w in adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                push(heap, (nd, v))

    out.append(f"{count} {total}")
    return True


def solve_array_scipy(np, arr, out):
    """Large inputs: SciPy's C Dijkstra from a super-source (node n)
    linked to every hub with a 0-weight road. Parallel roads are first
    reduced to their minimum weight, because CSR construction would
    otherwise sum duplicate entries. Distances fit exactly in float64
    (max path < 5000 * 10^6, sum < 2^53)."""
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import dijkstra

    size = arr.size
    t = int(arr[0])
    idx = 1
    for _ in range(t):
        if idx + 2 >= size:
            break
        n = int(arr[idx])
        m = int(arr[idx + 1])
        s = int(arr[idx + 2])
        idx += 3
        hubs = arr[idx:idx + s]
        idx += s
        seg = arr[idx:idx + 3 * m]
        idx += 3 * m
        edges = seg[: seg.size - (seg.size % 3)].reshape(-1, 3)
        u, v, w = edges[:, 0], edges[:, 1], edges[:, 2]
        keep = u != v
        u, v, w = u[keep], v[keep], w[keep]
        if u.size:
            key = u * (n + 1) + v
            order = np.argsort(key)
            key, u, v, w = key[order], u[order], v[order], w[order]
            first = np.ones(key.size, dtype=bool)
            first[1:] = key[1:] != key[:-1]
            starts = np.flatnonzero(first)
            w = np.minimum.reduceat(w, starts)
            u, v = u[first], v[first]
        rows = np.concatenate([u, np.full(s, n, dtype=np.int64)])
        cols = np.concatenate([v, hubs])
        vals = np.concatenate(
            [w, np.zeros(s, dtype=np.int64)]).astype(np.float64)
        graph = csr_matrix((vals, (rows, cols)), shape=(n + 1, n + 1))
        dist = dijkstra(graph, directed=True, indices=n)[:n]
        finite = np.isfinite(dist)
        out.append(f"{int(finite.sum())} {int(dist[finite].sum())}")


def solve_bytes_numpy(np, arr, out):
    """Bulk-parsed integers, then the heap Dijkstra above."""
    size = arr.size
    if size == 0:
        return
    t = int(arr[0])
    idx = 1
    push = heappush
    pop = heappop
    for _ in range(t):
        if idx + 2 >= size:
            break
        n = int(arr[idx])
        m = int(arr[idx + 1])
        s = int(arr[idx + 2])
        idx += 3
        hubs = arr[idx:idx + s].tolist()
        idx += s
        seg = arr[idx:idx + 3 * m]
        idx += 3 * m
        edges = seg[: seg.size - (seg.size % 3)].reshape(-1, 3).tolist()

        adj = [[] for _ in range(n)]
        for u, v, w in edges:
            if u != v:
                adj[u].append((v, w))

        dist = [INF] * n
        heap = []
        for h in hubs:
            if dist[h] != 0:
                dist[h] = 0
                push(heap, (0, h))

        count = 0
        total = 0
        while heap:
            d, u = pop(heap)
            if d != dist[u]:
                continue
            count += 1
            total += d
            if count == n:
                break
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd, v))
        out.append(f"{count} {total}")


def solve_bytes(data, out):
    if not data or not data.strip():
        return
    try:
        import numpy as np
    except ImportError:
        np = None
    if np is not None:
        arr = np.fromstring(data, dtype=np.int64, sep=" ")
        if arr.size == 0:
            return
        # SciPy import costs ~0.1s, so only use its C Dijkstra when the
        # input is large enough for the heap version to lose that back.
        if arr.size > 200_000:
            try:
                solve_array_scipy(np, arr, out)
                return
            except ImportError:
                pass
        solve_bytes_numpy(np, arr, out)
        return
    it = iter(map(int, data.split()))
    try:
        t = next(it)
    except StopIteration:
        return
    for _ in range(t):
        if not solve_one(it, out):
            break


def main():
    out = []
    input_dir = "/input"
    files = []
    try:
        if os.path.isdir(input_dir):
            files = sorted(
                os.path.join(input_dir, f)
                for f in os.listdir(input_dir)
                if f.endswith(".in")
            )
    except OSError:
        files = []

    if files:
        for path in files:
            try:
                with open(path, "rb") as fh:
                    solve_bytes(fh.read(), out)
            except OSError:
                continue
    else:
        solve_bytes(sys.stdin.buffer.read(), out)

    text = "\n".join(out)
    if text:
        text += "\n"
    sys.stdout.write(text)
    try:
        os.makedirs("/output", exist_ok=True)
        with open("/output/entry.txt", "w", encoding="utf-8") as fh:
            fh.write(text)
    except OSError:
        pass


if __name__ == "__main__":
    main()
