import heapq
import time


def dijkstra(graph: dict, start: str, goal: str):
    """Time: O((V + E) log V) | Space: O(V)"""
    t0 = time.perf_counter()
    pq = [(0.0, start, [start])]
    best = {start: 0.0}
    explored = 0

    while pq:
        cur_t, cur, path = heapq.heappop(pq)
        explored += 1
        if cur == goal:
            return path, round(cur_t, 2), explored, (time.perf_counter() - t0) * 1000
        if cur_t > best.get(cur, float("inf")):
            continue
        for nxt, w in graph[cur]:
            new_t = cur_t + w
            if new_t < best.get(nxt, float("inf")):
                best[nxt] = new_t
                heapq.heappush(pq, (new_t, nxt, path + [nxt]))

    return None, float("inf"), explored, (time.perf_counter() - t0) * 1000