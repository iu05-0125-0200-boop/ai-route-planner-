from collections import deque
import time


def bfs_shortest_hops(graph: dict, start: str, goal: str):
    """Breadth-First Search (BFS) using a Queue.
    Returns: (path, total_time, explored_count, exec_ms, visited_order)
    """
    t0 = time.perf_counter()
    queue = deque([(start, [start], 0.0)])
    visited = {start}
    visited_order = []
    explored = 0

    while queue:
        cur, path, total_t = queue.popleft()
        visited_order.append(cur)
        explored += 1

        if cur == goal:
            return path, round(total_t, 2), explored, (time.perf_counter() - t0) * 1000, visited_order

        for nxt, w in graph[cur]:
            if nxt not in visited:
                visited.add(nxt)
                queue.append((nxt, path + [nxt], total_t + w))

    return None, float("inf"), explored, (time.perf_counter() - t0) * 1000, visited_order