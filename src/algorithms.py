import heapq

# All three algorithms return (dist, prev):
#   dist[u][v] = cost of the cheapest route from u to v (INF if there is none)
#   prev[u][v] = the place visited just before v on that route (None if there is none)

INF = float("inf")


class NegativeCycleError(Exception):
    pass


def floyd_warshall(graph):
    dist = {u: {v: INF for v in graph} for u in graph}
    prev = {u: {v: None for v in graph} for u in graph}

    for u in graph:
        dist[u][u] = 0
        for v, w in graph[u]:
            if w < dist[u][v]:
                dist[u][v] = w
                prev[u][v] = u

    for k in graph:
        dist_k = dist[k]
        prev_k = prev[k]
        for u in graph:
            dist_u = dist[u]
            prev_u = prev[u]
            u_to_k = dist_u[k]
            if u_to_k == INF:
                continue
            for v in graph:
                new_dist = u_to_k + dist_k[v]
                if new_dist < dist_u[v]:
                    dist_u[v] = new_dist
                    prev_u[v] = prev_k[v]

        # Getting from u back to u for less than 0 means u is on a negative cycle.
        # Checked every round because the numbers blow up if we keep going.
        if any(dist[u][u] < 0 for u in graph):
            raise NegativeCycleError("graph has a negative cycle")

    return dist, prev


def dijkstra(graph, source):
    dist = {u: INF for u in graph}
    prev = {u: None for u in graph}
    dist[source] = 0
    done = set()
    heap = [(0, source)]

    while heap:
        d, u = heapq.heappop(heap)
        if u in done:
            continue  # old entry, we already found a cheaper way to u
        done.add(u)
        for v, w in graph[u]:
            # Once v is done its distance is final. This is only true when no
            # cost is negative, which is why Dijkstra fails on negative graphs.
            if v not in done and d + w < dist[v]:
                dist[v] = d + w
                prev[v] = u
                heapq.heappush(heap, (dist[v], v))

    return dist, prev


def dijkstra_all(graph):
    dist = {}
    prev = {}
    for source in graph:
        dist[source], prev[source] = dijkstra(graph, source)
    return dist, prev


def bellman_ford(graph, source):
    """Single source distances, negative costs allowed."""
    dist = {u: INF for u in graph}
    dist[source] = 0

    # A cheapest route uses at most n - 1 edges, so n - 1 rounds are enough.
    # If round n still improves something, there is a negative cycle.
    for _ in range(len(graph)):
        changed = False
        for u in graph:
            for v, w in graph[u]:
                if dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
                    changed = True
        if not changed:
            return dist

    raise NegativeCycleError("graph has a negative cycle")


def johnson(graph):
    # The fake node has a free edge to every node, so Bellman-Ford can reach
    # the whole graph from it. object() can't clash with a real node name.
    fake = object()
    with_fake = {fake: [(v, 0) for v in graph]}
    with_fake.update(graph)
    h = bellman_ford(with_fake, fake)

    # Bellman-Ford guarantees h[v] <= h[u] + w, so w + h[u] - h[v] is never
    # negative and Dijkstra is safe. Along a route from s to t the h values in
    # the middle cancel out, so every s-t route changes by the same amount,
    # h[s] - h[t], and the cheapest route is still the cheapest.
    reweighted = {}
    for u in graph:
        reweighted[u] = [(v, w + h[u] - h[v]) for v, w in graph[u]]

    dist, prev = dijkstra_all(reweighted)

    # undo the shift to get the real costs back
    for u in graph:
        for v in graph:
            dist[u][v] += h[v] - h[u]
    return dist, prev


def get_route(prev, source, target):
    """Walk back from target to source. Returns None if there is no route."""
    if source == target:
        return [source]
    if prev[source][target] is None:
        return None

    route = [target]
    while route[-1] != source:
        route.append(prev[source][route[-1]])
    route.reverse()
    return route
