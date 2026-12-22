import random

from graph import build_graph

SEED = 251
MAX_COST = 100


def random_graph(n, dense=False, negative=False, seed=SEED, density=None):
    """Random one-way graph on nodes 0..n-1.

    Sparse graphs have about 4 edges per node, dense ones about half of all
    possible edges. density (from 0 to 1) sets the share of possible edges
    directly instead. The same arguments always give the same graph.
    """
    rng = random.Random(seed)
    if density is not None:
        degree = max(1, round(density * (n - 1)))
    else:
        degree = (n - 1) // 2 if dense else min(4, n - 1)

    edges = []
    for u in range(n):
        others = [v for v in range(n) if v != u]
        for v in rng.sample(others, degree):
            edges.append((u, v, rng.randint(1, MAX_COST)))

    if negative:
        # Around any cycle the +h and -h terms cancel, so the cycle keeps its
        # original positive cost. Edges can go negative, cycles can't.
        h = [rng.randint(0, MAX_COST) for _ in range(n)]
        edges = [(u, v, cost + h[u] - h[v]) for u, v, cost in edges]

    return build_graph(edges)
