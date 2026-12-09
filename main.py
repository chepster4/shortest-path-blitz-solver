"""Shortest-path solver for the make.fun "Shortest Path Blitz" bounty.

Approach: group the queries by their source node and run one Dijkstra
(binary heap, exact integers) per distinct source, stopping as soon as
every target asked from that source has been settled. Queries asking
for the same (source, target) pair share one answer, and a query with
s == t is answered 0 without any search. Edge weights are integers up
to 10**12 and path totals can pass 2**53, so all arithmetic stays in
exact Python ints -- no floats anywhere.

The entry reads the single *.in file in /input (or $MAKEFUN_INPUT_DIR
when the local process driver sets it) and writes the answers to
/output/<id>.out (or $MAKEFUN_OUTPUT_DIR), one integer per query line,
-1 when the target cannot be reached from the source.
"""

import os
from heapq import heappush, heappop

INF = 1 << 62


def _case_paths():
    """Return (input_path, output_path) for the single case.

    Under the server/docker grading the case is /input/<id>.in and the
    answer goes to /output/<id>.out. The process driver used by
    `grade-local` stands in for those mounts with MAKEFUN_INPUT_DIR
    and MAKEFUN_OUTPUT_DIR, so honour them when they are set.
    """
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    for name in os.listdir(in_dir):
        if name.endswith(".in"):
            stem = name[:-3]
            return in_dir + "/" + name, out_dir + "/" + stem + ".out"
    raise FileNotFoundError("no .in file in " + in_dir)


def _load():
    """Parse the case into (n, adjacency, queries_by_source, answers).

    Numbers are converted lazily through an iterator so no second copy
    of the whole token list is ever materialised.
    """
    in_path, out_path = _case_paths()
    with open(in_path, "rb") as fh:
        it = iter(map(int, fh.read().split()))
    n = next(it)
    m = next(it)
    q = next(it)
    adj = [[] for _ in range(n)]
    for _ in range(m):
        u = next(it)
        v = next(it)
        w = next(it)
        adj[u].append((v, w))
    # Group queries by source, keeping each query's original position.
    # s == t is answered 0 right away and never enters a search.
    by_source = {}
    answers = [-1] * q
    for qi in range(q):
        s = next(it)
        t = next(it)
        if s == t:
            answers[qi] = 0
            continue
        lst = by_source.get(s)
        if lst is None:
            by_source[s] = [(t, qi)]
        else:
            lst.append((t, qi))
    return n, adj, by_source, answers, out_path


def _solve_source(s, wanted, is_tgt, adj, dist, touched, answers):
    """Dijkstra from s until every node in `wanted` is settled.

    `wanted` maps a target node to the list of query indices asking for
    it from s; `is_tgt` is a bytearray flagging those targets so the
    per-pop check is a single byte load instead of a dict probe.
    Answers for settled targets are written into `answers`; targets
    never settled keep -1. `dist` is a scratch array shared across
    sources; `touched` records the nodes whose entries were set so the
    caller can reset just those slots instead of rebuilding the array.
    """
    push = heappush
    pop = heappop
    heap = [(0, s)]
    dist[s] = 0
    touched.append(s)
    remaining = len(wanted)
    while heap:
        d, u = pop(heap)
        if d != dist[u]:
            continue
        if is_tgt[u]:
            for qi in wanted[u]:
                answers[qi] = d
            remaining -= 1
            if remaining == 0:
                return
        for v, w in adj[u]:
            nd = d + w
            if nd < dist[v]:
                if dist[v] == INF:
                    touched.append(v)
                dist[v] = nd
                push(heap, (nd, v))


def main():
    n, adj, by_source, answers, out_path = _load()
    if by_source:
        dist = [INF] * n
        is_tgt = bytearray(n)
        touched = []
        for s, qlist in by_source.items():
            # Collapse duplicate (s, t) pairs: one search settles them all.
            wanted = {}
            for t, qi in qlist:
                lst = wanted.get(t)
                if lst is None:
                    wanted[t] = [qi]
                    is_tgt[t] = 1
                else:
                    lst.append(qi)
            _solve_source(s, wanted, is_tgt, adj, dist, touched, answers)
            for v in touched:
                dist[v] = INF
            del touched[:]
            for t in wanted:
                is_tgt[t] = 0
    with open(out_path, "w") as fh:
        fh.write("\n".join(map(str, answers)))
        fh.write("\n")


if __name__ == "__main__":
    main()
