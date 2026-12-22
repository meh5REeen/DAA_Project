import csv


def build_graph(edges):
    """Turn a list of (u, v, cost) into graph[u] = [(v, cost), ...]."""
    graph = {}
    for u, v, cost in edges:
        graph.setdefault(u, []).append((v, cost))
        # v needs an entry too, even if no edge leaves it
        graph.setdefault(v, [])
    return graph


def load_graph(filename):
    """Read a CSV with columns from, to, cost. Lines starting with # are ignored."""
    # utf-8-sig also handles files saved from Excel
    with open(filename, newline="", encoding="utf-8-sig") as f:
        lines = [line for line in f if not line.startswith("#")]

    edges = []
    for row in csv.DictReader(lines):
        edges.append((row["from"].strip(), row["to"].strip(), float(row["cost"])))
    return build_graph(edges)


def has_negative_edge(graph):
    return any(cost < 0 for u in graph for v, cost in graph[u])
