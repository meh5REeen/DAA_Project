from pathlib import Path

import pytest

from algorithms import (INF, NegativeCycleError, dijkstra_all, floyd_warshall,
                        get_route, johnson)
from generators import random_graph
from graph import build_graph, has_negative_edge, load_graph


def route_cost(graph, route):
    total = 0
    for u, v in zip(route, route[1:]):
        total += min(w for x, w in graph[u] if x == v)
    return total


def check_routes(graph, dist, prev):
    """Every rebuilt route must exist and add up to the reported distance."""
    for u in graph:
        for v in graph:
            route = get_route(prev, u, v)
            if route is None:
                assert dist[u][v] == INF
            else:
                assert route[0] == u and route[-1] == v
                assert route_cost(graph, route) == dist[u][v]


# A -> B -> C -> D costs 1 + 2 + 1 = 4, cheaper than A -> D (10).
# Nothing leaves D.
SMALL = build_graph([
    ("A", "B", 1), ("B", "C", 2), ("A", "C", 5), ("C", "D", 1), ("A", "D", 10),
])

# A -> C -> B costs 5 - 4 = 1, cheaper than A -> B (2).
SMALL_NEGATIVE = build_graph([
    ("A", "B", 2), ("A", "C", 5), ("C", "B", -4), ("B", "D", 1),
])

# B -> C -> D -> B costs 1 - 3 + 1 = -1
NEGATIVE_CYCLE = build_graph([
    ("A", "B", 1), ("B", "C", 1), ("C", "D", -3), ("D", "B", 1),
])


def test_load_graph(tmp_path):
    path = tmp_path / "graph.csv"
    path.write_text("# a comment\nfrom,to,cost\nA,B,3\nB,C,-1.5\n")
    assert load_graph(path) == {"A": [("B", 3)], "B": [("C", -1.5)], "C": []}


@pytest.mark.parametrize("algorithm", [floyd_warshall, dijkstra_all, johnson])
def test_small_graph(algorithm):
    dist, prev = algorithm(SMALL)
    assert dist["A"] == {"A": 0, "B": 1, "C": 3, "D": 4}
    assert dist["B"] == {"A": INF, "B": 0, "C": 2, "D": 3}
    assert get_route(prev, "A", "D") == ["A", "B", "C", "D"]
    assert get_route(prev, "D", "A") is None
    assert get_route(prev, "A", "A") == ["A"]
    check_routes(SMALL, dist, prev)


@pytest.mark.parametrize("algorithm", [floyd_warshall, johnson])
def test_small_negative_graph(algorithm):
    dist, prev = algorithm(SMALL_NEGATIVE)
    assert dist["A"] == {"A": 0, "B": 1, "C": 5, "D": 2}
    assert get_route(prev, "A", "D") == ["A", "C", "B", "D"]
    check_routes(SMALL_NEGATIVE, dist, prev)


@pytest.mark.parametrize("algorithm", [floyd_warshall, johnson])
def test_negative_cycle(algorithm):
    with pytest.raises(NegativeCycleError):
        algorithm(NEGATIVE_CYCLE)


@pytest.mark.parametrize("algorithm", [floyd_warshall, dijkstra_all, johnson])
def test_one_place(algorithm):
    dist, prev = algorithm({"A": []})
    assert dist == {"A": {"A": 0}}
    assert get_route(prev, "A", "A") == ["A"]


@pytest.mark.parametrize("algorithm", [floyd_warshall, dijkstra_all, johnson])
def test_no_edges(algorithm):
    dist, prev = algorithm({"A": [], "B": []})
    assert dist == {"A": {"A": 0, "B": INF}, "B": {"A": INF, "B": 0}}
    assert get_route(prev, "A", "B") is None


def test_dijkstra_wrong_with_negative_costs():
    # Dijkstra finalises B at cost 2 before it looks at C, so it never sees
    # that going through C brings B down to 1.
    dist, prev = dijkstra_all(SMALL_NEGATIVE)
    assert dist["A"]["B"] == 2
    assert floyd_warshall(SMALL_NEGATIVE)[0]["A"]["B"] == 1


@pytest.mark.parametrize("dense", [False, True])
@pytest.mark.parametrize("n", [5, 20, 50])
def test_all_agree_without_negatives(n, dense):
    for seed in range(5):
        graph = random_graph(n, dense=dense, seed=seed)
        assert not has_negative_edge(graph)
        expected, _ = floyd_warshall(graph)
        for algorithm in (floyd_warshall, dijkstra_all, johnson):
            dist, prev = algorithm(graph)
            assert dist == expected
            check_routes(graph, dist, prev)


@pytest.mark.parametrize("dense", [False, True])
@pytest.mark.parametrize("n", [10, 20, 50])
def test_floyd_and_johnson_agree_with_negatives(n, dense):
    for seed in range(5):
        graph = random_graph(n, dense=dense, negative=True, seed=seed)
        assert has_negative_edge(graph)
        expected, _ = floyd_warshall(graph)
        for algorithm in (floyd_warshall, johnson):
            dist, prev = algorithm(graph)
            assert dist == expected
            check_routes(graph, dist, prev)


def test_generator_sizes():
    sparse = random_graph(40)
    dense = random_graph(41, dense=True)
    assert sum(len(sparse[u]) for u in sparse) == 4 * 40
    assert sum(len(dense[u]) for u in dense) == 41 * 40 // 2
    assert random_graph(40) == sparse


def test_solar_map():
    graph = load_graph(Path(__file__).parent.parent / "data" / "solar.csv")
    assert len(graph) == 12
    assert has_negative_edge(graph)
    dist, prev = floyd_warshall(graph)
    check_routes(graph, dist, prev)
    assert johnson(graph)[0] == dist
