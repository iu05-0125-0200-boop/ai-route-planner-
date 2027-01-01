import heapq
import math
import time


def heuristic(node: str, goal: str, nodes: dict) -> float:
    """Euclidean distance converted to minutes at max speed (60 km/h)."""
    x1, y1 = nodes[node]
    x2, y2 = nodes[goal]
    return (math.hypot(x2 - x1, y2 - y1) / 60.0) * 60


def a_star(graph: dict, start: str, goal: str, nodes: dict):
    """Time: O(E log V) avg | Space: O(V)"""
    t0 = time.perf_counter()
    pq = [(heuristic(start, goal, nodes), 0.0, start, [start])]
    best_g = {start: 0.0}
    explored = 0

    while pq:
        _, g, cur, path = heapq.heappop(pq)
        explored += 1
        if cur == goal:
            return path, round(g, 2), explored, (time.perf_counter() - t0) * 1000
        if g > best_g.get(cur, float("inf")):
            continue
        for nxt, w in graph[cur]:
            new_g = g + w
            if new_g < best_g.get(nxt, float("inf")):
                best_g[nxt] = new_g
                heapq.heappush(
                    pq,
                    (new_g + heuristic(nxt, goal, nodes), new_g, nxt, path + [nxt]),
                )

    return None, float("inf"), explored, (time.perf_counter() - t0) * 1000