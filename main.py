import sys
sys.setrecursionlimit(10000)
import os
from collections import deque

def dinic_max_flow(n, edges, s, t):
    # Revised in lane-3 cycle 107: identical Dinic algorithm, blocking-flow DFS.
    """Dinic's algorithm on adjacency lists of [to, rev_index, cap]."""
    adj = [[] for _ in range(n)]
    ub_out = 0
    ub_in = 0
    for u, v, cap in edges:
        if cap and u != v and v != s and u != t:
            # Edges into s or out of t can never help an S-D flow.
            if u == s:
                ub_out += cap
            if v == t:
                ub_in += cap
            adj[u].append([v, len(adj[v]), cap])
            adj[v].append([u, len(adj[u]) - 1, 0])
    flow = 0
    ub = ub_out if ub_out < ub_in else ub_in
    INF = 1 << 62
    while True:
        if flow >= ub:
            return flow
        level = [-1] * n
        level[s] = 0
        dq = [s]; head = 0
        while head < len(dq):
            u = dq[head]; head += 1
            lu = level[u] + 1
            for e in adj[u]:
                if e[2] and level[e[0]] < 0:
                    level[e[0]] = lu
                    dq.append(e[0])
                    if e[0] == t: head = len(dq); break  # t's level is final; deeper nodes unneeded
        if level[t] < 0:
            return flow
        it = [0] * n
        def dfs(u, f):
            if u == t:
                return f
            total = 0
            au = adj[u]
            lau = len(au)
            i = it[u]
            lv = level[u] + 1
            while i < lau and total < f:
                v, rev, cap = au[i]
                if cap and level[v] == lv:
                    pushed = dfs(v, min(f - total, cap))
                    if pushed:
                        au[i][2] -= pushed
                        adj[v][rev][2] += pushed
                        total += pushed
                        if au[i][2]:
                            continue
                i += 1
            it[u] = i
            return total
        while True:
            pushed = dfs(s, INF)
            if not pushed:
                break
            flow += pushed

def main():
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR') or '/input'
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output'
    name = None
    for fn in os.listdir(in_dir):
        if fn.endswith('.in'):
            name = fn
            break
    if name is None:
        return
    with open(os.path.join(in_dir, name), 'rb') as f:
        toks = f.read().split()
    it = iter(toks)
    t = int(next(it))
    out = []
    for _ in range(t):
        n = int(next(it)); m = int(next(it)); s = int(next(it)); d = int(next(it))
        edges = [(int(next(it)), int(next(it)), int(next(it))) for _ in range(m)]
        out.append(str(dinic_max_flow(n, edges, s, d)))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + '.out'), 'w') as f:
        f.write('\n'.join(out) + '\n')

if __name__ == '__main__':
    main()
