# Cheapest Routes Through Space

CS-251 Design and Analysis of Algorithms, semester project, Fall 2026.

**Topic T5: All-pairs shortest paths.** Finds the cheapest route between every pair of
places in a solar system fuel map using Floyd-Warshall, repeated Dijkstra and Johnson's
algorithm, and compares their running times.

## Group

Group number: 3

| Name | Registration number | Contribution |
|---|---|---|
| Azka Ahmad (coordinator) | 464970 | case-study data, report, presentation |
| Mehreen | 462557 | algorithms and tests |
| Rimsha Nosheen | 471832 | graph generators, experiments, plots, README |

## Folder layout

    README.md             this file
    requirements.txt      library versions
    pytest.ini            tells pytest where the source code is
    src/
      graph.py            loads a graph from CSV
      algorithms.py       the three algorithms and route rebuilding
      generators.py       random graphs
      experiments.py      timing and plots
      main.py             command line program
      draw.py             draws a route on the map
    tests/tests.py        correctness tests
    data/solar.csv        case-study input: the solar system map
    data/solar_no_assists.csv  the same map without the three gravity assists
    results/              timing tables, plots and route picture
    report/               final report (PDF) and presentation

## Install

Needs Python 3. From the project folder:

    python -m pip install -r requirements.txt

The algorithms themselves only use the standard library. matplotlib is for the plots and
pytest is for the tests.

## Run

From the project folder:

    python src/main.py --algorithm johnson --input data/solar.csv --from Earth --to Titan

Output (the time changes from run to run):

    Algorithm: Johnson
    Input size: 12 places, 41 edges
    Execution time: 0.190 ms
    Earth to Titan: Earth -> Venus -> Jupiter -> Saturn -> Titan  (total cost 8005)

`--algorithm` is `floyd`, `dijkstra` or `johnson`. The short names `--algo` and `--graph`
also work. The execution time covers only the algorithm, not loading the file. Leave out `--from` or `--to` to list
the routes from or to every place. Leave out both to list every pair.

To see the same trip without the assumed gravity assists (total cost 11424):

    python src/main.py --input data/solar_no_assists.csv --from Earth --to Titan

`results/case_study_output.txt` holds the cheapest route for every pair on the map.

### Save the route as a picture

From the project folder:

    python src/main.py --input data/solar.csv --from Earth --to Titan --plot

Pictures always go into `results/`. This overwrites `results/route.png`. To save the plain map without a route as
`results/map.png`, leave out both `--from` and `--to`:

    python src/main.py --input data/solar.csv --plot

![Cheapest route from Earth to Titan](results/route.png)

**Figure 1. Cheapest route from Earth to Titan (costs in m/s).** Going through Venus and
Jupiter costs 8005, less than the 11424 of going straight to Saturn and then Titan,
because the two gravity assists save 2500.

- Circles are places, and grey arrows are all the possible trips. An arrowhead at both
  ends means you can go either way.
- The cheapest route is in blue, with the cost of each step on its arrow. Here that is
  6790 - 1500 - 1000 + 3715 = 8005.
- The circle layout only makes the map readable. It does not show real positions or
  distances.

## Test

From the project folder:

    python -m pytest tests/tests.py

The file name has to be given, because pytest only finds `test_*.py` files by itself.

## Implemented algorithms

| Algorithm | `--algorithm` | Function in `src/algorithms.py` | Negative costs |
|---|---|---|---|
| Floyd-Warshall | `floyd` | `floyd_warshall` | Yes; reports negative cycles |
| Repeated Dijkstra (binary heap) | `dijkstra` | `dijkstra_all` | No; `main.py` prints a warning |
| Johnson (Bellman-Ford, then Dijkstra) | `johnson` | `johnson` | Yes; reports negative cycles |

All three take the same adjacency-list graph and return the same two tables: the cost of
the cheapest route for each pair, and the previous place on that route.

## Correctness evidence

`tests/tests.py` checks:

