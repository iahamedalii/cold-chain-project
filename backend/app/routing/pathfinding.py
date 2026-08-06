"""
pathfinding.py

Phase 7 -- Dijkstra and A* shortest-path implementations over the
simulated logistics graph (graph_network.py).

Both are implemented manually here (rather than calling NetworkX's
built-in nx.dijkstra_path / nx.astar_path) so the algorithmic
mechanics are visible and explainable in your report/viva -- this is
an Algorithms-track deliverable, not a "call a library" task.

Both optimize on distance_km (the field the routing contract
requires). estimated_arrival_minutes is computed separately by
summing time_min along whichever path gets chosen.
"""

import heapq
import math
import networkx as nx


def dijkstra(graph: nx.Graph, source: str, target: str, weight_key: str = "distance_km"):
    """
    Classic Dijkstra's algorithm using a min-priority queue (heapq).

    HOW IT WORKS: maintain a "best known distance so far" for every
    node (infinity, except the source = 0). Repeatedly pop the
    not-yet-finalized node with the smallest known distance, mark it
    finalized, and "relax" its neighbors -- if reaching a neighbor
    through this node is shorter than what we knew before, update it.
    Because we always expand the closest unfinalized node next, once
    a node is popped its distance is guaranteed final. This only
    holds because edge weights are non-negative (true here).

    TIME COMPLEXITY: O((V + E) log V) with a binary heap -- each node
    is pushed/popped once (log V each), each edge triggers at most
    one relax/push.

    WHEN IT'S USED: single-source shortest path with no extra
    information to guide the search -- it explores outward from the
    source equally in all directions. That's exactly why A* (below)
    can beat it when extra information IS available.

    Returns: (path as list of node ids, total distance, nodes_expanded)
             path is None if target is unreachable.
    """
    distances = {node: math.inf for node in graph.nodes}
    distances[source] = 0
    previous = {}
    visited = set()
    priority_queue = [(0, source)]
    nodes_expanded = 0

    while priority_queue:
        current_distance, current_node = heapq.heappop(priority_queue)

        if current_node in visited:
            continue
        visited.add(current_node)
        nodes_expanded += 1

        if current_node == target:
            break

        for neighbor in graph.neighbors(current_node):
            if neighbor in visited:
                continue
            edge_weight = graph[current_node][neighbor][weight_key]
            candidate_distance = current_distance + edge_weight

            if candidate_distance < distances[neighbor]:
                distances[neighbor] = candidate_distance
                previous[neighbor] = current_node
                heapq.heappush(priority_queue, (candidate_distance, neighbor))

    if distances[target] == math.inf:
        return None, math.inf, nodes_expanded

    return _reconstruct_path(previous, source, target), distances[target], nodes_expanded


def astar(graph: nx.Graph, source: str, target: str, weight_key: str = "distance_km"):
    """
    A* search -- Dijkstra plus a heuristic estimating remaining
    distance to the target, biasing the search toward the goal
    instead of expanding equally in every direction.

    HEURISTIC: straight-line (Euclidean) distance from a node to the
    target, using each node's (x, y) position. This is ADMISSIBLE --
    it never overestimates true remaining road distance, since any
    road path between two points is at least as long as the straight
    line between them (triangle inequality). Admissibility is what
    guarantees A* still finds the truly shortest path, not just *a*
    path.

    f(n) = g(n) + h(n)
      g(n) = known shortest distance from source to n so far
      h(n) = straight-line distance from n to target (the estimate)
      f(n) = priority used to decide which node to expand next

    TIME COMPLEXITY: same worst case as Dijkstra, O((V + E) log V),
    but expands far fewer nodes in practice when the heuristic is
    informative -- it stops exploring nodes that are clearly moving
    away from the target.

    WHEN IT'S USED: whenever there's a well-defined target (not
    "shortest path to everywhere") and a cheap way to estimate
    distance to it -- exactly our situation: the candidate cold
    storage destination is always known in advance.

    Returns: (path as list of node ids, total distance, nodes_expanded)
    """
    def heuristic(node):
        return math.dist(graph.nodes[node]["pos"], graph.nodes[target]["pos"])

    g_score = {node: math.inf for node in graph.nodes}
    g_score[source] = 0
    previous = {}
    visited = set()
    priority_queue = [(heuristic(source), source)]  # (f_score, node)
    nodes_expanded = 0

    while priority_queue:
        _, current_node = heapq.heappop(priority_queue)

        if current_node in visited:
            continue
        visited.add(current_node)
        nodes_expanded += 1

        if current_node == target:
            break

        for neighbor in graph.neighbors(current_node):
            if neighbor in visited:
                continue
            edge_weight = graph[current_node][neighbor][weight_key]
            candidate_g = g_score[current_node] + edge_weight

            if candidate_g < g_score[neighbor]:
                g_score[neighbor] = candidate_g
                previous[neighbor] = current_node
                f_score = candidate_g + heuristic(neighbor)
                heapq.heappush(priority_queue, (f_score, neighbor))

    if g_score[target] == math.inf:
        return None, math.inf, nodes_expanded

    return _reconstruct_path(previous, source, target), g_score[target], nodes_expanded


def _reconstruct_path(previous: dict, source: str, target: str) -> list:
    path = [target]
    while path[-1] != source:
        path.append(previous[path[-1]])
    path.reverse()
    return path


def path_time_minutes(graph: nx.Graph, path: list) -> float:
    """Sums the time_min attribute along a path's edges -- used to
    compute estimated_arrival_minutes for the routing contract."""
    total = sum(graph[a][b]["time_min"] for a, b in zip(path, path[1:]))
    return round(total, 1)