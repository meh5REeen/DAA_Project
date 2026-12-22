import csv
import statistics
import time

import matplotlib
matplotlib.use("Agg")  # only save files, don't open windows
import matplotlib.pyplot as plt

from algorithms import dijkstra_all, floyd_warshall, johnson
from generators import random_graph

SIZES = [25, 50, 100, 200, 400]
RUNS = 5

# for the experiment that changes the density step by step
SWEEP_SIZES = [50, 100, 200]
DENSITIES = [0.05, 0.10, 0.25, 0.50, 0.75, 1.00]

ALGORITHMS = {
    "Floyd-Warshall": floyd_warshall,
    "Dijkstra": dijkstra_all,
    "Johnson": johnson,
}
COLORS = {"Floyd-Warshall": "#257de0", "Dijkstra": "#f47230", "Johnson": "#00b894"}
MARKERS = {"Floyd-Warshall": "o", "Dijkstra": "s", "Johnson": "^"}


def median_times(algorithms, graph):
    """Median running time of each algorithm on the same graph."""
    times = {name: [] for name in algorithms}
    # Take turns instead of doing all runs of one algorithm first. If the
    # computer slows down for a while, it then affects all of them equally.
    for _ in range(RUNS):
        for name in algorithms:
            start = time.perf_counter()
            ALGORITHMS[name](graph)
            times[name].append(time.perf_counter() - start)
    return {name: statistics.median(times[name]) for name in algorithms}


def run_experiments():
    results = []
    for density in ("sparse", "dense"):
        for negative in (False, True):
            for n in SIZES:
                # every algorithm gets the same graph
                graph = random_graph(n, dense=(density == "dense"), negative=negative)
                edges = sum(len(graph[u]) for u in graph)
                names = list(ALGORITHMS)
                if negative:
                    names.remove("Dijkstra")  # not correct with negative costs
                for name, seconds in median_times(names, graph).items():
                    results.append({
                        "density": density,
                        "negative": "yes" if negative else "no",
                        "n": n,
                        "edges": edges,
                        "algorithm": name,
                        "median_seconds": round(seconds, 6),
                    })
                    print(f"{density:6}  negative={negative!s:5}  n={n:3}  "
                          f"{name:14}  {seconds:.4f} s", flush=True)
    return results


def run_density_sweep():
    """Same sizes, more and more edges, to see where the best method changes."""
    results = []
    for negative in (False, True):
        for n in SWEEP_SIZES:
            for density in DENSITIES:
                graph = random_graph(n, negative=negative, density=density)
                edges = sum(len(graph[u]) for u in graph)
                names = list(ALGORITHMS)
                if negative:
                    names.remove("Dijkstra")  # not correct with negative costs
                for name, seconds in median_times(names, graph).items():
                    results.append({
                        "density_percent": round(density * 100),
                        "negative": "yes" if negative else "no",
                        "n": n,
                        "edges": edges,
                        "algorithm": name,
                        "median_seconds": round(seconds, 6),
                    })
                    print(f"{density:4.0%}  negative={negative!s:5}  n={n:3}  "
                          f"{name:14}  {seconds:.4f} s", flush=True)
    return results


def save_results(results, filename):
    with open(filename, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)


def plot_results(results, negative, filename):
    """Sparse and dense side by side, one line per algorithm."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5), sharey=True)
    for ax, density in zip(axes, ("sparse", "dense")):
        for name in ALGORITHMS:
            rows = [r for r in results if r["density"] == density
                    and r["negative"] == negative and r["algorithm"] == name]
            if not rows:
                continue
            ax.plot([r["n"] for r in rows], [r["median_seconds"] for r in rows],
                    label=name, color=COLORS[name], marker=MARKERS[name],
                    linewidth=2, markersize=8, markeredgecolor="white")
        # log scales, so a running time of n^k shows up as a line of slope k
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xticks(SIZES, labels=SIZES)
        ax.minorticks_off()
        ax.set_title(f"{density.capitalize()} graphs")
        ax.set_xlabel("Number of places (n)")
        ax.grid(color="#e5e5e5", linewidth=0.8)
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel(f"Median time of {RUNS} runs (seconds)")
    axes[0].legend(frameon=False)

    kind = "with" if negative == "yes" else "without"
    fig.suptitle(f"Running time {kind} negative costs")
    fig.tight_layout()
    fig.savefig(filename, dpi=150)
    plt.close(fig)


def plot_density(results, filename):
    """How many times faster the Dijkstra-based method is than Floyd-Warshall."""
    # sizes have an order, so they get one color from light to dark
    styles = {50: ("#86b6ef", "o"), 100: ("#2a78d6", "s"), 200: ("#104281", "^")}
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5), sharey=True)
    panels = (("no", "Dijkstra"), ("yes", "Johnson"))
    for ax, (negative, rival) in zip(axes, panels):
        times = {(r["n"], r["density_percent"], r["algorithm"]): r["median_seconds"]
                 for r in results if r["negative"] == negative}
        percents = [round(d * 100) for d in DENSITIES]
        for n in SWEEP_SIZES:
            color, marker = styles[n]
            ax.plot(percents,
                    [times[n, p, "Floyd-Warshall"] / times[n, p, rival] for p in percents],
                    label=f"n = {n}", color=color, marker=marker,
                    linewidth=2, markersize=8, markeredgecolor="white")
        ax.axhline(1, color="#555555", linewidth=1.2, linestyle="--",
                   label="Equal speed")
        ax.set_yscale("log")
        ax.set_yticks([0.5, 1, 2, 5, 10], labels=["0.5x", "1x", "2x", "5x", "10x"])
        ax.minorticks_off()
        ax.set_xticks([5, 25, 50, 75, 100])
        kind = "With" if negative == "yes" else "Without"
        ax.set_title(f"{kind} negative costs: {rival}")
        ax.set_xlabel("Density (% of all possible edges)")
        ax.set_ylabel(f"Floyd-Warshall time / {rival} time")
        ax.grid(color="#e5e5e5", linewidth=0.8)
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].legend(frameon=False)
    fig.suptitle("Speed compared with Floyd-Warshall (below 1x, Floyd-Warshall is faster)")
    fig.tight_layout()
    fig.savefig(filename, dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    results = run_experiments()
    save_results(results, "results.csv")
    plot_results(results, "no", "plot_nonnegative.png")
    plot_results(results, "yes", "plot_negative.png")

    sweep = run_density_sweep()
    save_results(sweep, "density_sweep.csv")
    plot_density(sweep, "plot_density.png")
    print("Saved results.csv, density_sweep.csv, plot_nonnegative.png, "
          "plot_negative.png and plot_density.png")
