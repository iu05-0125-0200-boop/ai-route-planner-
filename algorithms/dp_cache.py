import time
from algorithms.astar import a_star


class RouteCache:
    """Dynamic Programming memoization table for repeated route queries."""

    def __init__(self):
        self._cache = {}

    def get_or_compute(self, graph, start, goal, multiplier, blocked_set, nodes):
        key = (start, goal, multiplier, tuple(sorted(blocked_set)), len(nodes))
        t0 = time.perf_counter()

        if key in self._cache:
            path, total_t = self._cache[key]
            return path, total_t, 0, (time.perf_counter() - t0) * 1000, "CACHE HIT"

        path, total_t, explored, _ = a_star(graph, start, goal, nodes)
        self._cache[key] = (path, total_t)
        return path, total_t, explored, (time.perf_counter() - t0) * 1000, "CACHE MISS"

    def clear(self):
        self._cache.clear()