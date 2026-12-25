import sys
sys.setrecursionlimit(10000)
import os
from collections import deque

# Build Dinic adjacency: per node three parallel lists (tos, rev_index,
# cap). Edges into s or out of t can never help an s-t flow, so they are
# dropped; the caps leaving s and entering t still bound the answer, and
# are returned as ub_out / ub_in for an early stop once flow reaches
# the smaller of the two.
def _build_adj(n, edges, s, t):
    adj = [([], [], []) for _ in range(n)]
    ub_out = 0
    ub_in = 0
    for u, v, cap in edges:
        if not cap or u == v or v == s or u == t:
            continue
        if u == s:
            ub_out += cap
        if v == t:
            ub_in += cap
        au_t, au_r, au_c = adj[u]
        av_t, av_r, av_c = adj[v]
        au_t.append(v)
        au_r.append(len(av_t))
        au_c.append(cap)
        av_t.append(u)
        av_r.append(len(au_t) - 1)
        av_c.append(0)
    return adj, ub_out, ub_in


# Breadth-first level graph over residual edges (cap > 0). Stops as soon
# as t is reached: its level is final and deeper nodes are unneeded.
def _bfs_level(adj, n, s, t):
    level = [-1] * n
    level[s] = 0
    dq = [s]
    head = 0
    while head < len(dq):
        u = dq[head]
        head += 1
        lu = level[u] + 1
        tos, _revs, caps = adj[u]
        for idx in range(len(tos)):
            if caps[idx] and level[tos[idx]] < 0:
                level[tos[idx]] = lu
                dq.append(tos[idx])
                if tos[idx] == t:
                    head = len(dq)
                    break
    return level


def dinic_max_flow(n, edges, s, t):
    # Revised in lane-3 cycle 107: identical Dinic algorithm, blocking-flow DFS.
    """Dinic's algorithm on adjacency lists of [to, rev_index, cap]."""
    adj, ub_out, ub_in = _build_adj(n, edges, s, t)
    flow = 0
    ub = ub_out if ub_out < ub_in else ub_in
    INF = 1 << 62
    while True:
        if flow >= ub:
            return flow
        level = _bfs_level(adj, n, s, t)
        if level[t] < 0:
            return flow
        it = [0] * n
        def dfs(u, f):
            if u == t:
                return f
            total = 0
            tos, revs, caps = adj[u]
            lau = len(tos)
            i = it[u]
            lv = level[u] + 1
            while i < lau and total < f:
                if caps[i] and level[tos[i]] == lv:
                    v = tos[i]
                    pushed = dfs(v, min(f - total, caps[i]))
                    if pushed:
                        caps[i] -= pushed
                        adj[v][2][revs[i]] += pushed
                        total += pushed
                        if caps[i]:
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
