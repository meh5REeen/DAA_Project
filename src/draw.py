import math

import matplotlib
matplotlib.use("Agg")  # only save files, don't open windows
import matplotlib.pyplot as plt

ROUTE_COLOR = "#257de0"
OTHER_COLOR = "#c8c8c8"
TEXT_COLOR = "#222222"


def draw_map(graph, filename):
    """Save a picture of the plain map, with no route highlighted."""
    draw_route(graph, [], None, filename)


def draw_route(graph, route, total, filename):
    """Save a picture of the whole map with one route highlighted."""
    # put the places evenly around a circle, starting at the top
    pos = {}
    for i, place in enumerate(graph):
        angle = math.pi / 2 - 2 * math.pi * i / len(graph)
        pos[place] = (math.cos(angle), math.sin(angle))

    fig, ax = plt.subplots(figsize=(9, 9))

    def arrow(u, v, color, width, zorder):
        ax.annotate("", xy=pos[v], xytext=pos[u], zorder=zorder,
                    arrowprops=dict(arrowstyle="-|>", color=color, linewidth=width,
                                    mutation_scale=10 + 4 * width,
                                    shrinkA=30, shrinkB=30))

    steps = list(zip(route, route[1:]))
    for u in graph:
        for v, _ in graph[u]:
            if u != v and (u, v) not in steps:
                arrow(u, v, OTHER_COLOR, 1, zorder=1)

    for u, v in steps:
        arrow(u, v, ROUTE_COLOR, 3, zorder=3)
        cost = min(w for x, w in graph[u] if x == v)
        ax.text((pos[u][0] + pos[v][0]) / 2, (pos[u][1] + pos[v][1]) / 2,
                f"{cost:.10g}", ha="center", va="center", fontsize=11,
                fontweight="bold", color=TEXT_COLOR, zorder=5,
                bbox=dict(boxstyle="round,pad=0.25", facecolor="white",
                          edgecolor=ROUTE_COLOR))

    for place, (x, y) in pos.items():
        on_route = place in route
        ax.scatter(x, y, s=3000, zorder=4, linewidth=2,
                   color=ROUTE_COLOR if on_route else "white",
                   edgecolor=ROUTE_COLOR if on_route else OTHER_COLOR)
        ax.text(x, y, place, ha="center", va="center", fontsize=9, zorder=6,
                color="white" if on_route else TEXT_COLOR,
                fontweight="bold" if on_route else "normal")

    if route:
        title = (f"Cheapest route from {route[0]} to {route[-1]} "
                 f"(total cost {total:.10g})\n{' -> '.join(route)}")
    else:
        edges = sum(len(graph[u]) for u in graph)
        title = f"All possible trips\n{len(graph)} places, {edges} one-way edges"
    ax.set_title(title, fontsize=13)
    ax.set_xlim(-1.2, 1.2)
    ax.set_ylim(-1.2, 1.2)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(filename, dpi=150)
    plt.close(fig)
