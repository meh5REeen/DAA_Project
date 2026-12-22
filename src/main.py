import argparse
import sys
import time
from pathlib import Path

from algorithms import (NegativeCycleError, dijkstra_all, floyd_warshall,
                        get_route, johnson)
from graph import has_negative_edge, load_graph

ALGORITHMS = {
    "floyd": floyd_warshall,
    "dijkstra": dijkstra_all,
    "johnson": johnson,
}
NAMES = {"floyd": "Floyd-Warshall", "dijkstra": "Repeated Dijkstra", "johnson": "Johnson"}

# pictures always go here, no matter which folder the program is run from
RESULTS = Path(__file__).resolve().parent.parent / "results"


def main():
    parser = argparse.ArgumentParser(description="Find the cheapest route between places.")
    parser.add_argument("--algorithm", "--algo", choices=ALGORITHMS, default="johnson")
    parser.add_argument("--input", "--graph", default="data/solar.csv",
                        help="CSV file with from,to,cost")
    # "from" is a Python keyword, so it needs another name in the code
    parser.add_argument("--from", dest="source", help="start (default: every place)")
    parser.add_argument("--to", dest="target", help="destination (default: every place)")
    parser.add_argument("--plot", action="store_true",
                        help="save a picture of the route as route.png, or of the plain "
                             "map as map.png if --from and --to are left out")
    args = parser.parse_args()

    if args.plot and bool(args.source) != bool(args.target):
        parser.error("--plot needs both --from and --to, or neither")

    try:
        graph = load_graph(args.input)
    except FileNotFoundError:
        sys.exit(f"File not found: {args.input}")

    if args.plot and not args.source:
        # imported here so the program runs without matplotlib otherwise
        from draw import draw_map
        RESULTS.mkdir(exist_ok=True)
        draw_map(graph, RESULTS / "map.png")
        print("Saved results/map.png")
        return

    for place in (args.source, args.target):
        if place is not None and place not in graph:
            sys.exit(f"Unknown place: {place}. Choose from: {', '.join(graph)}")

    if args.algorithm == "dijkstra" and has_negative_edge(graph):
        print("Warning: this graph has negative costs, so Dijkstra may give wrong answers.")

    try:
        # only the algorithm is timed, not loading the file
        start = time.perf_counter()
        dist, prev = ALGORITHMS[args.algorithm](graph)
        seconds = time.perf_counter() - start
    except NegativeCycleError:
        sys.exit("The graph has a negative cycle, so there is no cheapest route.")

    print(f"Algorithm: {NAMES[args.algorithm]}")
    print(f"Input size: {len(graph)} places, {sum(len(graph[u]) for u in graph)} edges")
    print(f"Execution time: {seconds * 1000:.3f} ms")

    sources = [args.source] if args.source else graph
    targets = [args.target] if args.target else graph
    for u in sources:
        for v in targets:
            if u == v and not (args.source and args.target):
                continue  # skip Earth -> Earth when listing many routes
            route = get_route(prev, u, v)
            if route is None:
                print(f"{u} to {v}: no route")
            else:
                print(f"{u} to {v}: {' -> '.join(route)}  (total cost {dist[u][v]:.10g})")
                if args.plot:
                    # imported here so the program runs without matplotlib otherwise
                    from draw import draw_route
                    RESULTS.mkdir(exist_ok=True)
                    draw_route(graph, route, dist[u][v], RESULTS / "route.png")
                    print("Saved results/route.png")


if __name__ == "__main__":
    main()