- small graphs with answers worked out by hand, with and without negative costs
- the smallest cases: a graph with one place, and a graph with no edges
- that negative cycles are reported by Floyd-Warshall and Johnson
- a small negative-cost graph where Dijkstra gives a wrong answer
- that the algorithms agree on random sparse and dense graphs (Dijkstra only where no
  cost is negative)
- that every rebuilt route exists and adds up to the reported cost
- that Floyd-Warshall and Johnson agree on the solar system map

Why each algorithm is correct, in short (the full arguments belong in the report):

- **Floyd-Warshall:** by induction. After a place k has been processed, `dist[u][v]` is
  the cheapest cost using only the places processed so far as stops in between. A
  cheapest route either avoids k or goes u to k to v, and the algorithm takes the smaller
  of the two. If `dist[u][u]` drops below 0, u is on a negative cycle.
- **Dijkstra:** the unfinished place with the smallest distance is final. Any other route
  to it must pass through another unfinished place that is at least as far away, and
  costs that are not negative can't make it cheaper after that.
- **Johnson:** Bellman-Ford gives every place a value h with h[v] <= h[u] + w, so the new
  cost w + h[u] - h[v] is never negative and Dijkstra is safe. Along a route from s to t
  the h values in between cancel, so every such route changes by the same h[s] - h[t] and
  the cheapest one stays the cheapest.

## Complexity analysis

Worst-case bounds for n places and m edges. The full analysis belongs in the report.

| Algorithm | Time | Space |
|---|---|---|
| Floyd-Warshall | O(n^3) | O(n^2 + m) |
| Repeated Dijkstra | O(n (n + m) log n) | O(n^2 + m) |
| Johnson | O(n (n + m) log n) | O(n^2 + m) |

- The graph is an adjacency list, which takes O(n + m) space. The `dist` and `prev`
  tables take O(n^2).
- **Floyd-Warshall** has three nested loops over the places, with constant work inside.
- **Dijkstra** looks at each edge at most once per source. Each look can add one entry to
  the binary heap, and each heap operation costs O(log n). Old entries stay in the heap
  and are skipped later, so it can hold O(m) entries.
- **Johnson** first runs Bellman-Ford, at most n rounds over all edges, which is
  O(n (n + m)). The Dijkstra runs after it cost more, so they decide the total.
- Dictionary lookups are counted as constant time, which is their expected cost.
- The bounds assume no repeated edges, so m is at most n^2.

## Experimental setup

To repeat the experiments, run this from `results/`:

    cd results
    python ../src/experiments.py
    cd ..

It takes several minutes and overwrites `results.csv`, `density_sweep.csv`,
`plot_nonnegative.png`, `plot_negative.png` and `plot_density.png` in `results/`.

| Setting | Value |
|---|---|
| Sizes | 25, 50, 100, 200 and 400 places |
| Sparse graphs | 4 outgoing edges per place |
| Dense graphs | about half of all possible edges |
| Density sweep | 5, 10, 25, 50, 75 and 100% of all possible edges, at 50, 100 and 200 places |
| Costs | whole numbers from 1 to 100; a second set of graphs also has negative costs but no negative cycles |
| Random seed | 251 |
| Repetitions | 5 runs, median reported |
| Timer | `time.perf_counter()`; making graphs and plotting are not timed |
| Stopping limit | none; every run finishes, and the largest size is 400 |

Dijkstra is skipped on graphs with negative costs because it is not correct there.

### Environment

| Item | Value |
|---|---|
| Processor | Intel Core i5-1035G7, 1.20 GHz, 4 cores, 8 threads |
| Memory | 8 GB (7.6 GB usable) |
| Operating system | Windows 11 Pro 64-bit, version 10.0.26300 |
| Python | CPython 3.15.2, 64-bit |
| Libraries | matplotlib 3.11.2, pytest 9.2.0 |

The graphs are the same every time, but the times depend on the computer.

## Results and interpretation

