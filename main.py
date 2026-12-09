"""Shortest Path Blitz — single-source shortest paths, fastest solver.

Reads the one case file in /input/<id>.in, writes answers to /output/<id>.out.
One Dijkstra (binary heap, exact ints) per distinct query source, stopping as
soon as every target asked from that source is settled. Python 3.13 stdlib only.
"""

import heapq
import os

INF = 1 << 62

# The grader mounts the case at /input and the answers at /output; on the
# process driver those mounts arrive as env vars instead, so read them with
# the container paths as fallback.
INPUT_DIR = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def main():
    in_files = [f for f in os.listdir(INPUT_DIR) if f.endswith(".in")]
    in_name = in_files[0]
    case_id = in_name[:-3]

    with open(INPUT_DIR + "/" + in_name, "rb") as fh:
        nums = list(map(int, fh.read().split()))

    n = nums[0]
    m = nums[1]
    q = nums[2]

    adj = [[] for _ in range(n)]
    idx = 3
    for _ in range(m):
        u = nums[idx]
        v = nums[idx + 1]
        w = nums[idx + 2]
        idx += 3
        adj[u].append((v, w))

    # Group queries by source so each distinct source costs one Dijkstra.
    by_source = {}
    for qi in range(q):
        s = nums[idx]
        t = nums[idx + 1]
        idx += 2
        group = by_source.get(s)
        if group is None:
            by_source[s] = [(qi, t)]
        else:
            group.append((qi, t))

    answers = [-1] * q
    dist = [INF] * n
    touched = []
    heappush = heapq.heappush
    heappop = heapq.heappop

    for s, group in by_source.items():
        # Targets still needing a settled distance from this source.
        pending = set()
        for qi, t in group:
            if t == s:
                answers[qi] = 0
            else:
                pending.add(t)
        if not pending:
            continue

        dist[s] = 0
        touched.append(s)
        heap = [(0, s)]
        while heap and pending:
            d, u = heappop(heap)
            if d != dist[u]:
                continue
            if u in pending:
                pending.discard(u)
                if not pending:
                    break
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    if dist[v] == INF:
                        touched.append(v)
                    dist[v] = nd
                    heappush(heap, (nd, v))

        for qi, t in group:
            if t != s:
                dv = dist[t]
                answers[qi] = -1 if dv == INF else dv

        for x in touched:
            dist[x] = INF
        touched.clear()

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(OUTPUT_DIR + "/" + case_id + ".out", "w") as fh:
        fh.write("\n".join(map(str, answers)))
        fh.write("\n")


if __name__ == "__main__":
    main()