Median time in seconds at 400 places, from `results/results.csv`:

| Graph | Floyd-Warshall | Dijkstra | Johnson |
|---|---|---|---|
| Sparse, no negative costs | 5.996 | 0.451 | 0.469 |
| Sparse, negative costs | 6.019 | not run | 0.512 |
| Dense, no negative costs | 8.344 | 4.723 | 4.352 |
| Dense, negative costs | 10.875 | not run | 4.971 |

![Running time without negative costs](results/plot_nonnegative.png)

**Figure 2. Running time without negative costs (both axes logarithmic).** On sparse
graphs the gap grows with size: at 400 places Dijkstra is about 13 times faster than
Floyd-Warshall. On dense graphs the gap is less than 2 times. Dijkstra and Johnson are
close everywhere.

![Running time with negative costs](results/plot_negative.png)

**Figure 3. Running time with negative costs (both axes logarithmic).** Dijkstra is left
out because it is not correct here. At 400 places Johnson is about 12 times faster than
Floyd-Warshall on sparse graphs, but only about 2 times faster on dense ones. On dense
graphs with up to 50 places they are nearly equal.

![Speed compared with Floyd-Warshall at each density](results/plot_density.png)

**Figure 4. Effect of density.** Each point is Floyd-Warshall's time divided by the other
algorithm's time, so above 1x the other algorithm is faster and below 1x Floyd-Warshall
is faster. Its disadvantage shrinks as edges are added, and it catches up somewhere
between 50% and 100% density. The data is in `results/density_sweep.csv`.

### When each algorithm is preferable

| Density | Size tested | No negative costs | Negative costs |
|---|---|---|---|
| Sparse (4 edges per place) | 25 to 400 | Dijkstra | Johnson |
| Up to 25% | 50 to 200 | Dijkstra (1.3 to 6.5 times faster than Floyd-Warshall) | Johnson (1.6 to 5.3 times faster) |
| About 50% | 25 to 50 | Close to a tie | Close to a tie |
| About 50% | 100 to 400 | Dijkstra (1.5 to 1.8 times faster) | Johnson (1.2 to 2.2 times faster) |
| 75% | 50 to 200 | Close to a tie | Close to a tie at 50 and 100, Johnson at 200 (1.4 times faster) |
| 100% | 50 to 200 | Floyd-Warshall at 50 and 200, close to a tie at 100 | Floyd-Warshall at 50 and 100, a tie at 200 |

Where it is close to a tie, Floyd-Warshall is a reasonable choice because it is the
simplest and handles negative costs.

Why:

- **Floyd-Warshall** goes through every triple of places, so its work is O(n^3) however
  few edges there are. Extra edges change its time only a little.
- **Dijkstra** looks at each edge once per starting place, so with a binary heap all
  sources take O(n (n + m) log n) for m edges. Few edges mean little work. With nearly all
  edges present, m is close to n^2 and the advantage is gone.
- **Johnson** does the same Dijkstra runs after one Bellman-Ford run, which is why the two
  are close. Without negative costs that extra step gains nothing, so Dijkstra is the
  simpler choice. With negative costs Dijkstra is not correct, so Johnson replaces it.

Limits: small differences (roughly 20% or less) may be timing noise. The exact crossover
depends on the computer, on Python and on these random graphs. The density sweep stops at
200 places, so it does not show the crossover for larger graphs.

## Notes on the data

- The CSV columns are `from,to,cost`. Edges are one-way, so a two-way hop needs two
  rows. Lines starting with `#` are ignored.
- Costs are delta-v in m/s. Keep them as whole numbers to avoid rounding errors.
- Costs are read from cmglee's "Solar system delta v map" on Wikimedia Commons (full
  link in `data/solar.csv`). Each one is the sum of the map segments between two places.
- Gravity assists are modelled as negative costs. This is our assumption. One side
  effect is that routes starting at an assist planet (such as Venus to Jupiter) can
  have a negative total. The three assist values are ours, not from the map.
